import asyncio
import logging
from datetime import datetime

logger = logging.getLogger("healing_engine")

class HealingEngine:
    def __init__(self, db_client=None):
        self.db = db_client
        self.healing_collection = None
        self.blocked_collection = None
        self.disabled_collection = None
        self.config_collection = None

        if self.db is not None:
            db_instance = self.db.cloud_security
            self.healing_collection = db_instance.healing_logs
            self.blocked_collection = db_instance.blocked_ips
            self.disabled_collection = db_instance.disabled_users
            self.config_collection = db_instance.healing_config

        # Healing Configuration State
        self.config = {
            "block_ip": False,
            "disable_user": False,
            "rate_limit": True
        }

        # In-memory sets backed by DB persistence
        self.blocked_ips = set()
        self.disabled_users = set()
        self.fallback_logs = []

    async def initialize(self):
        """Load persisted blocks, disabled users, and config from MongoDB."""
        if self.db is None:
            return

        try:
            if self.config_collection is not None:
                stored_config = await self.config_collection.find_one({"_id": "global_config"})
                if stored_config and "config" in stored_config:
                    self.config.update(stored_config["config"])

            if self.blocked_collection is not None:
                cursor = self.blocked_collection.find({"active": True})
                async for doc in cursor:
                    if "ip" in doc:
                        self.blocked_ips.add(doc["ip"])

            if self.disabled_collection is not None:
                cursor = self.disabled_collection.find({"active": True})
                async for doc in cursor:
                    if "user" in doc:
                        self.disabled_users.add(doc["user"])

            logger.info(f"Healing engine initialized with {len(self.blocked_ips)} blocked IPs, {len(self.disabled_users)} disabled users.")
        except Exception as e:
            logger.warning(f"Could not load persistent healing state: {e}")

    def is_ip_blocked(self, ip: str) -> bool:
        if not ip:
            return False
        return ip in self.blocked_ips

    def is_user_disabled(self, user: str) -> bool:
        if not user or user == "unknown":
            return False
        return user in self.disabled_users

    def update_config(self, key: str, value: bool) -> bool:
        if key in self.config:
            self.config[key] = bool(value)
            if self.config_collection is not None:
                asyncio.create_task(self._persist_config())
            return True
        return False

    async def _persist_config(self):
        try:
            if self.config_collection is not None:
                await self.config_collection.update_one(
                    {"_id": "global_config"},
                    {"$set": {"config": self.config}},
                    upsert=True
                )
        except Exception:
            pass

    def get_status(self):
        return {
            "config": self.config,
            "blocked_ips_count": len(self.blocked_ips),
            "disabled_users_count": len(self.disabled_users),
            "blocked_ips": list(self.blocked_ips),
            "disabled_users": list(self.disabled_users)
        }

    async def log_action(self, action_type: str, target: str, status: str, details: dict = None):
        """Logs the healing action to MongoDB and fallback history."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "action": action_type,
            "target": target,
            "status": status,
            "details": details or {}
        }
        
        try:
            if self.healing_collection is not None:
                await self.healing_collection.insert_one(entry.copy())
        except Exception:
            pass
            
        import uuid
        entry_copy = entry.copy()
        entry_copy["_id"] = str(uuid.uuid4())
        self.fallback_logs.insert(0, entry_copy)
        if len(self.fallback_logs) > 100:
            self.fallback_logs.pop()
        
        logger.info(f"HEALING ACTION: {action_type} on {target} -> {status}")
        return entry

    async def block_ip(self, ip: str, reason: str = ""):
        if not ip or ip in self.blocked_ips:
            return False

        self.blocked_ips.add(ip)
        try:
            if self.blocked_collection is not None:
                await self.blocked_collection.update_one(
                    {"ip": ip},
                    {"$set": {"ip": ip, "reason": reason, "blocked_at": datetime.utcnow().isoformat(), "active": True}},
                    upsert=True
                )
        except Exception:
            pass

        await self.log_action("BLOCK_IP", ip, "SUCCESS", {"reason": reason})
        return True

    async def disable_user(self, user: str, reason: str = ""):
        if not user or user == "unknown" or user in self.disabled_users:
            return False

        self.disabled_users.add(user)
        try:
            if self.disabled_collection is not None:
                await self.disabled_collection.update_one(
                    {"user": user},
                    {"$set": {"user": user, "reason": reason, "disabled_at": datetime.utcnow().isoformat(), "active": True}},
                    upsert=True
                )
        except Exception:
            pass

        await self.log_action("DISABLE_USER", user, "SUCCESS", {"reason": reason})
        return True

    async def rate_limit(self, ip: str, reason: str = ""):
        if not ip:
            return False
        await self.log_action("RATE_LIMIT", ip, "APPLIED", {"reason": reason})
        return True

    async def analyze_and_heal(self, alert: dict, force: bool = False):
        """
        Analyzes an alert and executes matching remediation playbooks.
        When force is True, executes ONLY the actions that match the alert's signals.
        """
        severity = alert.get("severity", "LOW")
        signals = alert.get("signals", [])
        ip = alert.get("ip")
        user = alert.get("user")

        actions_taken = []

        # Signal Matching Rules:
        # IP blocking triggers for brute force, SQLi, repeated failed logins
        ip_signals = {"BRUTE_FORCE", "SQL_INJECTION", "FAILED_LOGIN"}
        should_block_ip = (
            any(s in ip_signals for s in signals) and
            (force or (self.config.get("block_ip") and severity in ["CRITICAL", "HIGH"]))
        )
        if should_block_ip and ip:
            reason = f"{'Manual forced remediation' if force else 'Automated trigger'} for signals: {signals}"
            if await self.block_ip(ip, reason):
                actions_taken.append("BLOCK_IP")

        # User disabling triggers for impossible travel or credential compromise
        user_signals = {"IMPOSSIBLE_TRAVEL", "NEW_LOCATION"}
        should_disable_user = (
            any(s in user_signals for s in signals) and
            (force or (self.config.get("disable_user") and severity in ["CRITICAL", "HIGH"]))
        )
        if should_disable_user and user and user != "unknown":
            reason = f"{'Manual forced remediation' if force else 'Automated trigger'} for account compromise: {signals}"
            if await self.disable_user(user, reason):
                actions_taken.append("DISABLE_USER")

        # Rate limiting triggers for API abuse
        should_rate_limit = (
            "API_ABUSE" in signals and
            (force or self.config.get("rate_limit"))
        )
        if should_rate_limit and ip:
            reason = f"{'Manual forced rate limit' if force else 'Automated rate limit'} for API abuse"
            if await self.rate_limit(ip, reason):
                actions_taken.append("RATE_LIMIT")

        if actions_taken and "_id" in alert:
            alert["remediated"] = True
            if self.db is not None:
                try:
                    from bson import ObjectId
                    await self.db.cloud_security.alerts.update_one(
                        {"_id": ObjectId(str(alert["_id"]))},
                        {"$set": {"remediated": True}}
                    )
                except Exception:
                    pass

        return actions_taken

    async def get_recent_logs(self, limit: int = 20):
        logs = []
        try:
            if self.healing_collection is not None:
                cursor = self.healing_collection.find().sort("timestamp", -1).limit(limit)
                async for doc in cursor:
                    doc["_id"] = str(doc["_id"])
                    logs.append(doc)
        except Exception:
            pass

        if not logs and self.fallback_logs:
            return self.fallback_logs[:limit]
        return logs
