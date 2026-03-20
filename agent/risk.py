def calculate_risk(signals):
    score = 0
    for s in signals:
        score += {
            "FAILED_LOGIN": 10,
            "BRUTE_FORCE": 40,
            "API_ABUSE": 30,
            "IMPOSSIBLE_TRAVEL": 25,
            "NEW_LOCATION": 15,  # Moderate risk for new location
            "SQL_INJECTION": 50
        }.get(s, 0)

    level = "LOW"
    if score >= 70: level = "CRITICAL"
    elif score >= 40: level = "HIGH"
    elif score >= 20: level = "MEDIUM"

    return score, level
