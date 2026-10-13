import os
import yaml
import asyncio
import logging
from cachetools import TTLCache

logger = logging.getLogger("summarizer")

# Cache summaries by frozen signal set to prevent redundant Gemini API calls
_summary_cache = TTLCache(maxsize=500, ttl=86400)

def load_playbooks():
    try:
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'agent', 'playbooks.yaml')
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
            return data.get('playbooks', [])
    except Exception:
        return []

def generate_soc_report(alert: dict) -> str:
    """
    Generates a structured, professional SOC markdown report based on
    detected threat signals and incident playbooks.
    """
    signals = alert.get('signals', [])
    ip = alert.get('ip', 'Unknown Host')
    user = alert.get('user', 'unknown')
    country = alert.get('country') or alert.get('country_name') or 'Unknown'
    severity = alert.get('severity', 'LOW')
    score = alert.get('risk_score', 0)
    flag = alert.get('flag', '')

    playbooks = load_playbooks()
    matched = [
        p for p in playbooks 
        if any(sig.lower().replace("_", " ") in p.get('threat', '').lower() for sig in signals)
    ]
    
    if matched:
        steps_md = "\n".join([f"{i+1}. **{p.get('threat', 'Threat')}**: {p.get('action', 'Remediate')} — {p.get('description', '')}" for i, p in enumerate(matched)])
    else:
        steps_md = "1. **Triage Telemetry**: Inspect HTTP headers, user-agent, and query payloads for anomalies.\n2. **Network Perimeter**: Enforce rate-limiting or firewall drop rule on origin IP if malicious behavior persists."

    return f"""### 🚨 Executive Summary
Autonomous security inspection flagged a **{severity}** incident (Calculated Risk Score: **{score}/100**) originating from **{ip}** ({country} {flag}) targeting user account **{user}**. The threat profile matches automated exploitation patterns requiring proactive SOC containment.

### 🔍 Technical Analysis & Root Causes
- **Trigger Signals**: Detected threat vectors: `{", ".join(signals) if signals else "BEHAVIORAL_ANOMALY"}`.
- **Anomaly Score Driver**: Machine learning isolation forest and heuristic correlation identified out-of-band traffic exceeding baseline thresholds.
- **Network Perimeter Context**: Ingress connection from `{ip}` located in `{country}`.

### 🛠️ Actionable Remediation Steps
{steps_md}"""

def summarize_safe(alert):
    """
    Generates AI report using Google Gemini if API key is valid,
    with an immediate structured SOC template as reliable fallback.
    """
    signals = alert.get('signals', [])
    cache_key = tuple(sorted(signals)) if signals else ("NO_SIGNAL",)
    if cache_key in _summary_cache:
        return _summary_cache[cache_key]

    base_report = generate_soc_report(alert)
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        _summary_cache[cache_key] = base_report
        return base_report

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel("gemini-2.0-flash")
        playbooks = load_playbooks()
        matched = [
            p for p in playbooks 
            if any(sig.lower().replace("_", " ") in p.get('threat', '').lower() for sig in signals)
        ]
        
        playbook_text = "\n".join([f"- Threat: {p['threat']} | Action: {p['action']} | Desc: {p['description']}" for p in matched]) if matched else "Standard SOC triage playbooks."

        prompt = f"""
        Act as a Senior Cyber Security Analyst and Incident Responder for Sentinel-AI.
        Generate a concise, high-value incident report in strict markdown.

        ALERT CONTEXT:
        - User Account: {alert.get('user', 'Unknown')}
        - Origin IP: {alert.get('ip')}
        - Geolocation: {alert.get('city', 'Unknown')}, {alert.get('country', 'Unknown')}
        - Detected Threat Signals: {signals}
        - Assigned Severity Level: {alert.get('severity', 'LOW')} (Risk Score: {alert.get('risk_score', 0)})

        PLAYBOOK GUIDANCE:
        {playbook_text}

        FORMAT STRICTLY AS:
        ### 🚨 Executive Summary
        [1-2 sentences summarizing threat and potential impact]

        ### 🔍 Technical Analysis & Root Causes
        - [Specific trigger explanation for detected signals]
        - [Anomaly risk drivers]

        ### 🛠️ Actionable Remediation Steps
        1. [Remediation step based on playbook]
        2. [Remediation step based on playbook]
        """

        response = model.generate_content(prompt)
        text = response.text if response and hasattr(response, 'text') else None
        if text and len(text.strip()) > 30:
            _summary_cache[cache_key] = text.strip()
            return text.strip()
    except Exception as e:
        logger.warning(f"Gemini API generation failed ({e}), using autonomous SOC report.")

    _summary_cache[cache_key] = base_report
    return base_report

async def summarize_alert_background(alert, alerts_collection=None, fallback_alerts=None, broadcaster_callback=None):
    """
    Executes summarization in a non-blocking thread, caches the result,
    persists it onto the alert record, and notifies SSE subscribers.
    """
    loop = asyncio.get_running_loop()
    summary = await loop.run_in_executor(None, summarize_safe, alert)

    alert["summary"] = summary
    alert_id = str(alert.get("_id", ""))

    if alert_id:
        if alerts_collection is not None:
            try:
                from bson import ObjectId
                try:
                    oid = ObjectId(alert_id)
                    await alerts_collection.update_one({"_id": oid}, {"$set": {"summary": summary}})
                except Exception:
                    await alerts_collection.update_one({"_id": alert_id}, {"$set": {"summary": summary}})
            except Exception:
                pass

        if fallback_alerts:
            for fa in fallback_alerts:
                if str(fa.get("_id", "")) == alert_id:
                    fa["summary"] = summary
                    break

    # Fix: pass event_type and data as two arguments to broadcaster_callback
    if broadcaster_callback:
        try:
            await broadcaster_callback("alert_updated", {
                "alert_id": alert_id,
                "summary": summary,
                "alert": alert
            })
        except Exception as e:
            logger.warning(f"SSE summary broadcast failed: {e}")

    return summary
