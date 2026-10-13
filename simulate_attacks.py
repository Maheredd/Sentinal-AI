import os
import requests
import time
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("API_URL", "http://127.0.0.1:8000/log")
API_KEY = os.getenv("API_KEY", "sentinel-dev-secret-api-key")
HEADERS = {"X-API-Key": API_KEY}

def send_log(log):
    try:
        res = requests.post(BASE_URL, json=log, headers=HEADERS, timeout=5)
        if res.status_code == 200 or res.status_code == 201:
            data = res.json()
            status_val = data.get("status")
            print(f"Sent: {log['event']} from {log['ip']} -> Status: {status_val}")
        elif res.status_code == 403:
            print(f"ENFORCED: {log['event']} from {log['ip']} was BLOCKED by healing engine (HTTP 403)")
        else:
            print(f"HTTP {res.status_code}: {res.text}")
    except Exception as e:
        print(f"Failed: {e}")

def simulate_sqli():
    print("\n--- Simulating SQL Injection ---")
    payloads = ["' OR 1=1 --", "UNION SELECT * FROM users", "admin' --"]
    for p in payloads:
        log = {
            "ip": "203.0.113.5",
            "user": "unknown",
            "event": "API_REQUEST",
            "timestamp": time.time(),
            "endpoint": "/search",
            "country": "RU",
            "payload": p
        }
        send_log(log)
        time.sleep(0.1)

def simulate_brute_force():
    print("\n--- Simulating Brute Force ---")
    target_ip = "192.168.1.100"
    for _ in range(6):
        log = {
            "ip": target_ip,
            "user": "admin",
            "event": "LOGIN_FAILED",
            "timestamp": time.time(),
            "endpoint": "/login",
            "country": "CN"
        }
        send_log(log)
        time.sleep(0.1)

def simulate_api_abuse():
    print("\n--- Simulating API Abuse ---")
    target_ip = "10.0.0.200"
    for _ in range(25):
        log = {
            "ip": target_ip,
            "user": "scraper_bot",
            "event": "API_REQUEST",
            "timestamp": time.time(),
            "endpoint": "/v1/data",
            "country": "US"
        }
        send_log(log)
        time.sleep(0.05)

def simulate_suspicious_ip():
    print("\n--- Simulating Suspicious IP / Impossible Travel ---")
    user = "traveling_user"
    # Step 1: Login from Home
    send_log({
        "ip": "1.1.1.1", "user": user, "event": "LOGIN_SUCCESS", "timestamp": time.time(), "country": "US", "endpoint": "/home"
    })
    time.sleep(0.2)
    # Step 2: Login from Far Away (detect impossible travel within 1 second)
    send_log({
        "ip": "2.2.2.2", "user": user, "event": "LOGIN_SUCCESS", "timestamp": time.time(), "country": "JP", "endpoint": "/home"
    })

if __name__ == "__main__":
    simulate_sqli()
    simulate_brute_force()
    simulate_api_abuse()
    simulate_suspicious_ip()
    print("\nSimulation Complete. Check Dashboard.")
