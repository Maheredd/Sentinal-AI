import time
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock, AsyncMock

from agent.normalizer import normalize
from agent.rules import apply_rules
from agent.risk import calculate_risk, compute_final_risk, get_severity
from agent.memory import failed_logins, user_locations, user_last_location, recent_incidents
from agent.healing import HealingEngine
from main import app, API_KEY

HEADERS = {"X-API-Key": API_KEY}

def test_sqli_in_body():
    """Verify SQL injection is detected when payload is present in the request body."""
    raw_log = {
        "ip": "198.51.100.10",
        "user": "alice",
        "event": "API_REQUEST",
        "timestamp": time.time(),
        "body": "SELECT * FROM users WHERE username = 'admin' OR 1=1 --"
    }
    normalized = normalize(raw_log)
    assert "body" in normalized
    assert "OR 1=1 --" in normalized["body"]
    
    signals = apply_rules(normalized)
    assert "SQL_INJECTION" in signals

def test_brute_force_window():
    """Verify 5 failed logins within 60s trigger BRUTE_FORCE, but not outside window."""
    ip = "198.51.100.20"
    failed_logins.pop(ip, None)
    base_time = time.time()

    # Send 4 failed logins within window
    for i in range(4):
        log = normalize({
            "ip": ip,
            "user": "victim",
            "event": "LOGIN_FAILED",
            "timestamp": base_time + i
        })
        signals = apply_rules(log)
        assert "FAILED_LOGIN" in signals
        assert "BRUTE_FORCE" not in signals

    # 5th failed login within window triggers BRUTE_FORCE
    log5 = normalize({
        "ip": ip,
        "user": "victim",
        "event": "LOGIN_FAILED",
        "timestamp": base_time + 4
    })
    signals5 = apply_rules(log5)
    assert "BRUTE_FORCE" in signals5

    # Test expiry: time advanced beyond 60s window
    log_later = normalize({
        "ip": ip,
        "user": "victim",
        "event": "LOGIN_FAILED",
        "timestamp": base_time + 100
    })
    signals_later = apply_rules(log_later)
    assert "FAILED_LOGIN" in signals_later
    assert "BRUTE_FORCE" not in signals_later

def test_impossible_travel_timing():
    """Verify rapid country change triggers IMPOSSIBLE_TRAVEL, while delayed change triggers NEW_LOCATION."""
    user = "globetrotter_test"
    user_locations.pop(user, None)
    user_last_location.pop(user, None)
    now = time.time()

    # Event 1: Login from US
    log1 = normalize({
        "ip": "1.1.1.1",
        "user": user,
        "event": "LOGIN_SUCCESS",
        "timestamp": now,
        "country": "United States"
    })
    signals1 = apply_rules(log1)
    assert "IMPOSSIBLE_TRAVEL" not in signals1

    # Event 2: Rapid jump (10 seconds later) to Japan -> IMPOSSIBLE_TRAVEL
    log2 = normalize({
        "ip": "2.2.2.2",
        "user": user,
        "event": "LOGIN_SUCCESS",
        "timestamp": now + 10,
        "country": "Japan"
    })
    signals2 = apply_rules(log2)
    assert "IMPOSSIBLE_TRAVEL" in signals2

    # Reset for delayed travel test
    user2 = "delayed_traveler"
    user_locations.pop(user2, None)
    user_last_location.pop(user2, None)

    # Event 1: Login from US
    log_us = normalize({
        "ip": "1.1.1.1",
        "user": user2,
        "event": "LOGIN_SUCCESS",
        "timestamp": now,
        "country": "United States"
    })
    apply_rules(log_us)

    # Event 2: Legitimate flight arrival 24 hours later (86400s)
    log_uk = normalize({
        "ip": "2.2.2.2",
        "user": user2,
        "event": "LOGIN_SUCCESS",
        "timestamp": now + 86400,
        "country": "United Kingdom"
    })
    signals_uk = apply_rules(log_uk)
    # Impossible travel must NOT fire for 24h interval, but NEW_LOCATION should fire
    assert "IMPOSSIBLE_TRAVEL" not in signals_uk
    assert "NEW_LOCATION" in signals_uk

def test_severity_after_ml():
    """Verify severity is recomputed AFTER adding ML score, and clamped to 0-100."""
    # Medium rule score (e.g. 30) + high ML score
    base_score, initial_level = calculate_risk(["API_ABUSE"])
    assert base_score == 30
    assert initial_level == "MEDIUM"

    # ML adds significant score (e.g. 0.9 * 40 = 36 pts -> total 66 pts -> HIGH)
    final_score, final_level = compute_final_risk(base_score, 0.9)
    assert final_score == 66
    assert final_level == "HIGH"

    # Overflow clamp test (score + ML exceeding 100 must clamp to 100)
    overflow_score, overflow_level = compute_final_risk(80, 0.8)
    assert overflow_score == 100
    assert overflow_level == "CRITICAL"

def test_dedup_grouping():
    """Verify repeated events (same ip + signal within 5 minutes) group into one incident."""
    recent_incidents.clear()
    with TestClient(app) as client:
        # First attack
        res1 = client.post("/log", json={
            "ip": "198.51.100.50",
            "user": "attacker",
            "event": "API_REQUEST",
            "timestamp": time.time(),
            "payload": "' or 1=1"
        }, headers=HEADERS)
        assert res1.status_code == 200
        data1 = res1.json()
        assert data1["status"] == "ALERT"

        # Repeated attack immediately after (within 5 min)
        res2 = client.post("/log", json={
            "ip": "198.51.100.50",
            "user": "attacker",
            "event": "API_REQUEST",
            "timestamp": time.time() + 2,
            "payload": "' or 1=1"
        }, headers=HEADERS)
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["status"] == "ALERT_GROUPED"
        assert data2["incident_count"] == 2

def test_healing_enforcement():
    """Verify that blocked IPs and disabled users are rejected with HTTP 403 in /log."""
    with TestClient(app) as client:
        from main import healing_engine
        assert healing_engine is not None

        # Block IP
        healing_engine.blocked_ips.add("203.0.113.99")
        blocked_res = client.post("/log", json={
            "ip": "203.0.113.99",
            "user": "normal_user",
            "event": "LOGIN_SUCCESS",
            "timestamp": time.time()
        }, headers=HEADERS)
        assert blocked_res.status_code == 403
        assert "blocked" in blocked_res.json()["detail"].lower()

        # Disable User
        healing_engine.disabled_users.add("compromised_admin")
        disabled_res = client.post("/log", json={
            "ip": "198.51.100.77",
            "user": "compromised_admin",
            "event": "LOGIN_SUCCESS",
            "timestamp": time.time()
        }, headers=HEADERS)
        assert disabled_res.status_code == 403
        assert "disabled" in disabled_res.json()["detail"].lower()
