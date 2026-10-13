import os
import json
import time
import asyncio
from datetime import datetime, timezone, timedelta
from typing import Optional, List
from contextlib import asynccontextmanager

import jwt
import bcrypt
from cachetools import TTLCache
from dotenv import load_dotenv

from fastapi import (
    FastAPI, Request, BackgroundTasks, Depends,
    HTTPException, Query, Header, status
)
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

from agent.normalizer import normalize
from agent.rules import apply_rules
from agent.risk import calculate_risk, compute_final_risk, get_severity
from agent.email_notifier import send_email_alert
from agent.geolocation import get_ip_location
from agent.healing import HealingEngine
from agent.memory import recent_incidents

from ml.anomaly_model import get_ml_anomaly_score
from ml.features import extract_features
from llm.summarizer import summarize_alert_background, summarize_safe, generate_soc_report

from models.schemas import NormalizedLog, HealingToggleRequest, LoginRequest

load_dotenv()

# Security & Secrets Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "sentinel-super-secure-jwt-secret-key-32chars")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 60
API_KEY = os.getenv("API_KEY", "sentinel-dev-secret-api-key")

ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASS", "admin")
ADMIN_PASS_HASH = os.getenv("ADMIN_PASS_HASH")

# Rate limiting for failed logins: IP -> count of failed attempts
login_attempts = TTLCache(maxsize=1000, ttl=300)

# MongoDB Connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = None
db = None
alerts_collection = None
logs_collection = None
healing_engine = None

# Fallback in-memory storage when DB is offline
fallback_alerts: List[dict] = []
fallback_logs: List[dict] = []

# Real-time SSE subscriber channels
sse_subscribers: set[asyncio.Queue] = set()

# Real statistics tracking
stats_counter = {
    "logs_analyzed": 0,
    "alerts_by_severity": {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0},
    "per_hour_buckets": {h: 0 for h in range(24)},
    "per_signal_counts": {},
    "per_country_counts": {}
}

async def broadcast_event(event_type: str, data: dict):
    """Publish an event to all connected SSE clients."""
    msg = f"event: {event_type}\ndata: {json.dumps(data, default=str)}\n\n"
    stale_subscribers = set()
    for queue in sse_subscribers:
        try:
            queue.put_nowait(msg)
        except Exception:
            stale_subscribers.add(queue)
    for stale in stale_subscribers:
        sse_subscribers.discard(stale)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global client, db, alerts_collection, logs_collection, healing_engine
    try:
        client = AsyncIOMotorClient(
            MONGO_URI,
            tlsAllowInvalidCertificates=True,
            serverSelectionTimeoutMS=2000
        )
        db = client.cloud_security
        alerts_collection = db.alerts
        logs_collection = db.logs
        healing_engine = HealingEngine(client)
        await healing_engine.initialize()

        # Create TTL index on logs collection (7 days = 604800 seconds)
        try:
            await logs_collection.create_index("created_at", expireAfterSeconds=604800)
            await alerts_collection.create_index("timestamp", -1)
        except Exception:
            pass

        print("[OK] Connected to MongoDB and initialized collections")
    except Exception as e:
        print(f"[WARN] MongoDB startup connection bypassed: {e}")
        healing_engine = HealingEngine(None)

    yield

    if client:
        client.close()
    print("[OK] Application shut down cleanly")

app = FastAPI(title="Sentinel-AI Cloud Security Agent", lifespan=lifespan)

# Restrict CORS to frontend origin
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
allowed_origins = [
    origin.strip() for origin in FRONTEND_ORIGIN.split(",") if origin.strip()
]
# Always include common dev origins for convenience if dev port differs
for dev_url in ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]:
    if dev_url not in allowed_origins:
        allowed_origins.append(dev_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication & Security Helpers
def verify_admin_password(plain_password: str) -> bool:
    if ADMIN_PASS_HASH:
        try:
            return bcrypt.checkpw(plain_password.encode('utf-8'), ADMIN_PASS_HASH.encode('utf-8'))
        except Exception:
            pass
    if ADMIN_PASS:
        return plain_password == ADMIN_PASS
    return False

def create_access_token(data: dict, expires_minutes: int = JWT_EXPIRATION_MINUTES) -> str:
    payload = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    payload.update({"exp": expire})
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def verify_token(
    request: Request,
    authorization: Optional[str] = Header(None),
    token: Optional[str] = Query(None)
):
    raw_token = None
    if authorization and authorization.startswith("Bearer "):
        raw_token = authorization.split(" ")[1]
    elif token:
        raw_token = token

    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token required"
        )

    try:
        payload = jwt.decode(raw_token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired"
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

async def verify_api_key(x_api_key: Optional[str] = Header(None)):
    if API_KEY:
        if not x_api_key or x_api_key != API_KEY:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unauthorized: Invalid or missing X-API-Key header"
            )
    return True

