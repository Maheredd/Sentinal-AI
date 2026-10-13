import time
import math
from agent.memory import failed_logins, api_hits, user_locations, user_last_location

WINDOW = 60 # 60 second detection window for brute-force and api-abuse
MAX_COMMERCIAL_FLIGHT_SPEED_KMH = 900.0 # Standard commercial passenger cruising speed

def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great circle distance between two points on the earth in km."""
    R = 6371.0 # Earth's radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def apply_rules(log):
    signals = []
    now = log.get("timestamp") or time.time()

    # 1. Failed Login & Brute Force
    if log.get("event") == "LOGIN_FAILED":
        ip = log.get("ip") or "unknown"
        history = failed_logins[ip]
        history.append(now)
        # Retain only hits in WINDOW
        valid_hits = [t for t in history if now - t <= WINDOW]
        failed_logins[ip] = valid_hits
        signals.append("FAILED_LOGIN")

        if len(valid_hits) >= 5:
            signals.append("BRUTE_FORCE")

    # 2. API Abuse Detection
    if log.get("event") == "API_REQUEST":
        ip = log.get("ip") or "unknown"
        history = api_hits[ip]
        history.append(now)
        valid_hits = [t for t in history if now - t <= WINDOW]
        api_hits[ip] = valid_hits

        if len(valid_hits) > 20:
            signals.append("API_ABUSE")

    # 3. Geolocation & Time-Aware Impossible Travel
    user = log.get("user")
    country = log.get("country_name") or log.get("country")
    lat = float(log.get("latitude") or log.get("lat") or 0.0)
    lon = float(log.get("longitude") or log.get("lon") or 0.0)

    if user and user != "unknown" and country and country not in ["Local Network", "Unknown"]:
        known_countries = user_locations[user]
        last_loc = user_last_location.get(user)

        if not known_countries or not last_loc:
            # First time user is observed
            known_countries.add(country)
            user_locations[user] = known_countries
            user_last_location[user] = {
                "country": country,
                "timestamp": now,
                "lat": lat,
                "lon": lon
            }
        else:
            prev_country = last_loc.get("country")
            prev_ts = last_loc.get("timestamp", now)
            prev_lat = float(last_loc.get("lat", 0.0))
            prev_lon = float(last_loc.get("lon", 0.0))
            time_diff_hours = max((now - prev_ts) / 3600.0, 0.0001)

            if country != prev_country:
                # User has changed country. Check if implied velocity is impossible.
                is_impossible = False
                if prev_lat != 0.0 and prev_lon != 0.0 and lat != 0.0 and lon != 0.0:
                    distance_km = haversine_km(prev_lat, prev_lon, lat, lon)
                    implied_speed = distance_km / time_diff_hours
                    if distance_km > 300 and implied_speed > MAX_COMMERCIAL_FLIGHT_SPEED_KMH:
                        is_impossible = True
                else:
                    # Without coordinates, jumping countries in under 2 hours is considered impossible
                    if (now - prev_ts) < 7200:
                        is_impossible = True

                if is_impossible:
                    signals.append("IMPOSSIBLE_TRAVEL")
                
                # Check if this is a location the user has never visited before
                if country not in known_countries:
                    signals.append("NEW_LOCATION")

            # Update history and latest coordinates
            known_countries.add(country)
            user_locations[user] = known_countries
            user_last_location[user] = {
                "country": country,
                "timestamp": now,
                "lat": lat,
                "lon": lon
            }

    # 4. SQL Injection Detection across payload, query_params, and body
    sqli_patterns = [
        "' or 1=1",
        "union select",
        "drop table",
        "--",
        "exec(",
        "information_schema",
        "benchmark(",
        "sleep("
    ]
    payload_str = (
        str(log.get("payload", "")).lower()
        + " "
        + str(log.get("query_params", "")).lower()
        + " "
        + str(log.get("body", "")).lower()
    )
    if any(p in payload_str for p in sqli_patterns):
        signals.append("SQL_INJECTION")

    return list(dict.fromkeys(signals)) # deduplicate signals while preserving order
