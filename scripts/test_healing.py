
import requests
import time

BASE_URL = "http://127.0.0.1:8000"

def test_healing():
    print("1. Checking Status...")
    res = requests.get(f"{BASE_URL}/healing/status")
    print(res.json())

    print("\n2. Enabling Block IP...")
    requests.post(f"{BASE_URL}/healing/toggle", json={"module": "block_ip", "enabled": True})
    requests.post(f"{BASE_URL}/healing/toggle", json={"module": "disable_user", "enabled": True})

    print("\n3. Simulating Attack (SQL Injection -> Block IP)...")
    log = {
        "ip": "1.2.3.4",
        "user": "hacker",
        "event": "API_REQUEST",
        "timestamp": time.time(),
        "payload": "' or 1=1", # Trigger SQL Injection
        "flag": "🏴‍☠️"
    }

    # Send the log to trigger the rule
    print("   Sending log...")
    requests.post(f"{BASE_URL}/log", json=log)
    
    # Wait a bit for async healing to kick in
    time.sleep(2)

    print("\n4. Verifying IP Block Status...")
    res = requests.get(f"{BASE_URL}/healing/status")
    data = res.json()
    
    recent_logs = data.get("recent_logs", [])
    blocked = False
    for entry in recent_logs:
        if entry["action"] == "BLOCK_IP" and entry["target"] == "1.2.3.4":
            blocked = True
            break
            
    if blocked:
        print("✅ TEST PASSED: IP 1.2.3.4 was successfully blocked.")
    else:
        print("❌ TEST FAILED: IP 1.2.3.4 was NOT blocked.")
        print("Recent Healing Logs:", recent_logs)

if __name__ == "__main__":
    test_healing()
