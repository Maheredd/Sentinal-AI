from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager

from agent.normalizer import normalize
from agent.rules import apply_rules
from agent.risk import calculate_risk
from agent.email_notifier import send_email_alert

from agent.geolocation import get_ip_location # [NEW]
from agent.healing import HealingEngine # [NEW]

from ml.anomaly_model import get_ml_anomaly_score
from ml.features import extract_features

from llm.summarizer import summarize_safe

load_dotenv()



# MongoDB Connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = None

alerts_collection = None
healing_engine = None # [NEW]

@asynccontextmanager
async def lifespan(app: FastAPI):
    global client, alerts_collection, healing_engine
    # Startup
    client = AsyncIOMotorClient(MONGO_URI)
    db = client.cloud_security
    alerts_collection = db.alerts
    healing_engine = HealingEngine(client) # [NEW]
    print("Connected to MongoDB")
    yield
    # Shutdown
    if client:
        client.close()
    print("Disconnected from MongoDB")

app = FastAPI(title="AI Cloud Security Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/log")
async def ingest_log(req: Request, background_tasks: BackgroundTasks):
    raw = await req.json()
    log = normalize(raw)

    # 0️⃣ IP Geolocation Enrichment [NEW]
    location = get_ip_location(log["ip"])
    if location:
        log.update(location)


    # 1️⃣ Rule-based AI reasoning
    signals = apply_rules(log)
    if not signals:
        return {"status": "OK"}

    # 2️⃣ Rule-based risk score
    rule_score, level = calculate_risk(signals)

    # 3️⃣ ML anomaly scoring (supporting AI)
    features = extract_features(log, signals)
    ml_score = get_ml_anomaly_score(log)

    final_score = rule_score + int(max(0, ml_score) * 50)

    alert = {
        "ip": log["ip"],
        "user": log["user"],
        "signals": signals,
        "risk_score": final_score,
        "severity": level,
        "timestamp": log.get("timestamp"),
        "country": log.get("country_name"), # Normalized for frontend
        "country_code": log.get("country_code"),
        "city": log.get("city"),
        "isp": log.get("isp"),
        "lat": log.get("latitude"),
        "lon": log.get("longitude"),
        "flag": log.get("country_flag_emoji")
    }

    # 4️⃣ Gemini explanation (safe)
    alert["summary"] = summarize_safe(alert)

    # Store in MongoDB
    await alerts_collection.insert_one(alert.copy())

    # Store in MongoDB


    # 5️⃣ Automated Healing [NEW]
    if healing_engine:
        background_tasks.add_task(healing_engine.analyze_and_heal, alert)

    # Send Email Alert (Background Task)
    if level in ["HIGH", "CRITICAL"]: # Only send for high severity
        background_tasks.add_task(send_email_alert, alert)

    # Convert ObjectId to string for response if needed, or just return basic info
    response_alert = alert.copy()
    if "_id" in response_alert:
        response_alert["_id"] = str(response_alert["_id"])

    return {"status": "ALERT", "alert": response_alert}


@app.get("/alerts")
async def get_alerts():
    alerts = []
    async for alert in alerts_collection.find().sort("_id", -1).limit(50):
        alert["_id"] = str(alert["_id"])
        alerts.append(alert)
    return alerts

@app.post("/healing/toggle")
async def toggle_healing(data: dict):
    """
    Toggle specific healing modules.
    Example: {"module": "block_ip", "enabled": true}
    """
    module = data.get("module")
    enabled = data.get("enabled")
    if healing_engine and healing_engine.update_config(module, enabled):
        return {"status": "UPDATED", "config": healing_engine.config}
    return {"status": "ERROR", "message": "Invalid module or engine not initialized"}

@app.get("/healing/status")
async def healing_status():
    """Returns current config and recent logs."""
    if not healing_engine:
        return {"status": "OFFLINE"}
    
    return {
        "status": "ONLINE",
        "config": healing_engine.get_status(),
        "recent_logs": await healing_engine.get_recent_logs()
    }

# Serve React App (Assuming build output or just static for now)
# Ideally, for dev, we run React separately. For prod, we serve build.
# Keeping existing static mount for backward compatibility or if they build to 'frontend'
if os.path.exists("frontend"):
    app.mount("/", StaticFiles(directory="frontend", html=True), name="static")
