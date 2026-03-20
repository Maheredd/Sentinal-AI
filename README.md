# AI Cloud Security Agent

A modernized AI-driven security monitoring system that detects threats in real-time using rule-based logic and Machine Learning with Isolation Forest. It features a React-based "Sentinel AI" dashboard for visualization and includes capabilities for alerting via email.

## Features

- **Real-Time Monitoring**: Ingests logs via API and analyzes them instantly.
- **Threat Detection**:
  - **Rule-Based**: Brute Force, API Abuse, Impossible Travel, SQL Injection.
  - **ML-Based**: Anomaly detection using Isolation Forest.
- **AI Analysis**: Uses Google Gemini (via `google-generativeai`) to generate human-readable summaries of threats.
- **Interactive Dashboard (Sentinel-AI)**:
  - **Futuristic UI**: Glassmorphism design with continuous AI scanning animations and dark cybersecurity theme.
  - **Real-Time Visualization**: Animated threat cards, live system health status, and dynamic timeline of events.
  - **AI Agent Panel**: Visualizes the AI's "thinking" process with scanning and analysis states.
  - **Responsive Layout**: Modern grid architecture with a dedicated top navigation bar for easy access.
- **Alerting**:
  - Persistent storage in MongoDB.
  - Email notifications for HIGH/CRITICAL severity alerts via Gmail.

## Prerequisites

- **Python 3.9+**
- **Node.js v20+**
- **MongoDB** (Local or Atlas)

## Setup

### 1. Clone/Setup Project
Ensure you have the codebase.

### 2. Backend Setup
Navigate to the root directory:
```bash
# Create virtual environment
python -m venv venv
# Activate (Windows)
.\venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

Create a `.env` file in the root directory:
```ini
MONGO_URI=mongodb://localhost:27017
GEMINI_API_KEY=your_gemini_api_key
GMAIL_USER=your_email@gmail.com
GMAIL_PASSWORD=your_app_password
ALERT_RECIPIENT=recipient@example.com
```

### 3. Frontend Setup
Navigate to the frontend directory:
```bash
cd frontend
npm install
```

## Running the Application

### 1. Start Backend
From the root directory:
```bash
uvicorn main:app --reload --port 8000
```
The API will run at `http://localhost:8000`.

### 2. Start Frontend
From the `frontend` directory:
```bash
npm run dev
```
The dashboard will run at `http://localhost:5173`.

## Simulating Attacks

To see the system in action, run the simulation script which generates various attack patterns:

```bash
python simulate_attacks.py
```
This will send logs for:
- SQL Injection
- Brute Force
- API Abuse
- Suspicious IP / Impossible Travel

Check the Dashboard to see these alerts appear in real-time.

## Testing

Run the automated test suite to verify system integrity:

```bash
python -m pytest tests/
```
