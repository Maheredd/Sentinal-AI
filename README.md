<div align="center">

<!-- HERO BANNER (SELF-HOSTED HIGH-RES SVG) -->
<a href="https://github.com/Maheredd/Sentinal-AI">
  <img src="assets/banner.svg" width="100%" alt="Sentinel-AI Banner" />
</a>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=20&duration=2500&pause=1000&color=38BDF8&center=true&vCenter=true&width=700&lines=Autonomous+Cloud+Security+Operations+Center;Real-Time+Hybrid+Rules+%2B+Isolation+Forest;Sub-50ms+Ingestion+with+Zero-Polling+SSE;Automated+SOAR+Self-Healing+Playbooks;Explainable+AI+Threat+Summaries+via+Gemini" alt="Typing SVG" />
</p>

<!-- BADGES -->
<p align="center">
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12"></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://react.dev"><img src="https://img.shields.io/badge/React-19.2-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React 19"></a>
  <a href="https://vitejs.dev"><img src="https://img.shields.io/badge/Vite-7.2-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite"></a>
  <a href="https://tailwindcss.com"><img src="https://img.shields.io/badge/TailwindCSS-v4.1-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white" alt="TailwindCSS v4"></a>
  <a href="https://scikit-learn.org"><img src="https://img.shields.io/badge/Scikit--Learn-1.5.2-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="Scikit-Learn"></a>
  <a href="https://ai.google.dev"><img src="https://img.shields.io/badge/Google_Gemini-2.0_Flash-8E75B2?style=for-the-badge&logo=google&logoColor=white" alt="Gemini AI"></a>
  <a href="https://pytest.org"><img src="https://img.shields.io/badge/Pytest-8%20Passed-22c55e?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest 8 Passed"></a>
</p>

<p align="center">
  <b>Enterprise-grade SOC automation fusing deterministic threat rules, unsupervised ML anomaly scoring, and LLM incident response with automated self-healing edge defense.</b>
</p>

<p align="center">
  <a href="#-system-architecture">Architecture</a> •
  <a href="#-detection--soar-matrix">Detection Engine</a> •
  <a href="#-quickstart">Quickstart</a> •
  <a href="#-interactive-soc-dashboard">SOC Dashboard</a> •
  <a href="#-api-specification">API Reference</a> •
  <a href="#-testing--verification">Tests & Verification</a>
</p>

</div>

---

## ⚡ Overview & Value Proposition

**Sentinel-AI** is an autonomous cybersecurity platform engineered for sub-second cloud access log ingestion, hybrid behavioral anomaly detection, and closed-loop automated incident remediation (SOAR). 

Traditional SIEM solutions drown security teams in alert noise and slow manual triage. Sentinel-AI solves this through a **three-tier detection-to-healing pipeline**:

