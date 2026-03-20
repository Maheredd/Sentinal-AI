
import asyncio
import time
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("healing_engine")

class HealingEngine:
    def __init__(self, db_client=None):
        self.db = db_client
        self.healing_collection = None
        if self.db:
            self.healing_collection = self.db.cloud_security.healing_logs

        # Healing State (Can be toggled via API)
        self.config = {
            "block_ip": False,
            "disable_user": False,
            "rate_limit": True
        }

        # In-memory "Blocked" list for simulation
        self.blocked_ips = set()
        self.disabled_users = set()

    def update_config(self, key, value):
        if key in self.config:
            self.config[key] = value
            return True
        return False

    def get_status(self):
        return {
            "config": self.config,
            "blocked_ips_count": len(self.blocked_ips),
            "disabled_users_count": len(self.disabled_users)
        }

    async def log_action(self, action_type, target, status, details=None):
        """Logs the healing action to MongoDB."""
        entry = {
            "timestamp": datetime.utcnow(),
            "action": action_type,
            "target": target,
            "status": status,
            "details": details or {}
        }
        
        if self.healing_collection is not None:
             await self.healing_collection.insert_one(entry)
        
        # Log to console for audit
        logger.info(f"HEALING ACTION: {action_type} on {target} -> {status}")
        return entry

    async def analyze_and_heal(self, alert):
        """
        Analyzes an alert and triggers healing if criteria are met.
        This is fire-and-forget to avoid blocking the main pipeline.
        """
        severity = alert.get("severity", "LOW")
        signals = alert.get("signals", [])
        ip = alert.get("ip")
        user = alert.get("user")

        # 1. Block High-Risk IPs
        if self.config["block_ip"] and severity in ["CRITICAL", "HIGH"]:
            if "BRUTE_FORCE" in signals or "SQL_INJECTION" in signals:
                await self.block_ip(ip, reason=f"High severity {signals}")

        # 2. Disable Compromised Users
        if self.config["disable_user"] and severity == "CRITICAL":
            if "IMPOSSIBLE_TRAVEL" in signals:
                await self.disable_user(user, reason="Impossible Travel detected")

        # 3. Rate Limit (Always active if enabled)
        if self.config["rate_limit"] and "API_ABUSE" in signals:
            await self.rate_limit(ip, reason="API Abuse detected")

    async def block_ip(self, ip, reason):
        if ip in self.blocked_ips:
            return # Already blocked

        # Simulate Async Network Operation
        await asyncio.sleep(0.5) 
        
        self.blocked_ips.add(ip)
        await self.log_action("BLOCK_IP", ip, "SUCCESS", {"reason": reason})

    async def disable_user(self, user, reason):
        if user in self.disabled_users:
            return

        # Simulate IAM Call
        await asyncio.sleep(0.5)

        self.disabled_users.add(user)
        await self.log_action("DISABLE_USER", user, "SUCCESS", {"reason": reason})

    async def rate_limit(self, ip, reason):
        # Rate limiting is usually temporary or soft, just log it for this simulation
        await self.log_action("RATE_LIMIT", ip, "APPLIED", {"reason": reason})

    async def get_recent_logs(self, limit=10):
        if self.healing_collection is None:
            return []
        
        cursor = self.healing_collection.find().sort("timestamp", -1).limit(limit)
        logs = await cursor.to_list(length=limit)
        
        # Convert ObjectId to str
        for log in logs:
            if "_id" in log:
                log["_id"] = str(log["_id"])
        return logs
