def extract_features(log, signals):
    """
    Convert security context into numeric ML features
    """
    return [
        1 if "FAILED_LOGIN" in signals else 0,
        1 if "BRUTE_FORCE" in signals else 0,
        1 if "API_ABUSE" in signals else 0,
        len(signals),
    ]
