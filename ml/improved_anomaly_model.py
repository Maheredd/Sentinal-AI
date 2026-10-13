"""
IMPROVED ANOMALY MODEL
- Supports new feature set
- Safe handling of unseen values
- Better prediction confidence
"""

import joblib
import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder


class ImprovedAnomalyDetector:
    """Enhanced anomaly detection with advanced features"""
    
    def __init__(self):
        self.BASE_DIR = os.path.dirname(__file__)
        self.ml_dir = os.path.join(self.BASE_DIR, "ml")
        self.load_models()
        
    def load_models(self):
        """Load pre-trained models and encoders"""
        try:
            self.iso_model = joblib.load(os.path.join(self.ml_dir, "iso_model.joblib"))
            self.scaler = joblib.load(os.path.join(self.ml_dir, "scaler.joblib"))
            self.le_ip = joblib.load(os.path.join(self.ml_dir, "le_ip.joblib"))
            self.le_user = joblib.load(os.path.join(self.ml_dir, "le_user.joblib"))
            
            # Try to load new encoders
            if os.path.exists(os.path.join(self.ml_dir, "le_country.joblib")):
                self.le_country = joblib.load(os.path.join(self.ml_dir, "le_country.joblib"))
            else:
                self.le_country = None
                
            self.feature_cols = joblib.load(os.path.join(self.ml_dir, "feature_columns.joblib"))
            print("[OK] Models loaded successfully")
        except Exception as e:
            print(f"[ERROR] Error loading models: {e}")
            raise

    def safe_label_transform(self, le, value):
        """Safely transform categorical value, returns -1 for unseen values"""
        try:
            if value in le.classes_:
                return le.transform([str(value)])[0]
            else:
                return -1
        except:
            return -1

    def build_features(self, log, user_stats=None, ip_stats=None, country_stats=None):
        """
        Build feature vector from log and optional statistics
        
        Args:
            log: Dictionary with log data
            user_stats: User statistics dictionary
            ip_stats: IP statistics dictionary  
            country_stats: Country statistics dictionary
        """
        
        # Basic fields with defaults
        ip_encoded = self.safe_label_transform(self.le_ip, log.get("ip", ""))
        user_encoded = self.safe_label_transform(self.le_user, log.get("user", ""))
        country = log.get("country", "Unknown")
        country_encoded = self.safe_label_transform(self.le_country, country) if self.le_country else 0
        
        hour = log.get("hour", 12)
        day_of_week = log.get("day_of_week", 0)
        month = log.get("month", 1)
        dayofyear = log.get("dayofyear", 1)
        
        # Derived features
        is_business_hours = 1 if (9 <= hour <= 18 and day_of_week < 5) else 0
        is_off_hours = 1 if (hour < 6 or hour > 22) else 0
        failed_login = 1 if log.get("success", True) == False else 0
        is_rare_country = log.get("is_rare_country", 0)
        
        # Statistics (with defaults if not provided)
        user_unique_ips = log.get("user_unique_ips", 1)
        user_failed_logins = log.get("user_failed_logins", 0)
        user_total_logins = log.get("user_total_logins", 1)
        user_success_rate = log.get("user_success_rate", 0.95)
        
        ip_unique_users = log.get("ip_unique_users", 1)
        ip_failed_logins = log.get("ip_failed_logins", 0)
        ip_total_logins = log.get("ip_total_logins", 1)
        ip_success_rate = log.get("ip_success_rate", 0.95)
        
        country_fail_rate = log.get("country_fail_rate", 0)
        country_login_count = log.get("country_login_count", 100)
        
        # Build feature row
        row = {
            'ip_encoded': ip_encoded,
            'user_encoded': user_encoded,
            'country_encoded': country_encoded,
            'hour': hour,
            'day_of_week': day_of_week,
            'month': month,
            'dayofyear': dayofyear,
            'is_business_hours': is_business_hours,
            'is_off_hours': is_off_hours,
            'user_unique_ips': user_unique_ips,
            'user_failed_logins': user_failed_logins,
            'user_total_logins': user_total_logins,
            'user_success_rate': user_success_rate,
            'ip_unique_users': ip_unique_users,
            'ip_failed_logins': ip_failed_logins,
            'ip_total_logins': ip_total_logins,
            'ip_success_rate': ip_success_rate,
            'country_fail_rate': country_fail_rate,
            'country_login_count': country_login_count,
            'is_rare_country': is_rare_country,
            'failed_login': failed_login
        }
        
        df = pd.DataFrame([row])
        
        # Reindex to match training features
        df = df.reindex(columns=self.feature_cols, fill_value=0)
        
        # Scale
        X_scaled = self.scaler.transform(df)
        
        return X_scaled

    def get_anomaly_score(self, log):
        """
        Get anomaly score with confidence level
        
        Returns:
            {
                'score': float (0-1, higher = more anomalous),
                'prediction': int (0=normal, 1=anomaly),
                'confidence': float (0-1),
                'severity': str (LOW, MEDIUM, HIGH, CRITICAL)
            }
        """
        try:
            X = self.build_features(log)
            
            # Get raw predictions
            pred_raw = self.iso_model.predict(X)[0]  # -1 for anomaly, 1 for normal
            decision_score = self.iso_model.decision_function(X)[0]  # Raw decision score
            
            # Normalize score to 0-1 range
            # Scores closer to 0 are normal, more negative are anomalous
            score = -decision_score  # Negate so higher = more anomalous
            
            # Normalize to roughly 0-1 range for interpretability
            normalized_score = max(0, min(1, (score + 0.1) / 0.2))
            
            # Binary prediction
            prediction = 1 if pred_raw == -1 else 0
            
            # Confidence based on distance from decision boundary
            confidence = min(1.0, abs(decision_score) * 5)  # Scale confidence
            
            # Severity levels based on score
            if normalized_score < 0.3:
                severity = "LOW"
            elif normalized_score < 0.6:
                severity = "MEDIUM"
            elif normalized_score < 0.8:
                severity = "HIGH"
            else:
                severity = "CRITICAL"
            
            return {
                'score': float(normalized_score),
                'prediction': int(prediction),
                'confidence': float(confidence),
                'severity': severity,
                'raw_decision': float(decision_score)
            }
        
        except Exception as e:
            print(f"[ERROR] Error scoring log: {e}")
            # Return neutral score on error
            return {
                'score': 0.5,
                'prediction': 0,
                'confidence': 0.0,
                'severity': "MEDIUM",
                'raw_decision': 0.0
            }

    def batch_score(self, logs):
        """Score multiple logs efficiently"""
        results = []
        for log in logs:
            results.append(self.get_anomaly_score(log))
        return results


# Global instance for Flask/FastAPI usage
try:
    detector = ImprovedAnomalyDetector()
except:
    detector = None


def get_anomaly_score(log):
    """Convenience function for backward compatibility"""
    if detector is None:
        raise RuntimeError("Anomaly detector not initialized")
    return detector.get_anomaly_score(log)
