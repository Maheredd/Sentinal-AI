import os
import requests
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()

IPSTACK_API_KEY = os.getenv("IPSTACK_API_KEY")

@lru_cache(maxsize=1000)
def get_ip_location(ip: str):
    """
    Fetch geolocation data for a given IP using ipstack API.
    Uses LRU cache to minimize API calls.
    """
    if not IPSTACK_API_KEY:
        # Fallback if no key is provided, useful for dev/testing without key
        return {
            "country_name": "Unknown",
            "country_code": "XX",
            "city": "Unknown",
            "latitude": 0.0,
            "longitude": 0.0,
            "isp": "Unknown"
        }

    # Mock Locations for Simulation Script IPs (to ensure they show on map)
    mock_db = {
        "203.0.113.5": {"country_name": "Russia", "country_code": "RU", "city": "Moscow", "latitude": 55.7558, "longitude": 37.6173, "isp": "TestNet ISP", "country_flag_emoji": "🇷🇺"},
        "192.168.1.100": {"country_name": "China", "country_code": "CN", "city": "Beijing", "latitude": 39.9042, "longitude": 116.4074, "isp": "Internal Network", "country_flag_emoji": "🇨🇳"},
        "10.0.0.200": {"country_name": "United States", "country_code": "US", "city": "San Francisco", "latitude": 37.7749, "longitude": -122.4194, "isp": "Datacenter", "country_flag_emoji": "🇺🇸"},
        "1.1.1.1": {"country_name": "Australia", "country_code": "AU", "city": "Sydney", "latitude": -33.8688, "longitude": 151.2093, "isp": "Cloudflare", "country_flag_emoji": "🇦🇺"},
        "2.2.2.2": {"country_name": "France", "country_code": "FR", "city": "Paris", "latitude": 48.8566, "longitude": 2.3522, "isp": "Orange", "country_flag_emoji": "🇫🇷"}
    }
    
    if ip in mock_db:
        return mock_db[ip]

    # Skip local IPs (if not in mock_db)
    if ip.startswith("127.0.0.") or ip == "localhost" or ip.startswith("192.168.") or ip.startswith("10."):
        return {
            "country_name": "Local Network",
            "country_code": "LOC",
            "city": "Local",
            "latitude": 0.0,
            "longitude": 0.0,
            "isp": "Localhost"
        }

    url = f"http://api.ipstack.com/{ip}?access_key={IPSTACK_API_KEY}"
    
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        
        if "error" in data:
            print(f"IPStack Error: {data['error']}")
            return None

        return {
            "country_name": data.get("country_name"),
            "country_code": data.get("country_code"),
            "city": data.get("city"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "isp": data.get("connection", {}).get("isp") or "Unknown",
            "country_flag_emoji": data.get("location", {}).get("country_flag_emoji")
        }
    except Exception as e:
        print(f"Geolocation API Failed: {e}")
        return None
