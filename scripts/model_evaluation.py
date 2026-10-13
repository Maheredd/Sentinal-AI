"""
Comprehensive Model Evaluation Script
Calculates: Accuracy, Precision, Recall, F1-Score, Confusion Matrix, ROC-AUC
"""

import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, roc_curve, auc,
    classification_report, precision_recall_curve
)
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import IsolationForest
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime, timedelta
import json


class ModelEvaluator:
    """Comprehensive ML Model Evaluator"""
    
    def __init__(self):
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.ml_dir = os.path.join(self.BASE_DIR, "ml")
        self.load_models()
        
    def load_models(self):
        """Load pre-trained models"""
        try:
            self.iso_model = joblib.load(os.path.join(self.ml_dir, "iso_model.joblib"))
            self.scaler = joblib.load(os.path.join(self.ml_dir, "scaler.joblib"))
            self.le_ip = joblib.load(os.path.join(self.ml_dir, "le_ip.joblib"))
            self.le_user = joblib.load(os.path.join(self.ml_dir, "le_user.joblib"))
            self.feature_cols = joblib.load(os.path.join(self.ml_dir, "feature_columns.joblib"))
            print("✅ All models loaded successfully")
        except Exception as e:
            print(f"❌ Error loading models: {e}")
            raise

    def generate_test_dataset(self, n_normal=500, n_anomaly=100):
        """
        Generate synthetic test dataset with known labels:
        - Normal: Regular business hours, known users/IPs, successful logins
        - Anomaly: Unusual patterns (night access, new IPs, failed logins, impossible travel)
        """
        
        np.random.seed(42)
        normal_logs = []
        anomaly_logs = []
        
        # Known IPs and users from training set
        known_ips = list(self.le_ip.classes_)[:100]
        known_users = list(self.le_user.classes_)[:50]
        countries = ['US', 'UK', 'Canada', 'India', 'Germany', 'France', 'Japan', 'Australia']
        
        print(f"\n📊 Generating Test Dataset...")
        print(f"   Normal Logs: {n_normal}")
        print(f"   Anomaly Logs: {n_anomaly}")
        
        # ============ NORMAL LOGS ============
        for _ in range(n_normal):
            timestamp = datetime.now() - timedelta(hours=np.random.randint(0, 24*30))
            normal_logs.append({
                'ip': np.random.choice(known_ips),
                'user': np.random.choice(known_users),
                'hour': timestamp.hour,
                'day_of_week': timestamp.weekday(),
                'country': np.random.choice(countries[:5]),  # Known countries
                'success': np.random.choice([True, False], p=[0.95, 0.05]),  # Mostly successful
                'label': 0  # Normal
            })
        
        # ============ ANOMALY LOGS ============
        for _ in range(n_anomaly):
            timestamp = datetime.now() - timedelta(hours=np.random.randint(0, 24*30))
            anomaly_type = np.random.choice(['night_access', 'new_ip', 'failed_logins', 'unusual_country'])
            
            if anomaly_type == 'night_access':
                # Unusual late-night access
                anomaly_logs.append({
                    'ip': np.random.choice(known_ips),
                    'user': np.random.choice(known_users),
                    'hour': np.random.choice([0, 1, 2, 3, 4, 5]),  # 12 AM - 5 AM
                    'day_of_week': timestamp.weekday(),
                    'country': np.random.choice(countries[:5]),
                    'success': True,
                    'label': 1  # Anomaly
                })
            elif anomaly_type == 'new_ip':
                # Access from unseen IP
                anomaly_logs.append({
                    'ip': f"192.168.{np.random.randint(100, 255)}.{np.random.randint(1, 255)}",
                    'user': np.random.choice(known_users),
                    'hour': timestamp.hour,
                    'day_of_week': timestamp.weekday(),
                    'country': np.random.choice(countries[:5]),
                    'success': True,
                    'label': 1
                })
            elif anomaly_type == 'failed_logins':
                # Multiple failed logins
                anomaly_logs.append({
                    'ip': np.random.choice(known_ips),
                    'user': np.random.choice(known_users),
                    'hour': timestamp.hour,
                    'day_of_week': timestamp.weekday(),
                    'country': np.random.choice(countries[:5]),
                    'success': False,  # Failed
                    'label': 1
                })
            else:  # unusual_country
                # Access from unusual country
                anomaly_logs.append({
                    'ip': np.random.choice(known_ips),
                    'user': np.random.choice(known_users),
                    'hour': timestamp.hour,
                    'day_of_week': timestamp.weekday(),
                    'country': np.random.choice(countries[-3:]),  # Uncommon countries
                    'success': True,
                    'label': 1
                })
        
        test_data = pd.DataFrame(normal_logs + anomaly_logs)
        return test_data

    def safe_label_transform(self, le, value):
        """Safely transform categorical value"""
        if value in le.classes_:
            return le.transform([value])[0]
        else:
            return -1  # unseen category

    def build_features(self, log):
        """Build feature vector for a single log"""
        row = {
            "ip_encoded": self.safe_label_transform(self.le_ip, log.get("ip")),
            "user_encoded": self.safe_label_transform(self.le_user, log.get("user")),
            "hour": log.get("hour", 0),
            "day_of_week": log.get("day_of_week", 0),
            "country": log.get("country", "Unknown"),
            "success": log.get("success", False)
        }
        
        df = pd.DataFrame([row])
        df = pd.get_dummies(df)
        df = df.reindex(columns=self.feature_cols, fill_value=0)
        return self.scaler.transform(df)

    def predict_batch(self, test_data):
        """Generate predictions for entire test dataset"""
        
        predictions = []
        scores = []
        
        for idx, row in test_data.iterrows():
            try:
                X = self.build_features(row)
                
                # Get raw prediction (-1 for anomaly, 1 for normal)
                pred_raw = self.iso_model.predict(X)[0]
                
                # Get anomaly score
                score = self.iso_model.decision_function(X)[0]
                
                # Convert: -1 (anomaly) → 1, 1 (normal) → 0
                pred_binary = 1 if pred_raw == -1 else 0
                
                predictions.append(pred_binary)
                scores.append(-score)  # Negative score = anomaly likelihood
                
            except Exception as e:
                print(f"Error predicting row {idx}: {e}")
                predictions.append(0)
                scores.append(0)
        
        return np.array(predictions), np.array(scores)

    def evaluate(self):
        """Run complete evaluation"""
        
        print("\n" + "="*70)
        print("🔍 MODEL EVALUATION: ISOLATION FOREST ANOMALY DETECTION")
        print("="*70)
        
        # Generate test dataset
        test_data = self.generate_test_dataset(n_normal=500, n_anomaly=100)
        y_true = test_data['label'].values
        
        # Get predictions
        print("\n🎯 Generating predictions...")
        y_pred, y_scores = self.predict_batch(test_data)
        
        # ============ CLASSIFICATION METRICS ============
        print("\n" + "="*70)
        print("📊 CLASSIFICATION METRICS")
        print("="*70)
        
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        
        print(f"\n✓ Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
        print(f"✓ Precision: {precision:.4f} ({precision*100:.2f}%)")
        print(f"✓ Recall:    {recall:.4f} ({recall*100:.2f}%)")
        print(f"✓ F1-Score:  {f1:.4f}")
        
        # ============ CONFUSION MATRIX ============
        print("\n" + "="*70)
        print("📋 CONFUSION MATRIX")
        print("="*70)
        
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        
        print(f"""
        ┌─────────────────────────────────────────┐
        │           PREDICTED                     │
        │       Normal    │    Anomaly           │
        ├─────────────────┼──────────────────────┤
        │ Normal │  {tn:5d}    │    {fp:5d}       │
        │ Actual ├─────────────┼──────────────────┤
        │ Anomaly│  {fn:5d}    │    {tp:5d}       │
        └─────────────────┴──────────────────────┘
        
        TN (True Negative):  {tn} - Correctly identified normal logs
        FP (False Positive): {fp} - Normal logs flagged as anomalies
        FN (False Negative): {fn} - Anomalies missed (CRITICAL)
        TP (True Positive):  {tp} - Correctly identified anomalies
        """)
        
        # ============ ADDITIONAL METRICS ============
        print("\n" + "="*70)
        print("📈 ADDITIONAL METRICS")
        print("="*70)
        
        # Specificity (True Negative Rate)
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        print(f"\n✓ Specificity (TNR): {specificity:.4f} ({specificity*100:.2f}%)")
        print(f"  → Ability to correctly identify normal logs")
        
        # Sensitivity (True Positive Rate) = Recall
        sensitivity = recall
        print(f"\n✓ Sensitivity (TPR): {sensitivity:.4f} ({sensitivity*100:.2f}%)")
        print(f"  → Ability to correctly identify anomalies")
        
        # False Positive Rate
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
        print(f"\n✓ False Positive Rate: {fpr:.4f} ({fpr*100:.2f}%)")
        print(f"  → Alert Fatigue Risk (Lower is Better)")
        
        # False Negative Rate
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
        print(f"\n✓ False Negative Rate: {fnr:.4f} ({fnr*100:.2f}%)")
        print(f"  → Missed Threats Risk (Lower is Better) ⚠️")
        
        # ROC-AUC Score
        try:
            roc_auc = roc_auc_score(y_true, y_scores)
            print(f"\n✓ ROC-AUC Score: {roc_auc:.4f}")
            print(f"  → Discrimination ability (0.5=Random, 1.0=Perfect)")
        except Exception as e:
            roc_auc = None
            print(f"\n⚠️ ROC-AUC: Could not calculate ({e})")
        
        # ============ CLASSIFICATION REPORT ============
        print("\n" + "="*70)
        print("📑 DETAILED CLASSIFICATION REPORT")
        print("="*70 + "\n")
        
        print(classification_report(
            y_true, y_pred, 
            target_names=['Normal', 'Anomaly'],
            digits=4
        ))
        
        # ============ MODEL INTERPRETATION ============
        print("\n" + "="*70)
        print("🎯 MODEL INTERPRETATION & RECOMMENDATIONS")
        print("="*70)
        
        print(f"""
┌─────────────────────────────────────────────────────────┐
│ THRESHOLD ANALYSIS                                      │
└─────────────────────────────────────────────────────────┘

Current Configuration:
  • Model: Isolation Forest (n_estimators=200)
  • Contamination Rate: 5%
  • Decision Threshold: Default (auto-determined)

Score Statistics:
  • Mean Anomaly Score: {y_scores.mean():.4f}
  • Min Anomaly Score:  {y_scores.min():.4f}
  • Max Anomaly Score:  {y_scores.max():.4f}
  • Std Dev:            {y_scores.std():.4f}

Predictions Distribution:
  • Normal Logs:    {(y_pred == 0).sum()} ({(y_pred == 0).sum()/len(y_pred)*100:.1f}%)
  • Anomalies:      {(y_pred == 1).sum()} ({(y_pred == 1).sum()/len(y_pred)*100:.1f}%)
        """)
        
        # ============ PERFORMANCE ASSESSMENT ============
        print("\n" + "="*70)
        print("⚡ PERFORMANCE ASSESSMENT")
        print("="*70)
        
        assessment = self._get_assessment(accuracy, precision, recall, f1, fnr)
        print(assessment)
        
        # Save metrics to JSON
        self._save_metrics({
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'specificity': float(specificity),
            'sensitivity': float(sensitivity),
            'fpr': float(fpr),
            'fnr': float(fnr),
            'roc_auc': float(roc_auc) if roc_auc else None,
            'confusion_matrix': {
                'TP': int(tp), 'FP': int(fp),
                'FN': int(fn), 'TN': int(tn)
            },
            'test_samples': len(test_data),
            'timestamp': datetime.now().isoformat()
        })
        
        # Create visualizations
        self._create_visualizations(y_true, y_pred, y_scores)
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'specificity': specificity,
            'sensitivity': sensitivity,
            'fpr': fpr,
            'fnr': fnr,
            'roc_auc': roc_auc,
            'confusion_matrix': (tn, fp, fn, tp)
        }

    def _get_assessment(self, accuracy, precision, recall, f1, fnr):
        """Generate assessment based on metrics"""
        
        assessment = "\n"
        
        # Accuracy Assessment
        assessment += "  📊 ACCURACY\n"
        if accuracy >= 0.95:
            assessment += "     ✅ Excellent - Strong overall correctness\n"
        elif accuracy >= 0.85:
            assessment += "     ⚠️ Good - Room for improvement\n"
        else:
            assessment += "     ❌ Poor - Needs model tuning\n"
        
        # Precision Assessment
        assessment += "\n  🎯 PRECISION (False Alarm Rate)\n"
        if precision >= 0.90:
            assessment += "     ✅ Excellent - Low false alarms\n"
        elif precision >= 0.75:
            assessment += "     ⚠️ Good - Moderate false alarms acceptable\n"
        else:
            assessment += "     ❌ Poor - Too many false positives\n"
        
        # Recall Assessment (CRITICAL)
        assessment += "\n  🚨 RECALL (Detection Rate)\n"
        if recall >= 0.90:
            assessment += "     ✅ Excellent - Catches most threats\n"
        elif recall >= 0.75:
            assessment += "     ⚠️ Good - May miss some threats\n"
        else:
            assessment += "     ❌ Poor - Misses many threats (CRITICAL)\n"
        
        # F1-Score Assessment
        assessment += "\n  ⚖️ F1-SCORE (Balance)\n"
        if f1 >= 0.90:
            assessment += "     ✅ Excellent - Good precision-recall balance\n"
        elif f1 >= 0.75:
            assessment += "     ⚠️ Good - Acceptable balance\n"
        else:
            assessment += "     ❌ Poor - Imbalanced model\n"
        
        # False Negative Rate (CRITICAL)
        assessment += "\n  ⚠️ FALSE NEGATIVE RATE (Missed Threats)\n"
        if fnr <= 0.10:
            assessment += "     ✅ Excellent - Catches >90% of threats\n"
        elif fnr <= 0.25:
            assessment += "     ⚠️ Good - Catches 75%+ of threats\n"
        else:
            assessment += "     ❌ Critical - Missing too many threats\n"
        
        return assessment

    def _save_metrics(self, metrics):
        """Save evaluation metrics to JSON"""
        output_path = os.path.join(self.BASE_DIR, "model_evaluation_metrics.json")
        with open(output_path, 'w') as f:
            json.dump(metrics, f, indent=2)
        print(f"\n✅ Metrics saved to: {output_path}")

    def _create_visualizations(self, y_true, y_pred, y_scores):
        """Create visualization plots"""
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Model Evaluation Metrics', fontsize=16, fontweight='bold')
        
        # 1. Confusion Matrix Heatmap
        cm = confusion_matrix(y_true, y_pred)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0, 0],
                   xticklabels=['Normal', 'Anomaly'],
                   yticklabels=['Normal', 'Anomaly'])
        axes[0, 0].set_title('Confusion Matrix')
        axes[0, 0].set_ylabel('True Label')
        axes[0, 0].set_xlabel('Predicted Label')
        
        # 2. Metrics Bar Chart
        metrics_dict = {
            'Accuracy': accuracy_score(y_true, y_pred),
            'Precision': precision_score(y_true, y_pred, zero_division=0),
            'Recall': recall_score(y_true, y_pred, zero_division=0),
            'F1-Score': f1_score(y_true, y_pred, zero_division=0)
        }
        axes[0, 1].bar(metrics_dict.keys(), metrics_dict.values(), color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
        axes[0, 1].set_title('Key Metrics')
        axes[0, 1].set_ylim([0, 1])
        axes[0, 1].axhline(y=0.8, color='r', linestyle='--', alpha=0.5, label='Target: 80%')
        axes[0, 1].legend()
        axes[0, 1].grid(axis='y', alpha=0.3)
        
        # 3. Score Distribution
        axes[1, 0].hist(y_scores[y_true == 0], bins=30, alpha=0.7, label='Normal', color='blue')
        axes[1, 0].hist(y_scores[y_true == 1], bins=30, alpha=0.7, label='Anomaly', color='red')
        axes[1, 0].set_title('Anomaly Score Distribution')
        axes[1, 0].set_xlabel('Anomaly Score')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].legend()
        axes[1, 0].grid(alpha=0.3)
        
        # 4. Classification Report
        axes[1, 1].axis('off')
        report_text = f"""
CLASSIFICATION REPORT

Accuracy:  {accuracy_score(y_true, y_pred):.4f}
Precision: {precision_score(y_true, y_pred, zero_division=0):.4f}
Recall:    {recall_score(y_true, y_pred, zero_division=0):.4f}
F1-Score:  {f1_score(y_true, y_pred, zero_division=0):.4f}

True Positives:  {confusion_matrix(y_true, y_pred)[1, 1]}
False Positives: {confusion_matrix(y_true, y_pred)[0, 1]}
False Negatives: {confusion_matrix(y_true, y_pred)[1, 0]}
True Negatives:  {confusion_matrix(y_true, y_pred)[0, 0]}
        """
        axes[1, 1].text(0.1, 0.5, report_text, fontsize=11, family='monospace',
                       verticalalignment='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        output_path = os.path.join(self.BASE_DIR, "model_evaluation.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✅ Visualization saved to: {output_path}")
        plt.close()


if __name__ == "__main__":
    evaluator = ModelEvaluator()
    results = evaluator.evaluate()
