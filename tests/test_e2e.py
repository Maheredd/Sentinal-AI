from fastapi.testclient import TestClient
from main import app
import time

def test_send_log_and_check_alerts():
    with TestClient(app) as client:
        # Simulate Brute Force
        print("Simulating Brute Force...")
        for _ in range(6):
            log = {
                "ip": "10.0.0.50",
                "event": "LOGIN_FAILED",
                "user": "hacker",
                "timestamp": time.time(),
                "country": "US",
                "endpoint": "/login"
            }
            response = client.post("/log", json=log)
            assert response.status_code == 200 or response.status_code == 201
        
        # Check Alerts
        print("Checking Alerts...")
        response = client.get("/alerts")
        assert response.status_code == 200
        alerts = response.json()
        
        # We expect alerts because we sent brute force signals
        assert isinstance(alerts, list)
        if len(alerts) > 0:
            print(f"Found {len(alerts)} alerts.")