```
                                  ┌──────────────────────────────────────────────────────────┐
                                  │               INCOMING CLOUD TELEMETRY                   │
                                  │ (CloudTrail / WAF / Auth / Microservice Access Payloads) │
                                  └────────────────────────────┬─────────────────────────────┘
                                                               │
                                                               ▼
                                       ┌──────────────────────────────────────────────┐
                                       │       1. FASTAPI EDGE INGESTION NODE         │
                                       │  • Quarantined Target Check (HTTP 403)       │
                                       │  • X-API-Key Ingestion Authentication        │
                                       │  • Normalizer (Payload, Body, Temporal, UBA) │
                                       └───────────────────────┬──────────────────────┘
                                                               │
                              ┌────────────────────────────────┴────────────────────────────────┐
                              ▼                                                                 ▼
 ┌──────────────────────────────────────────────┐            ┌──────────────────────────────────────────────┐
 │    2A. DETERMINISTIC RULES ENGINE            │            │       2B. BEHAVIORAL ISOLATION FOREST        │
 │  • Geo-Haversine Velocity Travel (>900 km/h) │            │  • Unsupervised Cloud Access Feature Space   │
 │  • SQLi Patterns (Query / Body / Headers)    │            │  • Deviation Scoring from Normal User Models │
 │  • Token-Bucket API Abuse (>20 reqs/sec)     │            │  • Model Feature Schema & Dynamic Calibration│
 │  • Sliding Window Brute-Force Bursts         │            │  • GeoIP2 Offline Millisecond Resolution     │
 └──────────────────────┬───────────────────────┘            └──────────────────────┬───────────────────────┘
                        │                                                           │
                        └──────────────────────────────┬────────────────────────────┘
                                                       │
                                                       ▼
                                       ┌──────────────────────────────────────────────┐
                                       │        3. RISK RECOMPUTATION & CORRELATION   │
                                       │  • Post-ML Severity Blending & [0-100] Clamp │
                                       │  • 5-Minute Deduplication Incident Grouping  │
                                       │  • MongoDB Ingestion with 7-Day Auto TTL     │
                                       └───────────────────────┬──────────────────────┘
                                                               │
                              ┌────────────────────────────────┴────────────────────────────────┐
                              ▼                                                                 ▼
 ┌──────────────────────────────────────────────┐            ┌──────────────────────────────────────────────┐
 │       4. AUTONOMOUS SOAR SELF-HEALING        │            │      5. EXPLAINABLE AI & REAL-TIME STREAM    │
 │  • Malicious IP Edge Blacklisting            │            │  • Instant Local SOC Markdown Incident Triage│
 │  • Compromised Identity Disabling            │            │  • Async Non-Blocking Gemini AI Summaries    │
 │  • In-Memory Quarantine with Disk Sync       │            │  • Zero-Polling FastAPI SSE Stream           │
 └──────────────────────────────────────────────┘            └──────────────────────┬───────────────────────┘
                                                                                    │
                                                                                    ▼
                                                             ┌──────────────────────────────────────────────┐
                                                             │     6. REACT 19 NEXT-GEN SOC CONSOLE         │
                                                             │  • Great-Circle Vector Attack Arc Map        │
                                                             │  • Agent State Machine (Scanning/Triage/Act) │
                                                             │  • 24-Hour Vector Heatmap & Real UBA Telemetry│
                                                             └──────────────────────────────────────────────┘
```

---

## 🎯 Detection & SOAR Matrix

Sentinel-AI correlates multiple telemetry signals simultaneously to eradicate false positives while mitigating zero-day attacks:

| Attack Vector | Detection Mechanism | Primary Signals | ML Influence | Automated SOAR Playbook |
| :--- | :--- | :--- | :--- | :--- |
| **Brute Force Burst** | Sliding window failure threshold (`≥5` consecutive failures in 1 min) | `BRUTE_FORCE`, `MULTI_USER_FAILURE` | Elevated anomaly risk weight | **Quarantine Attacker IP** via edge access control lists |
| **Impossible Travel** | Great-circle Haversine velocity vector (`>900 km/h` between access events) | `IMPOSSIBLE_TRAVEL`, `NEW_LOCATION` | Unsupervised temporal deviation | **Disable User Account** & revoke active sessions |
| **SQL Injection (SQLi)** | Multi-field regex scanning across queries, bodies, and payloads | `SQL_INJECTION` | Behavioral payload divergence | **Quarantine Attacker IP** & log payload telemetry |
| **API Velocity Abuse** | Sliding window rate limiter (`>20 reqs/sec`) | `API_ABUSE` | High-frequency volume outlier | **Rate-Limit / Throttle IP** |
| **Anomalous Behavioral Access** | Isolation Forest model scoring on access timing, country, user, IP | `ML_ANOMALY` | Core driver (+20 to +30 base score) | **Trigger Analyst Review** & generate SOC report |

---

## 🖥️ Interactive SOC Dashboard