# Stats Helper
async def get_stats_data():
    critical = stats_counter["alerts_by_severity"].get("CRITICAL", 0)
    high = stats_counter["alerts_by_severity"].get("HIGH", 0)
    medium = stats_counter["alerts_by_severity"].get("MEDIUM", 0)
    
    # Documented System Health formula:
    # 100 - (CRITICAL * 15 + HIGH * 8 + MEDIUM * 3), clamped to 0-100%
    health_deduction = (critical * 15) + (high * 8) + (medium * 3)
    system_health = max(0, min(100, 100 - health_deduction))

    per_hour_list = [
        {"hour": h, "count": stats_counter["per_hour_buckets"].get(h, 0)}
        for h in range(24)
    ]

    return {
        "logs_analyzed": stats_counter["logs_analyzed"],
        "active_threats": critical + high + medium,
        "critical_threats": critical,
        "system_health": system_health,
        "alerts_by_severity": dict(stats_counter["alerts_by_severity"]),
        "per_hour_buckets": per_hour_list,
        "per_signal_counts": dict(stats_counter["per_signal_counts"]),
        "per_country_counts": dict(stats_counter["per_country_counts"])
    }

# Endpoints
@app.post("/login")
async def login(body: LoginRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    
    # Login Rate Limiting (5 failures = 429)
    current_fails = login_attempts.get(client_ip, 0)
    if current_fails >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please wait 5 minutes."
        )

    if body.user == ADMIN_USER and verify_admin_password(body.password):
        login_attempts.pop(client_ip, None)
        token = create_access_token({"sub": body.user, "role": "admin"})
        return {"status": "ok", "token": token}

    # Increment failure counter
    login_attempts[client_ip] = current_fails + 1
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid administrator credentials"
    )

