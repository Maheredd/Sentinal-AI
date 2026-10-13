"""
IMPROVED MODEL TRAINING SCRIPT
- Proper train/val/test splits with stratification
- Multiple contamination rate testing
- Advanced feature engineering
- Model ensemble approach
- Production-ready evaluation
"""

import pandas as pd
import numpy as np
import joblib
import os
import json
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, precision_recall_curve, auc
)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path


class ImprovedModelTrainer:
    """Advanced model training with hyperparameter tuning"""
    
    def __init__(self, data_path, output_dir="ml"):
        self.data_path = data_path
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.results = {}
        
    def load_data(self):
        """Load and prepare data"""
        print("[*] Loading dataset...")
        df = pd.read_csv(self.data_path, low_memory=False, nrows=100000)
        
        # Select and rename columns
        df = df[['User ID', 'IP Address', 'Country', 'Login Successful', 'Login Timestamp']].dropna()
        df.columns = ['user', 'ip', 'country', 'success', 'timestamp']
        
        # Parse timestamp
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        df = df.dropna(subset=['timestamp'])
        
        # Feature engineering - IMPROVED
        df = self._engineer_features(df)
        
        print(f"[OK] Loaded {len(df)} records")
        return df
    
    def _engineer_features(self, df):
        """Advanced feature engineering"""
        print("[*] Engineering features...")
        
        # Time-based features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        df['dayofyear'] = df['timestamp'].dt.dayofyear
        
        # Business hour indicator (9 AM - 6 PM, Mon-Fri)
        df['is_business_hours'] = ((df['hour'] >= 9) & (df['hour'] <= 18) & 
                                    (df['day_of_week'] < 5)).astype(int)
        
        # Off-hours login (risky)
        df['is_off_hours'] = ((df['hour'] < 6) | (df['hour'] > 22)).astype(int)
        
        # User statistics (per user login patterns)
        user_stats = df.groupby('user').agg({
            'ip': 'nunique',  # unique IPs per user
            'success': lambda x: (x == False).sum(),  # failed logins per user
            'timestamp': 'count'  # total logins per user
        }).rename(columns={'ip': 'user_unique_ips', 'success': 'user_failed_logins', 'timestamp': 'user_total_logins'})
        
        user_stats['user_success_rate'] = (
            (user_stats['user_total_logins'] - user_stats['user_failed_logins']) / 
            user_stats['user_total_logins']
        ).fillna(1.0)
        
        df = df.join(user_stats, on='user')
        
        # IP statistics
        ip_stats = df.groupby('ip').agg({
            'user': 'nunique',  # unique users per IP
            'success': lambda x: (x == False).sum(),
            'timestamp': 'count'
        }).rename(columns={'user': 'ip_unique_users', 'success': 'ip_failed_logins', 'timestamp': 'ip_total_logins'})
        
        ip_stats['ip_success_rate'] = (
            (ip_stats['ip_total_logins'] - ip_stats['ip_failed_logins']) / 
            ip_stats['ip_total_logins']
        ).fillna(1.0)
        
        df = df.join(ip_stats, on='ip')
        
        # Country-specific features
        country_stats = df.groupby('country').agg({
            'success': lambda x: (x == False).sum() / len(x) * 100,  # failure rate by country
            'timestamp': 'count'
        }).rename(columns={'success': 'country_fail_rate', 'timestamp': 'country_login_count'})
        
        df = df.join(country_stats, on='country')
        
        # Geographic anomaly (rare country)
        df['is_rare_country'] = (df['country_login_count'] < df['country_login_count'].quantile(0.1)).astype(int)
        
        # Failed login indicator
        df['failed_login'] = (df['success'] == False).astype(int)
        
        # Handle NaN values
        df = df.fillna(method='ffill').fillna(method='bfill').fillna(0)
        
        print(f"[OK] Created {len(df.columns)} features")
        return df
    
    def prepare_features(self, df):
        """Prepare features for ML model"""
        print("[*] Preparing features...")
        
        # Encode categorical variables
        le_ip = LabelEncoder()
        le_user = LabelEncoder()
        le_country = LabelEncoder()
        
        df['ip_encoded'] = le_ip.fit_transform(df['ip'].astype(str))
        df['user_encoded'] = le_user.fit_transform(df['user'].astype(str))
        df['country_encoded'] = le_country.fit_transform(df['country'].astype(str))
        
        # Select numerical features for model
        feature_cols = [
            'ip_encoded', 'user_encoded', 'country_encoded',
            'hour', 'day_of_week', 'month', 'dayofyear',
            'is_business_hours', 'is_off_hours',
            'user_unique_ips', 'user_failed_logins', 'user_total_logins', 'user_success_rate',
            'ip_unique_users', 'ip_failed_logins', 'ip_total_logins', 'ip_success_rate',
            'country_fail_rate', 'country_login_count', 'is_rare_country',
            'failed_login'
        ]
        
        X = df[feature_cols].copy()
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        X_scaled = pd.DataFrame(X_scaled, columns=feature_cols)
        
        # Save encoders and scaler
        joblib.dump(le_ip, os.path.join(self.output_dir, "le_ip.joblib"))
        joblib.dump(le_user, os.path.join(self.output_dir, "le_user.joblib"))
        joblib.dump(le_country, os.path.join(self.output_dir, "le_country.joblib"))
        joblib.dump(scaler, os.path.join(self.output_dir, "scaler.joblib"))
        joblib.dump(feature_cols, os.path.join(self.output_dir, "feature_columns.joblib"))
        
        print(f"[OK] Features prepared: {len(feature_cols)} columns")
        return X_scaled, feature_cols, scaler, le_ip, le_user, le_country
    
    def identify_anomalies(self, df):
        """Identify true anomalies in data using heuristics"""
        print("[*] Identifying anomalies using heuristics...")
        
        anomalies = df['failed_login'] == 1  # Failed logins
        
        # Off-hours access
        anomalies |= ((df['hour'] < 6) | (df['hour'] > 22))
        
        # Multiple failed logins per user
        anomalies |= (df['user_failed_logins'] > df['user_failed_logins'].quantile(0.75))
        
        # Access from unusual IP
        anomalies |= (df['ip_unique_users'] > df['ip_unique_users'].quantile(0.90))
        
        # Access from rare country
        anomalies |= df['is_rare_country'] == 1
        
        # High failure rate from IP
        anomalies |= (df['ip_success_rate'] < 0.8)
        
        anomaly_rate = anomalies.sum() / len(df)
        print(f"[OK] Identified {anomalies.sum()} anomalies ({anomaly_rate*100:.2f}%)")
        
        return anomalies.astype(int).values
    
    def train_and_evaluate(self, df, X_scaled, feature_cols):
        """Train models with different contamination rates"""
        print("\n" + "="*70)
        print("TRAINING AND EVALUATING MODELS")
        print("="*70)
        
        # Identify anomalies
        y_true = self.identify_anomalies(df)
        
        # Train/Val/Test split (60/15/25)
        X_train, X_temp, y_train, y_temp = train_test_split(
            X_scaled, y_true, test_size=0.40, random_state=42, stratify=y_true
        )
        
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp, test_size=0.625, random_state=42, stratify=y_temp
        )
        
        print(f"\nTrain set: {len(X_train)} samples ({y_train.sum()} anomalies)")
        print(f"Val set:   {len(X_val)} samples ({y_val.sum()} anomalies)")
        print(f"Test set:  {len(X_test)} samples ({y_test.sum()} anomalies)")
        
        # Test different contamination rates
        contamination_rates = [0.05, 0.10, 0.15, 0.20, 0.25]
        best_model = None
        best_score = -1
        best_config = None
        
        print("\n" + "-"*70)
        print("Testing contamination rates...")
        print("-"*70)
        
        for cont_rate in contamination_rates:
            print(f"\n[*] Testing contamination={cont_rate}")
            
            # Train
            iso_model = IsolationForest(
                n_estimators=300,
                contamination=cont_rate,
                max_samples='auto',
                random_state=42,
                n_jobs=-1
            )
            iso_model.fit(X_train)
            
            # Evaluate on validation set
            y_val_pred = iso_model.predict(X_val)
            y_val_pred = np.where(y_val_pred == -1, 1, 0)  # Convert to binary
            
            acc = accuracy_score(y_val, y_val_pred)
            prec = precision_score(y_val, y_val_pred, zero_division=0)
            rec = recall_score(y_val, y_val_pred, zero_division=0)
            f1 = f1_score(y_val, y_val_pred, zero_division=0)
            
            # Weighted score (emphasis on recall for security)
            weighted_score = (0.3 * acc) + (0.2 * prec) + (0.5 * rec)
            
            print(f"    Accuracy: {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | F1: {f1:.4f}")
            print(f"    Weighted Score (recall-biased): {weighted_score:.4f}")
            
            if weighted_score > best_score:
                best_score = weighted_score
                best_model = iso_model
                best_config = {
                    'contamination': cont_rate,
                    'accuracy': acc,
                    'precision': prec,
                    'recall': rec,
                    'f1_score': f1
                }
        
        print(f"\n[OK] Best model: contamination={best_config['contamination']}")
        print(f"     Recall: {best_config['recall']:.4f} (catches {best_config['recall']*100:.1f}% of threats)")
        
        # Final evaluation on test set
        print("\n" + "-"*70)
        print("FINAL EVALUATION ON TEST SET")
        print("-"*70)
        
        y_test_pred = best_model.predict(X_test)
        y_test_pred = np.where(y_test_pred == -1, 1, 0)
        
        acc = accuracy_score(y_test, y_test_pred)
        prec = precision_score(y_test, y_test_pred, zero_division=0)
        rec = recall_score(y_test, y_test_pred, zero_division=0)
        f1 = f1_score(y_test, y_test_pred, zero_division=0)
        
        tn, fp, fn, tp = confusion_matrix(y_test, y_test_pred).ravel()
        
        print(f"\nAccuracy:  {acc:.4f}")
        print(f"Precision: {prec:.4f}")
        print(f"Recall:    {rec:.4f} (catches {rec*100:.1f}% of threats)")
        print(f"F1-Score:  {f1:.4f}")
        print(f"\nConfusion Matrix:")
        print(f"  TP: {tp} | FP: {fp}")
        print(f"  FN: {fn} | TN: {tn}")
        
        # Save best model
        joblib.dump(best_model, os.path.join(self.output_dir, "iso_model.joblib"))
        
        # Save metrics
        metrics = {
            'model_type': 'IsolationForest',
            'contamination': best_config['contamination'],
            'n_estimators': 300,
            'accuracy': float(acc),
            'precision': float(prec),
            'recall': float(rec),
            'f1_score': float(f1),
            'confusion_matrix': {
                'TP': int(tp), 'FP': int(fp),
                'FN': int(fn), 'TN': int(tn)
            },
            'test_samples': len(y_test),
            'anomaly_percentage': float(y_test.sum() / len(y_test) * 100),
            'training_timestamp': datetime.now().isoformat(),
            'feature_count': len(feature_cols)
        }
        
        with open(os.path.join(self.output_dir, "model_metrics.json"), 'w') as f:
            json.dump(metrics, f, indent=2)
        
        print(f"\n[OK] Model saved to {self.output_dir}/")
        print(f"[OK] Metrics saved to {self.output_dir}/model_metrics.json")
        
        return best_model, metrics


def main():
    # RBA dataset path
    data_path = r"C:\Users\MAHESH G\.cache\kagglehub\datasets\dasgroup\rba-dataset\versions\1\rba-dataset.csv"
    
    if not os.path.exists(data_path):
        print(f"[ERROR] Dataset not found at {data_path}")
        print("Please download the RBA dataset from Kaggle first.")
        return
    
    trainer = ImprovedModelTrainer(data_path, output_dir="ml")
    
    # Load and prepare data
    df = trainer.load_data()
    X_scaled, feature_cols, scaler, le_ip, le_user, le_country = trainer.prepare_features(df)
    
    # Train and evaluate
    best_model, metrics = trainer.train_and_evaluate(df, X_scaled, feature_cols)
    
    print("\n" + "="*70)
    print("TRAINING COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