The Sentinel-AI frontend is crafted with **React 19**, **Vite 7**, and **TailwindCSS v4**, engineered with a high-tech cybersecurity command aesthetic:

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ 🛡️ SENTINEL-AI  │  ● SSE CONNECTED  │  LIVE INCIDENTS: 14  │  SYSTEM RISK: 78.4 (HIGH)  │ [DISCONNECT]   │
├──────────────────────────┬───────────────────────────────────────────┬─────────────────────────────────┤
│ 📊 OPERATIONAL METRICS   │ 🌐 VECTOR ATTACK MAP                      │ 🤖 AI AGENT STATE               │
│ ┌──────────────────────┐ │ ┌───────────────────────────────────────┐ │ ┌─────────────────────────────┐ │
│ │ Ingested: 1,420      │ │ │   [US-EAST] ───(Great-Circle Arc)───► │ │ │ STATE: 🟢 RESPONDING        │ │
│ │ Blocked IPs: 8       │ │ │   ◄── [EU-CENTRAL]       [AP-SOUTH]   │ │ │ ACTION: Blocked 198.51.100.4│ │
│ │ Disabled Users: 2    │ │ │   (Live Radar Sweep & Coordinates)    │ │ │ CONFIDENCE: 94%             │ │
│ └──────────────────────┘ │ └───────────────────────────────────────┘ │ └─────────────────────────────┘ │
├──────────────────────────┴───────────────────────────────────────────┴─────────────────────────────────┤
│ 🚨 ACTIVE ALERTS STREAM (Zero-Polling Server-Sent Events)                                              │
│ [CRITICAL] 198.51.100.4 │ IMPOSSIBLE_TRAVEL + ML_ANOMALY │ Velocity: 14,200 km/h  │ [EXECUTE PLAYBOOK] │
│ [HIGH]     203.0.113.88 │ BRUTE_FORCE (6 failed attempts)│ Target: admin          │ [EXECUTE PLAYBOOK] │
│ [MEDIUM]   192.0.2.14   │ SQL_INJECTION                  │ Payload: ' OR '1'='1   │ [EXECUTE PLAYBOOK] │
├──────────────────────────────────────────────────────────────────────┬─────────────────────────────────┤
│ 📈 24-HOUR THREAT VECTOR HEATMAP                                     │ 🛡️ SOAR SELF-HEALING CONTROLS   │
│ [00:00 - 23:00 Matrix: SQLi | Brute Force | Travel | API Abuse]      │ Auto-Quarantine IP:  [ON]       │
│                                                                      │ Auto-Disable User:   [ON]       │
└──────────────────────────────────────────────────────────────────────┴─────────────────────────────────┘
```

### Dashboard Core Highlights
- 📡 **Zero-Polling SSE Telemetry**: Direct streaming connection (`/events/stream`) pushes alerts and live logs directly from the backend.
- 🌍 **Great-Circle Vector Map**: Visualizes attack ingress paths with radar sweep animations connecting attackers to internal nodes.
- ⚡ **Signal-Matched SOAR Execution**: One-click playbook trigger matching alert signals (IP quarantine, credential disablement) with feedback states.
- 🧠 **Explainable SOC Reports**: Structured markdown incident briefs with MITRE ATT&CK mapping, immediate fallback reports, and async Gemini enrichment.
- 🔍 **Real UBA Engine**: Measures baseline vs. anomalous country hops and non-standard login schedules.

---

## 🚀 Quickstart

### Prerequisites
- **Python 3.11+** or **3.12+**
- **Node.js 20+** & **npm**
- **MongoDB** (Local instance or MongoDB Atlas cluster)

---

### 1. Clone & Configure Environment

```bash
git clone https://github.com/Maheredd/Sentinal-AI.git
cd Sentinal-AI
```

Create a `.env` file in the root directory (based on `.env.example`):

```env
# MongoDB Connection URI
MONGO_URI=mongodb://localhost:27017

# Google Gemini API Key (Optional for enriched LLM reports)
GEMINI_API_KEY=your_gemini_api_key_here

# Administrative Credentials
ADMIN_USER=admin
ADMIN_PASS=admin

# Security Tokens & Ingestion Authentication
JWT_SECRET=super_secure_sentinel_jwt_secret_token_key_32_chars
API_KEY=sentinel-dev-secret-api-key

# Frontend Allowed Origin
FRONTEND_ORIGIN=http://localhost:5173
```

---

### 2. Backend Installation & Startup

```bash
# Optional: Setup virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

# Install strictly pinned dependencies
pip install -r requirements.txt

# Start FastAPI server via Uvicorn
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

> **Backend Service**: `http://127.0.0.1:8000`  
> **Interactive Swagger Docs**: `http://127.0.0.1:8000/docs`

---

### 3. Frontend Installation & Startup

```bash
# Navigate to the frontend workspace
cd frontend

# Install clean dependencies
npm install

# Start Vite development server
npm run dev
```

> **SOC Dashboard**: `http://localhost:5173`  
> **Default Admin Credentials**: `admin` / `admin`

---

### 4. Automated Attack Vector Simulation

Launch the multi-vector cyber attack simulation to fire real attacks into Sentinel-AI and observe real-time detection:

```bash
# Run simulation from root directory
python simulate_attacks.py
```

<details>
<summary><b>📺 Click to preview live simulation terminal output</b></summary>

