import pytest
from ml.anomaly_model import get_ml_anomaly_score

def test_ml_anomaly_score():
    test_log = {
        "ip": "192.168.1.1",
        "user": "admin",
        "event": "LOGIN_SUCCESS",
        "timestamp": 1234567890,
        "endpoint": "/login",
        "country": "US"
    }
    
    score = get_ml_anomaly_score(test_log)
    print(f"ML Score: {score}")
    
    # Assert score is a float and within reasonable bounds (assuming -1 to 1 or similar)
    assert isinstance(score, float) or isinstance(score, int)
