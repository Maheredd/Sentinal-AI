import requests
import time
import random

BASE_URL = "http://127.0.0.1:8000/log"

def send_log(log):
    try:
        requests.post(BASE_URL, json=log)
        print(f"Sent: {log['event']} from {log['ip']}")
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
        # Fast requests
        
def simulate_suspicious_ip():
    print("\n--- Simulating Suspicious IP / Impossible Travel ---")
    user = "traveling_user"
    # Step 1: Login from Home
    send_log({
        "ip": "1.1.1.1", "user": user, "event": "LOGIN_SUCCESS", "timestamp": time.time(), "country": "US", "endpoint": "/home"
    })
    time.sleep(1)
    # Step 2: Login from Far Away (detect impossible travel)
    send_log({
        "ip": "2.2.2.2", "user": user, "event": "LOGIN_SUCCESS", "timestamp": time.time(), "country": "JP", "endpoint": "/home"
    })

if __name__ == "__main__":
    simulate_sqli()
    simulate_brute_force()
    simulate_api_abuse()
    simulate_suspicious_ip()
    print("\nSimulation Complete. Check Dashboard.")