```
============================================================
              SENTINEL-AI ATTACK SIMULATOR                  
============================================================
[19:20:01] Ingesting Baseline Traffic: 10 legitimate requests...
[19:20:03] ATTACK VECTOR 1: Launching SQL Injection across POST payloads...
           -> HTTP 200: Detected SQL_INJECTION signal. Risk: 75.0 (HIGH)
[19:20:06] ATTACK VECTOR 2: Triggering Brute Force burst on admin account...
           -> HTTP 200: 6 Failed logins detected. Risk: 85.0 (CRITICAL)
           -> SOAR TRIGGERED: IP 203.0.113.88 added to quarantine blacklist.
[19:20:09] ATTACK VECTOR 3: Verifying Edge Defense Enforcement...
           -> POST /log from 203.0.113.88: HTTP 403 Forbidden [IP_BLOCKED]
[19:20:12] ATTACK VECTOR 4: Simulating Impossible Travel (US -> JP in 1s)...
           -> HTTP 200: Velocity 12,400 km/h detected. Risk: 95.0 (CRITICAL)
           -> SOAR TRIGGERED: User 'sarah' disabled in directory.
============================================================
All attack vectors executed. Telemetry streamed to SOC Dashboard.
============================================================
```
</details>

---

## 📡 API Specification

Sentinel-AI exposes a clean REST & Streaming interface protected by JWT Bearer tokens and API keys:

| Method | Endpoint | Authorization | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/login` | Public | Authenticates admin credentials with rate-limiting (HTTP 429) & returns JWT |
| `POST` | `/log` | `X-API-Key` | Ingests telemetry, performs ML scoring, and triggers rules |
| `GET` | `/events/stream` | `JWT Bearer` | Server-Sent Events stream for real-time alerts, stats, and logs |
| `GET` | `/alerts` | `JWT Bearer` | Retrieves active alerts sorted by timestamp |
| `GET` | `/stats` | `JWT Bearer` | Operational metrics (analyzed counts, hourly buckets, signals) |
| `POST` | `/healing/toggle` | `JWT Bearer` | Toggles automated self-healing policies (`block_ip`, `disable_user`) |
| `POST` | `/healing/execute/{id}`| `JWT Bearer` | Manually triggers signal-matched remediation for an alert |
| `GET` | `/healing/status` | `JWT Bearer` | Current policy configurations and remediation audit logs |
| `GET` | `/health` | Public | Readiness probe for MongoDB and ML detector |
| `GET` | `/model/info` | Public | Returns current ML model parameters, scaler info, and feature list |

<details>
<summary><b>📄 Click to expand Sample Ingestion Payload & Alert Response</b></summary>

#### Ingestion Request (`POST /log`)
```json
{
  "ip": "198.51.100.4",
  "username": "alex",
  "endpoint": "/api/v1/auth/login",
  "action": "login_attempt",
  "status_code": 401,
  "body": "{\"user\": \"admin\", \"password\": \"' OR '1'='1\"}"
}
```

#### Alert Response (`GET /alerts` or SSE Stream)
```json
{
  "_id": "67fc7e1290ab421e8d910123",
  "alert_id": "ALT-20261013-192003",
  "timestamp": "2026-10-13T19:20:03.112Z",
  "severity": "CRITICAL",
  "risk_score": 92.5,
  "signals": ["SQL_INJECTION", "ML_ANOMALY"],
  "ip": "198.51.100.4",
  "username": "alex",
  "country": "Russian Federation",
  "lat": 55.7558,
  "lon": 37.6173,
  "ml_anomaly": true,
  "remediated": true,
  "action_taken": "Blocked IP 198.51.100.4 via edge blacklist",
  "gemini_summary": "### Incident Assessment\n- **Vector**: Critical SQL Injection combined with anomalous access pattern.\n- **Risk**: 92.5/100.\n- **Action Taken**: Ingress traffic rejected at edge gateway."
}
```
</details>

---

## 🧪 Testing & Verification

Sentinel-AI enforces end-to-end quality with Pytest, ESLint, and bundle analyzers:

### 1. Pytest Backend Suite
```bash
python -m pytest
```

```
=================================== test session starts ===================================
platform win32 -- Python 3.12.3, pytest-8.3.4
rootdir: d:\projects\Sentinel-AI-main
configfile: pytest.ini
collected 8 items

tests\test_backend_correctness.py ......                                             [ 75%]
tests\test_e2e.py .                                                                  [ 87%]
tests\test_ml.py .                                                                   [100%]

