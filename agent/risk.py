def get_severity(score: int) -> str:
    """Determine threat level based on clamped risk score (0-100)."""
    if score >= 70:
        return "CRITICAL"
    elif score >= 40:
        return "HIGH"
    elif score >= 20:
        return "MEDIUM"
    return "LOW"

def calculate_risk(signals):
    """
    Calculate base risk score and initial severity from detected security signals.
    """
    score = 0
    weights = {
        "FAILED_LOGIN": 10,
        "BRUTE_FORCE": 40,
        "API_ABUSE": 30,
        "IMPOSSIBLE_TRAVEL": 40,
        "NEW_LOCATION": 15,
        "SQL_INJECTION": 50
    }
    for s in signals:
        score += weights.get(s, 0)

    clamped_score = min(100, max(0, score))
    level = get_severity(clamped_score)
    return clamped_score, level

def compute_final_risk(rule_score: int, ml_score: float):
    """
    Combine rule score and ML score, recomputing severity AFTER adding ML contribution.
    Clamps final score strictly between 0 and 100.
    """
    ml_contrib = int(max(0.0, float(ml_score)) * 40)
    final_score = min(100, max(0, int(rule_score) + ml_contrib))
    final_severity = get_severity(final_score)
    return final_score, final_severity
