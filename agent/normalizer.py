import time

def normalize(raw: dict):
    return {
        "timestamp": raw.get("timestamp", time.time()),
        "ip": raw.get("ip"),
        "user": raw.get("user"),
        "event": raw.get("event"),
        "endpoint": raw.get("endpoint"),
        "country": raw.get("country"),
        "query_params": raw.get("query_params", ""),
        "payload": raw.get("payload", "")
    }
