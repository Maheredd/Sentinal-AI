import time
from agent.memory import failed_logins, api_hits, user_locations

WINDOW = 60

def apply_rules(log):
    signals = []
    now = time.time()

    if log["event"] == "LOGIN_FAILED":
        failed_logins[log["ip"]].append(now)
        failed_logins[log["ip"]] = [t for t in failed_logins[log["ip"]] if now - t < WINDOW]
        signals.append("FAILED_LOGIN")

        if len(failed_logins[log["ip"]]) >= 5:
            signals.append("BRUTE_FORCE")

    if log["event"] == "API_REQUEST":
        api_hits[log["ip"]].append(now)
        api_hits[log["ip"]] = [t for t in api_hits[log["ip"]] if now - t < WINDOW]

        if len(api_hits[log["ip"]]) > 20:
            signals.append("API_ABUSE")

    # Geolocation Rules
    # Uses enriched data from ipstack (country_name) or raw log (country)
    country = log.get("country_name") or log.get("country")
    
    if log["user"] and country:
        # Initialize user location history if empty
        if len(user_locations[log["user"]]) == 0:
             user_locations[log["user"]].add(country)
        
        elif country not in user_locations[log["user"]]:
            # It's a new country for this user
            signals.append("NEW_LOCATION")
            
            # Simple heuristic for impossible travel: 
            # If they were seen in another country very recently (e.g. < 4 hours), flag as IMPOSSIBLE_TRAVEL
            # For now, we just rely on it being a 'new' location as a signal, 
            # and let the risk scorer decide severity. 
            # To properly do impossible travel we need timestamps of last country access.
            # We will use the existing IMPOSSIBLE_TRAVEL tag for clarity if it's a *change* 
            # but strictly speaking 'new' detection is safer.
            
            # Let's keep existing logic for IMPOSSIBLE_TRAVEL roughly:
            # If we have history, and this is new, it's at least suspicious.
            pass

        user_locations[log["user"]].add(country)

    # SQL Injection Detection
    sqli_patterns = ["' or 1=1", "union select", "drop table", "--", "exec("]
    payload_str = str(log.get("payload", "")).lower() + str(log.get("query_params", "")).lower()
    if any(p in payload_str for p in sqli_patterns):
        signals.append("SQL_INJECTION")

    return signals