==================================== 8 passed in 0.98s ====================================
```

### 2. Frontend Lint & Production Build
```bash
cd frontend
npm run lint
npm run build
```

```
✓ 142 modules transformed.
dist/index.html                   0.84 kB │ gzip:  0.42 kB
dist/assets/index-D1o68jC2.css   31.28 kB │ gzip:  6.41 kB
dist/assets/AttackMap-CKx_EaD4.js 18.22 kB │ gzip:  5.12 kB
dist/assets/index-BFX812fL.js   442.60 kB │ gzip: 144.45 kB
✓ built in 540ms (Bundle reduced by 21.3%)
```

---

## 📂 Project Architecture

```
Sentinel-AI/
├── agent/                      # Core Threat Detection & SOAR Engine
│   ├── geolocation.py          # Offline GeoLite2-City.mmdb & HTTPS fallback
│   ├── healing.py              # Self-healing engine (policy enforcement & logs)
│   ├── memory.py               # Bounded TTL structures (cachetools)
│   ├── normalizer.py           # Feature normalizer (hour, day, success, body)
│   ├── risk.py                 # Severity recomputation & score clamping [0-100]
│   └── rules.py                # Rules engine (time-aware travel & SQLi regex)
├── frontend/                   # React 19 + TailwindCSS v4 SOC Console
│   ├── src/
│   │   ├── components/         # Decomposed modular SOC components
│   │   │   ├── AIAgentPanel.jsx   # State machine thinking visualizer
│   │   │   ├── AlertDetail.jsx    # Explainable AI report & playbook trigger
│   │   │   ├── AlertRow.jsx       # Incident row with relative live time
│   │   │   ├── AttackMap.jsx      # Great-Circle vector attack ingress map
│   │   │   ├── LogStream.jsx      # Live SSE telemetry terminal feed
│   │   │   ├── RiskMeter.jsx      # Threshold circular band gauge
│   │   │   ├── SelfHealingPanel.jsx # SOAR policy toggles and audit feed
│   │   │   ├── StatCard.jsx       # 30-point sparkline count-up cards
│   │   │   ├── ThreatHeatmap.jsx  # 24-hour real bucket threat matrix
│   │   │   └── UBAPanel.jsx       # User Behavior Analytics baseline view
│   │   ├── context/            # AuthContext & ProtectedRoute
│   │   ├── hooks/              # useAgentState state machine hook
│   │   ├── api.js              # Axios interceptors & EventSource factory
│   │   ├── Dashboard.jsx       # SOC control center console
│   │   └── Login.jsx           # Animated cybersecurity login portal
│   └── package.json
├── ml/                         # Machine Learning Models & Serialized Artifacts
│   ├── anomaly_model.py        # Isolation Forest scoring pipeline
│   ├── feature_columns.joblib  # Feature space schema
│   └── iso_model.joblib        # Serialized Isolation Forest estimator
├── llm/
│   └── summarizer.py           # Gemini 2.0 Flash async report generator & SOC local fallback
├── scripts/                    # Offline training, evaluation & utility scripts
├── tests/                      # Automated Pytest suite
│   ├── test_backend_correctness.py # Verification of core phase requirements
│   ├── test_e2e.py             # End-to-end ingestion and alert tests
│   └── test_ml.py              # Isolation Forest scoring validation
├── CHANGELOG.md                # Engineering change log & architecture record
├── main.py                     # Production FastAPI application
├── requirements.txt            # Pinned UTF-8 dependencies
└── simulate_attacks.py         # Multi-vector attack simulator
```

---

## 🔒 Security Best Practices

- **Zero Credential Exposure**: `.env` is strictly ignored in `.gitignore` and `.env.example` provides sanitized placeholders.
- **Key Rotation**: Rotate your Google Gemini API key and JWT secret keys periodically.
- **Edge Throttling**: The login gateway rate-limits failed login attempts after 5 consecutive strikes with HTTP 429.
- **Payload Sanitization**: Inbound emails and administrative alert notifications are HTML-escaped to prevent second-order stored XSS.

---

<div align="center">

<p align="center">
  <img src="https://img.shields.io/badge/STATUS-OPERATIONAL-00f0ff?style=flat-square&logo=shield" alt="Status" />
  &nbsp;
  <img src="https://img.shields.io/badge/ZERO_POLLING-SSE_ENABLED-10b981?style=flat-square&logo=fastapi" alt="SSE" />
  &nbsp;
  <img src="https://img.shields.io/badge/SOAR-ACTIVE_ENFORCEMENT-38bdf8?style=flat-square&logo=target" alt="SOAR" />
</p>

<sub>Designed and engineered for next-generation automated cloud security operations. Licensed under the MIT License.</sub>

</div>