@app.post("/log")
async def ingest_log(
    body: NormalizedLog,
    background_tasks: BackgroundTasks,
    _auth: bool = Depends(verify_api_key)
):
    raw = body.model_dump()
    log = normalize(raw)

    # 1. Enforcement of Self-Healing Rules (Blocked IPs / Disabled Users)
    if healing_engine:
        if healing_engine.is_ip_blocked(log["ip"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access Denied: Origin IP {log['ip']} is blocked by Sentinel-AI remediation policy."
            )
        if healing_engine.is_user_disabled(log["user"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access Denied: User account {log['user']} has been disabled due to security compromise."
            )

    # 2. IP Geolocation Enrichment via bundled GeoLite2-City.mmdb
    location = get_ip_location(log["ip"])
    if location:
        log.update(location)

    # 3. ML Anomaly Scoring for EVERY log
    ml_score = get_ml_anomaly_score(log)
    log["ml_score"] = float(ml_score)
    log["created_at"] = datetime.now(timezone.utc)

    # 4. Store every event in `logs` collection (with TTL index)
    try:
        if logs_collection is not None:
            await logs_collection.insert_one(log.copy())
    except Exception:
        fallback_logs.insert(0, log.copy())
        if len(fallback_logs) > 500:
            fallback_logs.pop()

    # Update real counters
    stats_counter["logs_analyzed"] += 1
    hour_val = log.get("hour", 0)
    stats_counter["per_hour_buckets"][hour_val] = stats_counter["per_hour_buckets"].get(hour_val, 0) + 1
    country_val = log.get("country_name") or log.get("country") or "Unknown"
    stats_counter["per_country_counts"][country_val] = stats_counter["per_country_counts"].get(country_val, 0) + 1

    # Broadcast log event to SSE subscribers
    await broadcast_event("log", {
        "timestamp": log["timestamp"],
        "ip": log["ip"],
        "user": log["user"],
        "event": log["event"],
        "country": country_val,
        "ml_score": round(ml_score, 3)
    })

    # 5. Rule-based threat detection
    signals = apply_rules(log)
    rule_score, initial_level = calculate_risk(signals)

    # Threshold Check: Create alert ONLY when rules OR ML cross threshold
    is_anomaly = (len(signals) > 0) or (ml_score >= 0.5)
    if not is_anomaly:
        return {"status": "OK", "ml_score": ml_score}

    # 6. Recompute severity AFTER adding the ML contribution; clamp risk_score 0-100
    final_score, final_severity = compute_final_risk(rule_score, ml_score)

    # Track signal counters
    for s in signals:
        stats_counter["per_signal_counts"][s] = stats_counter["per_signal_counts"].get(s, 0) + 1
    stats_counter["alerts_by_severity"][final_severity] = (
        stats_counter["alerts_by_severity"].get(final_severity, 0) + 1
    )

    now_ts = log.get("timestamp") or time.time()
    dedup_key = f"{log['ip']}:{':'.join(sorted(signals)) if signals else 'ANOMALY'}"
    existing_incident = recent_incidents.get(dedup_key)

    # 7. Group repeated events (same ip + signal within 5 minutes)
    if existing_incident and (now_ts - existing_incident.get("last_seen", 0) <= 300):
        incident_id = existing_incident["alert_id"]
        existing_incident["count"] += 1
        existing_incident["last_seen"] = now_ts
        recent_incidents[dedup_key] = existing_incident

        updated_fields = {
            "last_seen": now_ts,
            "event_count": existing_incident["count"],
            "risk_score": final_score,
            "severity": final_severity
        }

        # Update in Mongo
        if alerts_collection is not None:
            try:
                await alerts_collection.update_one(
                    {"_id": ObjectId(incident_id)},
                    {"$set": updated_fields}
                )
            except Exception:
                pass

        # Update in fallback memory
        for fa in fallback_alerts:
            if str(fa.get("_id")) == str(incident_id):
                fa.update(updated_fields)
                break

        # Broadcast incident count bump
        await broadcast_event("alert_grouped", {
            "alert_id": incident_id,
            "ip": log["ip"],
            "signals": signals,
            "count": existing_incident["count"],
            "last_seen": now_ts,
            "severity": final_severity
        })

        # Broadcast refreshed stats
        updated_stats = await get_stats_data()
        await broadcast_event("stats", updated_stats)

        return {
            "status": "ALERT_GROUPED",
            "alert_id": incident_id,
            "incident_count": existing_incident["count"],
            "severity": final_severity
        }

    # New Alert Creation
    alert = {
        "ip": log["ip"],
        "user": log["user"],
        "signals": signals,
        "risk_score": final_score,
        "severity": final_severity,
        "timestamp": now_ts,
        "first_seen": now_ts,
        "last_seen": now_ts,
        "event_count": 1,
        "country": log.get("country_name") or log.get("country") or "Unknown",
        "country_code": log.get("country_code", "XX"),
        "city": log.get("city", "Unknown"),
        "isp": log.get("isp", "Unknown"),
        "lat": log.get("latitude", 0.0),
        "lon": log.get("longitude", 0.0),
        "flag": log.get("country_flag_emoji", ""),
        "remediated": False,
        "summary": ""
    }
    alert["summary"] = generate_soc_report(alert)

    # Insert into database or memory
    inserted_id = None
    try:
        if alerts_collection is not None:
            res = await alerts_collection.insert_one(alert.copy())
            inserted_id = str(res.inserted_id)
            alert["_id"] = inserted_id
    except Exception:
        pass

    if not inserted_id:
        import uuid
        inserted_id = str(uuid.uuid4())
        alert["_id"] = inserted_id

    fallback_alerts.insert(0, alert.copy())
    if len(fallback_alerts) > 100:
        fallback_alerts.pop()

    # Record in 5-minute deduplication incident cache
    recent_incidents[dedup_key] = {
        "alert_id": inserted_id,
        "count": 1,
        "last_seen": now_ts
    }

    # 8. Run Gemini summarizer asynchronously in background task (Non-blocking!)
    background_tasks.add_task(
        summarize_alert_background,
        alert,
        alerts_collection,
        fallback_alerts,
        broadcast_event
    )

    # 9. Automated Healing in background task
    if healing_engine:
        background_tasks.add_task(healing_engine.analyze_and_heal, alert)

    # 10. Send Email Alert in background task
    if final_severity in ["HIGH", "CRITICAL"]:
        background_tasks.add_task(send_email_alert, alert)

    # Broadcast new alert and updated stats over SSE
    await broadcast_event("alert", alert)
    updated_stats = await get_stats_data()
    await broadcast_event("stats", updated_stats)

    response_alert = alert.copy()
    if "_id" in response_alert:
        response_alert["_id"] = str(response_alert["_id"])

    return {"status": "ALERT", "alert": response_alert}

@app.get("/events/stream")
async def event_stream(request: Request, user=Depends(verify_token)):
    """Server-Sent Events stream pushing real-time alerts, healing actions, and stats."""
    async def sse_generator():
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        sse_subscribers.add(queue)
        try:
            # Emit current snapshot immediately on connection
            initial_stats = await get_stats_data()
            yield f"event: stats\ndata: {json.dumps(initial_stats, default=str)}\n\n"

            # Emit initial active alerts snapshot
            recent_alerts_snapshot = await _fetch_recent_alerts(limit=25)
            yield f"event: initial_alerts\ndata: {json.dumps(recent_alerts_snapshot, default=str)}\n\n"

            while True:
                if await request.is_disconnected():
                    break
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield msg
                except asyncio.TimeoutError:
                    # Keep-alive heartbeat ping
                    yield "event: ping\ndata: {}\n\n"
        finally:
            sse_subscribers.discard(queue)

    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

async def _fetch_recent_alerts(limit: int = 50):
    alerts = []
    try:
        if alerts_collection is not None:
            async for doc in alerts_collection.find().sort("timestamp", -1).limit(limit):
                doc["_id"] = str(doc["_id"])
                alerts.append(doc)
    except Exception:
        pass

    if not alerts and fallback_alerts:
        for fa in fallback_alerts[:limit]:
            fa_copy = fa.copy()
            fa_copy["_id"] = str(fa_copy["_id"])
            alerts.append(fa_copy)
    return alerts

@app.get("/alerts")
async def get_alerts(user=Depends(verify_token)):
    """Protected alerts list endpoint."""
    return await _fetch_recent_alerts(limit=50)

@app.get("/stats")
async def get_stats(user=Depends(verify_token)):
    """Protected stats endpoint returning calculated operational metrics."""
    return await get_stats_data()

@app.post("/healing/toggle")
async def toggle_healing(body: HealingToggleRequest, user=Depends(verify_token)):
    """Protected toggle for automated healing modules with Pydantic validation."""
    if healing_engine and healing_engine.update_config(body.module, body.enabled):
        await broadcast_event("healing_config", healing_engine.config)
        return {"status": "UPDATED", "config": healing_engine.config}
    raise HTTPException(status_code=400, detail="Invalid module or engine not ready")

@app.post("/healing/execute/{alert_id}")
async def execute_healing(alert_id: str, user=Depends(verify_token)):
    """Protected manual playbook execution for a given alert."""
    if not healing_engine:
        raise HTTPException(status_code=503, detail="Healing engine offline")

    alert = None
    try:
        if alerts_collection is not None:
            try:
                alert = await alerts_collection.find_one({"_id": ObjectId(alert_id)})
            except Exception:
                alert = await alerts_collection.find_one({"_id": alert_id})
    except Exception:
        pass

    if not alert:
        for fa in fallback_alerts:
            if str(fa.get("_id")) == alert_id:
                alert = fa
                break

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    actions_taken = await healing_engine.analyze_and_heal(alert, force=True)

    # Mark remediated in fallback memory and MongoDB
    for fa in fallback_alerts:
        if str(fa.get("_id")) == alert_id:
            fa["remediated"] = True
            break

    try:
        if alerts_collection is not None:
            try:
                await alerts_collection.update_one({"_id": ObjectId(alert_id)}, {"$set": {"remediated": True}})
            except Exception:
                await alerts_collection.update_one({"_id": alert_id}, {"$set": {"remediated": True}})
    except Exception:
        pass

    await broadcast_event("healing_executed", {
        "alert_id": alert_id,
        "actions": actions_taken
    })

    return {
        "status": "SUCCESS",
        "message": f"Remediation executed: {', '.join(actions_taken) if actions_taken else 'No matching action for signals'}",
        "actions": actions_taken
    }

@app.get("/healing/status")
async def healing_status(user=Depends(verify_token)):
    """Protected healing engine status."""
    if not healing_engine:
        return {"status": "OFFLINE"}
    return {
        "status": "ONLINE",
        "config": healing_engine.get_status(),
        "recent_logs": await healing_engine.get_recent_logs()
    }

@app.get("/health")
async def health_check():
    """Public healthcheck for container orchestration and uptime probes."""
    db_ok = bool(client and db is not None)
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "components": {
            "database": "OK" if db_ok else "OFFLINE",
            "healing_engine": "OK" if healing_engine else "OFFLINE",
            "anomaly_model": "OK"
        }
    }

@app.get("/model/info")
async def get_model_info():
    """Information on deployed ML isolation models."""
    metrics_path = os.path.join(os.path.dirname(__file__), "ml", "model_metrics.json")
    if os.path.exists(metrics_path):
        try:
            with open(metrics_path, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "model_type": "IsolationForest",
        "status": "ACTIVE",
        "features": 6
    }

@app.post("/feedback")
async def provide_feedback(request: Request, user=Depends(verify_token)):
    """Record analyst feedback on detection decisions."""
    try:
        data = await request.json()
        if db is not None:
            await db.feedback.insert_one({
                "timestamp": datetime.now(timezone.utc),
                "data": data
            })
        return {"status": "OK", "message": "Feedback received"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Serve React static build from frontend/dist
DIST_DIR = os.path.join(os.path.dirname(__file__), "frontend", "dist")
if os.path.exists(DIST_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST_DIR, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(DIST_DIR, full_path)
        if full_path and os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        index_file = os.path.join(DIST_DIR, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return JSONResponse({"status": "Frontend build not found"}, status_code=404)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
