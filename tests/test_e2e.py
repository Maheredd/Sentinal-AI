from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock, AsyncMock
from main import app, create_access_token, API_KEY
import time

class AsyncIterator:
    def __init__(self, seq):
        self.iter = iter(seq)
    def __aiter__(self):
        return self
    async def __anext__(self):
        try:
            return next(self.iter)
        except StopIteration:
            raise StopAsyncIteration

@patch("main.AsyncIOMotorClient")
def test_send_log_and_check_alerts(mock_mongo):
    mock_client = MagicMock()
    mock_mongo.return_value = mock_client
    
    mock_db = MagicMock()
    mock_client.cloud_security = mock_db
    
    mock_alerts = MagicMock()
    mock_logs = MagicMock()
    mock_healing = MagicMock()
    mock_db.alerts = mock_alerts
    mock_db.logs = mock_logs
    mock_db.healing_logs = mock_healing
    
    mock_alerts.insert_one = AsyncMock()
    mock_alerts.create_index = AsyncMock()
    mock_logs.insert_one = AsyncMock()
    mock_logs.create_index = AsyncMock()
    
    mock_cursor = MagicMock()
    mock_cursor.__aiter__ = lambda self: AsyncIterator([
        {"_id": "mocked", "severity": "CRITICAL", "signals": ["BRUTE_FORCE"], "ip": "10.0.0.50"}
    ])
    mock_alerts.find.return_value.sort.return_value.limit.return_value = mock_cursor

    token = create_access_token({"sub": "admin", "role": "admin"})
    auth_headers = {"Authorization": f"Bearer {token}"}
    api_headers = {"X-API-Key": API_KEY}

    with TestClient(app) as client:
        # Simulate Brute Force
        for _ in range(6):
            log = {
                "ip": "10.0.0.50",
                "event": "LOGIN_FAILED",
                "user": "hacker",
                "timestamp": time.time(),
                "country": "US",
                "endpoint": "/login"
            }
            response = client.post("/log", json=log, headers=api_headers)
            assert response.status_code in [200, 201]
        
        # Check Alerts with JWT auth
        response = client.get("/alerts", headers=auth_headers)
        assert response.status_code == 200
        alerts = response.json()
        assert isinstance(alerts, list)
        assert len(alerts) > 0
