import time
from datetime import datetime, timezone

def normalize(raw: dict):
    ts = raw.get("timestamp")
    if ts is None:
        ts = time.time()
    elif isinstance(ts, str):
        try:
            ts = float(ts)
        except ValueError:
            try:
                ts = datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
            except Exception:
                ts = time.time()

    try:
        dt = datetime.fromtimestamp(float(ts), tz=timezone.utc)
    except Exception:
        dt = datetime.now(timezone.utc)
        ts = dt.timestamp()

    hour = raw.get("hour")
    if hour is None or not (0 <= hour <= 23):
        hour = dt.hour

    day_of_week = raw.get("day_of_week")
    if day_of_week is None or not (0 <= day_of_week <= 6):
        day_of_week = dt.weekday()

    success = raw.get("success")
    if success is None:
        event = str(raw.get("event", "")).upper()
        if "FAILED" in event or "ERROR" in event or "FAIL" in event:
            success = False
        else:
            success = True
    else:
        success = bool(success)

    body_val = raw.get("body", "")
    if body_val is None:
        body_val = ""
    elif not isinstance(body_val, str):
        body_val = str(body_val)

    payload_val = raw.get("payload", "")
    if payload_val is None:
        payload_val = ""
    elif not isinstance(payload_val, str):
        payload_val = str(payload_val)

    return {
        "timestamp": float(ts),
        "ip": str(raw.get("ip") or ""),
        "user": str(raw.get("user") or "unknown"),
        "event": str(raw.get("event") or ""),
        "endpoint": str(raw.get("endpoint") or ""),
        "country": str(raw.get("country") or ""),
        "query_params": str(raw.get("query_params") or ""),
        "payload": payload_val,
        "body": body_val,
        "hour": int(hour),
        "day_of_week": int(day_of_week),
        "success": success
    }
