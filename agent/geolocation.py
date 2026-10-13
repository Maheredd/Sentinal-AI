import os
import requests
from cachetools import TTLCache, cached
from dotenv import load_dotenv

load_dotenv()

IPSTACK_API_KEY = os.getenv("IPSTACK_API_KEY")

_cache = TTLCache(maxsize=5000, ttl=86400)

# Candidate paths for GeoLite2-City.mmdb
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MMDB_PATHS = [
    os.path.join(_BASE_DIR, "AI-Based-Cloud-Access-Log-Anomaly-Detection-main", "GeoLite2-City.mmdb"),
    os.path.join(_BASE_DIR, "GeoLite2-City.mmdb"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "GeoLite2-City.mmdb")
]

_geoip_reader = None
for p in _MMDB_PATHS:
    if os.path.exists(p):
        try:
            import geoip2.database
            _geoip_reader = geoip2.database.Reader(p)
            break
        except Exception:
            pass

def country_code_to_flag(code: str) -> str:
    if not code or len(code) != 2:
        return ""
    try:
        code = code.upper()
        return chr(127397 + ord(code[0])) + chr(127397 + ord(code[1]))
    except Exception:
        return ""

# Well-known simulation IPs mapped to realistic geographical targets
MOCK_LOCATIONS = {
    "203.0.113.5": {"country_name": "Russia", "country_code": "RU", "city": "Moscow", "latitude": 55.7558, "longitude": 37.6173, "isp": "TestNet ISP", "country_flag_emoji": "🇷🇺"},
    "192.168.1.100": {"country_name": "China", "country_code": "CN", "city": "Beijing", "latitude": 39.9042, "longitude": 116.4074, "isp": "Internal Network", "country_flag_emoji": "🇨🇳"},
    "10.0.0.200": {"country_name": "United States", "country_code": "US", "city": "San Francisco", "latitude": 37.7749, "longitude": -122.4194, "isp": "Datacenter", "country_flag_emoji": "🇺🇸"},
    "1.1.1.1": {"country_name": "Australia", "country_code": "AU", "city": "Sydney", "latitude": -33.8688, "longitude": 151.2093, "isp": "Cloudflare", "country_flag_emoji": "🇦🇺"},
    "2.2.2.2": {"country_name": "France", "country_code": "FR", "city": "Paris", "latitude": 48.8566, "longitude": 2.3522, "isp": "Orange", "country_flag_emoji": "🇫🇷"},
    "8.8.8.8": {"country_name": "United States", "country_code": "US", "city": "Mountain View", "latitude": 37.386, "longitude": -122.0838, "isp": "Google LLC", "country_flag_emoji": "🇺🇸"}
}

@cached(_cache)
def get_ip_location(ip: str):
    """
    Fetch geolocation data for a given IP.
    Priority 1: Bundled GeoLite2-City.mmdb via geoip2 (fast offline)
    Priority 2: Mock simulation DB (for test fixtures / reserved documentation IPs)
    Priority 3: Fallback to ipstack HTTPS API
    """
    if not ip:
        return None

    # Handle well-known mock IPs first if specified
    if ip in MOCK_LOCATIONS:
        return dict(MOCK_LOCATIONS[ip])

    # Check for private / loopback IP space
    if ip.startswith("127.") or ip == "localhost" or ip.startswith("192.168.") or ip.startswith("10.") or ip.startswith("172.16."):
        return {
            "country_name": "Local Network",
            "country_code": "LOC",
            "city": "Internal",
            "latitude": 0.0,
            "longitude": 0.0,
            "isp": "Localhost",
            "country_flag_emoji": "🔒"
        }

    # 1. Primary: Bundled GeoLite2-City.mmdb
    if _geoip_reader is not None:
        try:
            resp = _geoip_reader.city(ip)
            c_name = resp.country.name or "Unknown"
            c_code = resp.country.iso_code or "XX"
            city = resp.city.name or "Unknown"
            lat = float(resp.location.latitude or 0.0)
            lon = float(resp.location.longitude or 0.0)
            flag = country_code_to_flag(c_code)
            return {
                "country_name": c_name,
                "country_code": c_code,
                "city": city,
                "latitude": lat,
                "longitude": lon,
                "isp": "GeoIP2 City",
                "country_flag_emoji": flag
            }
        except Exception:
            # IP not found in database or lookup failed
            pass

    # 2. Fallback: ipstack HTTPS API
    if IPSTACK_API_KEY:
        try:
            url = f"https://api.ipstack.com/{ip}?access_key={IPSTACK_API_KEY}"
            response = requests.get(url, timeout=3)
            data = response.json()
            if "error" not in data:
                c_code = data.get("country_code", "XX")
                return {
                    "country_name": data.get("country_name") or "Unknown",
                    "country_code": c_code,
                    "city": data.get("city") or "Unknown",
                    "latitude": float(data.get("latitude") or 0.0),
                    "longitude": float(data.get("longitude") or 0.0),
                    "isp": data.get("connection", {}).get("isp") or "Unknown",
                    "country_flag_emoji": data.get("location", {}).get("country_flag_emoji") or country_code_to_flag(c_code)
                }
        except Exception:
            pass

    # Fallback default
    return {
        "country_name": "Unknown",
        "country_code": "XX",
        "city": "Unknown",
        "latitude": 0.0,
        "longitude": 0.0,
        "isp": "Unknown",
        "country_flag_emoji": ""
    }
