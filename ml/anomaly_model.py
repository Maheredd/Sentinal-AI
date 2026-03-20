import joblib
import os
import pandas as pd

BASE_DIR = os.path.dirname(__file__)

iso_model = joblib.load(os.path.join(BASE_DIR, "iso_model.joblib"))
scaler = joblib.load(os.path.join(BASE_DIR, "scaler.joblib"))
le_ip = joblib.load(os.path.join(BASE_DIR, "le_ip.joblib"))
le_user = joblib.load(os.path.join(BASE_DIR, "le_user.joblib"))
feature_cols = joblib.load(os.path.join(BASE_DIR, "feature_columns.joblib"))

def safe_label_transform(le, value):
    """
    Safely transform categorical value.
    Unseen labels are mapped to -1.
    """
    if value in le.classes_:
        return le.transform([value])[0]
    else:
        return -1  # unseen category


def build_features(log):
    row = {
        "ip_encoded": safe_label_transform(le_ip, log.get("ip")),
        "user_encoded": safe_label_transform(le_user, log.get("user")),
        "hour": log.get("hour", 0),
        "day_of_week": log.get("day_of_week", 0),
        "country": log.get("country", "Unknown"),
        "success": log.get("success", False)
    }

    df = pd.DataFrame([row])
    df = pd.get_dummies(df)
    df = df.reindex(columns=feature_cols, fill_value=0)

    return scaler.transform(df)


def get_ml_anomaly_score(log):
    """
    Returns anomaly score from Isolation Forest
    """
    if not isinstance(log, dict):
        raise ValueError("Expected log as dict")
    X = build_features(log)
    score = iso_model.decision_function(X)[0]
    return -score
