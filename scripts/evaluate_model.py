"""
Model Evaluation Script - Lightweight Version
Calculates: Accuracy, Precision, Recall, F1-Score
"""

import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime, timedelta
import json


def safe_label_transform(le, value):
    """Safely transform categorical value"""
    if value in le.classes_:
        return le.transform([value])[0]
    else:
        return -1


def build_features(log, le_ip, le_user, feature_cols, scaler):
    """Build feature vector for a single log"""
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


def calculate_metrics(y_true, y_pred):
    """Calculate classification metrics manually"""
    
    tp = sum((y_true == 1) & (y_pred == 1))
    fp = sum((y_true == 0) & (y_pred == 1))
    fn = sum((y_true == 1) & (y_pred == 0))
    tn = sum((y_true == 0) & (y_pred == 0))
    
    accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'specificity': specificity,
        'fpr': fpr,
        'fnr': fnr,
        'tp': tp,
        'fp': fp,
        'fn': fn,
        'tn': tn
    }


def generate_test_dataset(le_ip, le_user, n_normal=500, n_anomaly=100):
    """Generate synthetic test dataset with known labels"""
    
    np.random.seed(42)
    normal_logs = []
    anomaly_logs = []
    
    # Known IPs and users from training set
    known_ips = list(le_ip.classes_)[:100]
    known_users = list(le_user.classes_)[:50]
    countries = ['US', 'UK', 'Canada', 'India', 'Germany', 'France', 'Japan', 'Australia']
    
    print(f"\n Dataset Generation:")
    print(f"   Normal Logs: {n_normal}")
    print(f"   Anomaly Logs: {n_anomaly}")
    
    # NORMAL LOGS
    for _ in range(n_normal):
        timestamp = datetime.now() - timedelta(hours=np.random.randint(0, 24*30))
        normal_logs.append({
            'ip': np.random.choice(known_ips),
            'user': np.random.choice(known_users),
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday(),
            'country': np.random.choice(countries[:5]),
            'success': np.random.choice([True, False], p=[0.95, 0.05]),
            'label': 0
        })
    
    # ANOMALY LOGS
    for _ in range(n_anomaly):
        timestamp = datetime.now() - timedelta(hours=np.random.randint(0, 24*30))
        anomaly_type = np.random.choice(['night_access', 'new_ip', 'failed_logins', 'unusual_country'])
        
        if anomaly_type == 'night_access':
            anomaly_logs.append({
                'ip': np.random.choice(known_ips),
                'user': np.random.choice(known_users),
                'hour': np.random.choice([0, 1, 2, 3, 4, 5]),
                'day_of_week': timestamp.weekday(),
                'country': np.random.choice(countries[:5]),
                'success': True,
                'label': 1
            })
        elif anomaly_type == 'new_ip':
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
            anomaly_logs.append({
                'ip': np.random.choice(known_ips),
                'user': np.random.choice(known_users),
                'hour': timestamp.hour,
                'day_of_week': timestamp.weekday(),
                'country': np.random.choice(countries[:5]),
                'success': False,
                'label': 1
            })
        else:
            anomaly_logs.append({
                'ip': np.random.choice(known_ips),
                'user': np.random.choice(known_users),
                'hour': timestamp.hour,
                'day_of_week': timestamp.weekday(),
                'country': np.random.choice(countries[-3:]),
                'success': True,
                'label': 1
            })
    
    test_data = pd.DataFrame(normal_logs + anomaly_logs)
    return test_data


def main():
    print("\n" + "="*70)
    print("MODEL EVALUATION: ISOLATION FOREST ANOMALY DETECTION")
    print("="*70)
    
    # Load models
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ml_dir = os.path.join(base_dir, "ml")
    
    print("\nLoading models...")
    iso_model = joblib.load(os.path.join(ml_dir, "iso_model.joblib"))
    scaler = joblib.load(os.path.join(ml_dir, "scaler.joblib"))
    le_ip = joblib.load(os.path.join(ml_dir, "le_ip.joblib"))
    le_user = joblib.load(os.path.join(ml_dir, "le_user.joblib"))
    feature_cols = joblib.load(os.path.join(ml_dir, "feature_columns.joblib"))
    print("[OK] Models loaded successfully")
    
    # Generate test data
    test_data = generate_test_dataset(le_ip, le_user, n_normal=500, n_anomaly=100)
    y_true = test_data['label'].values
    
    # Get predictions
    print("\nGenerating predictions...")
    predictions = []
    scores = []
    
    for idx, row in test_data.iterrows():
        try:
            X = build_features(row, le_ip, le_user, feature_cols, scaler)
            pred_raw = iso_model.predict(X)[0]
            score = iso_model.decision_function(X)[0]
            pred_binary = 1 if pred_raw == -1 else 0
            
            predictions.append(pred_binary)
            scores.append(-score)
            
            if (idx + 1) % 100 == 0:
                print(f"   Processed {idx + 1} samples...")
        except Exception as e:
            print(f"Error at row {idx}: {e}")
            predictions.append(0)
            scores.append(0)
    
    y_pred = np.array(predictions)
    y_scores = np.array(scores)
    
    print(f"[OK] Predictions complete")
    
    # Calculate metrics
    print("\n" + "="*70)
    print("CLASSIFICATION METRICS")
    print("="*70)
    
    metrics = calculate_metrics(y_true, y_pred)
    
    print(f"\nAccuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
    print(f"Precision: {metrics['precision']:.4f} ({metrics['precision']*100:.2f}%)")
    print(f"Recall:    {metrics['recall']:.4f} ({metrics['recall']*100:.2f}%)")
    print(f"F1-Score:  {metrics['f1_score']:.4f}")
    
    # Confusion Matrix
    print("\n" + "="*70)
    print("CONFUSION MATRIX")
    print("="*70)
    
    tp, fp, fn, tn = metrics['tp'], metrics['fp'], metrics['fn'], metrics['tn']
    
    print(f"""
        ┌──────────────────────────────────────┐
        │           PREDICTED                  │
        │       Normal    │    Anomaly         │
        ├─────────────────┼────────────────────┤
        │ Normal │  {tn:5d}    │    {fp:5d}      │
        │ Actual ├─────────────┼────────────────┤
        │ Anomaly│  {fn:5d}    │    {tp:5d}      │
        └─────────────────┴────────────────────┘
        
        TN (True Negative):  {tn} - Correctly identified normal logs
        FP (False Positive): {fp} - Normal logs flagged as anomalies
        FN (False Negative): {fn} - Anomalies missed (CRITICAL)
        TP (True Positive):  {tp} - Correctly identified anomalies
    """)
    
    # Additional Metrics
    print("\n" + "="*70)
    print("ADDITIONAL METRICS")
    print("="*70)
    
    print(f"\nSpecificity (TNR):   {metrics['specificity']:.4f} ({metrics['specificity']*100:.2f}%)")
    print(f"  -> Ability to correctly identify normal logs")
    
    print(f"\nSensitivity (TPR):   {metrics['recall']:.4f} ({metrics['recall']*100:.2f}%)")
    print(f"  -> Ability to correctly identify anomalies")
    
    print(f"\nFalse Positive Rate: {metrics['fpr']:.4f} ({metrics['fpr']*100:.2f}%)")
    print(f"  -> Alert Fatigue Risk (Lower is Better)")
    
    print(f"\nFalse Negative Rate: {metrics['fnr']:.4f} ({metrics['fnr']*100:.2f}%)")
    print(f"  -> Missed Threats Risk (Lower is Better)")
    
    # Classification Report
    print("\n" + "="*70)
    print("DETAILED CLASSIFICATION REPORT")
    print("="*70 + "\n")
    
    print(f"{'Class':<12} {'Precision':<12} {'Recall':<12} {'F1-Score':<12} {'Support':<10}")
    print("-" * 60)
    
    # Normal class metrics
    precision_normal = tn / (tn + fn) if (tn + fn) > 0 else 0
    recall_normal = tn / (tn + fp) if (tn + fp) > 0 else 0
    f1_normal = 2 * (precision_normal * recall_normal) / (precision_normal + recall_normal) if (precision_normal + recall_normal) > 0 else 0
    support_normal = tn + fp
    
    print(f"{'Normal':<12} {precision_normal:<12.4f} {recall_normal:<12.4f} {f1_normal:<12.4f} {support_normal:<10}")
    
    # Anomaly class metrics
    precision_anomaly = metrics['precision']
    recall_anomaly = metrics['recall']
    f1_anomaly = metrics['f1_score']
    support_anomaly = tp + fn
    
    print(f"{'Anomaly':<12} {precision_anomaly:<12.4f} {recall_anomaly:<12.4f} {f1_anomaly:<12.4f} {support_anomaly:<10}")
    
    print("-" * 60)
    
    # Weighted averages
    total = len(y_true)
    weighted_precision = (precision_normal * support_normal + precision_anomaly * support_anomaly) / total
    weighted_recall = (recall_normal * support_normal + recall_anomaly * support_anomaly) / total
    weighted_f1 = (f1_normal * support_normal + f1_anomaly * support_anomaly) / total
    
    print(f"{'Weighted Avg':<12} {weighted_precision:<12.4f} {weighted_recall:<12.4f} {weighted_f1:<12.4f} {total:<10}\n")
    
    # Assessment
    print("\n" + "="*70)
    print("PERFORMANCE ASSESSMENT")
    print("="*70)
    
    print(f"\n  ACCURACY")
    if metrics['accuracy'] >= 0.95:
        print("     [EXCELLENT] Strong overall correctness")
    elif metrics['accuracy'] >= 0.85:
        print("     [GOOD] Room for improvement")
    else:
        print("     [POOR] Needs model tuning")
    
    print(f"\n  PRECISION (False Alarm Rate)")
    if metrics['precision'] >= 0.90:
        print("     [EXCELLENT] Low false alarms")
    elif metrics['precision'] >= 0.75:
        print("     [GOOD] Moderate false alarms acceptable")
    else:
        print("     [POOR] Too many false positives")
    
    print(f"\n  RECALL (Detection Rate)")
    if metrics['recall'] >= 0.90:
        print("     [EXCELLENT] Catches most threats")
    elif metrics['recall'] >= 0.75:
        print("     [GOOD] May miss some threats")
    else:
        print("     [POOR] Misses many threats (CRITICAL)")
    
    print(f"\n  F1-SCORE (Balance)")
    if metrics['f1_score'] >= 0.90:
        print("     [EXCELLENT] Good precision-recall balance")
    elif metrics['f1_score'] >= 0.75:
        print("     [GOOD] Acceptable balance")
    else:
        print("     [POOR] Imbalanced model")
    
    print(f"\n  FALSE NEGATIVE RATE (Missed Threats)")
    if metrics['fnr'] <= 0.10:
        print("     [EXCELLENT] Catches >90% of threats")
    elif metrics['fnr'] <= 0.25:
        print("     [GOOD] Catches 75%+ of threats")
    else:
        print("     [CRITICAL] Missing too many threats")
    
    # Score analysis
    print("\n" + "="*70)
    print("SCORE ANALYSIS")
    print("="*70)
    
    print(f"""
Anomaly Score Statistics:
  • Mean Anomaly Score:  {y_scores.mean():.4f}
  • Min Anomaly Score:   {y_scores.min():.4f}
  • Max Anomaly Score:   {y_scores.max():.4f}
  • Std Dev:             {y_scores.std():.4f}

Predictions Distribution:
  • Normal Logs:    {(y_pred == 0).sum()} ({(y_pred == 0).sum()/len(y_pred)*100:.1f}%)
  • Anomalies:      {(y_pred == 1).sum()} ({(y_pred == 1).sum()/len(y_pred)*100:.1f}%)
    """)
    
    # Save metrics to JSON
    output_metrics = {
        'accuracy': float(metrics['accuracy']),
        'precision': float(metrics['precision']),
        'recall': float(metrics['recall']),
        'f1_score': float(metrics['f1_score']),
        'specificity': float(metrics['specificity']),
        'sensitivity': float(metrics['recall']),
        'fpr': float(metrics['fpr']),
        'fnr': float(metrics['fnr']),
        'confusion_matrix': {
            'TP': int(tp),
            'FP': int(fp),
            'FN': int(fn),
            'TN': int(tn)
        },
        'test_samples': len(test_data),
        'score_stats': {
            'mean': float(y_scores.mean()),
            'min': float(y_scores.min()),
            'max': float(y_scores.max()),
            'std': float(y_scores.std())
        },
        'timestamp': datetime.now().isoformat()
    }
    
    output_path = os.path.join(base_dir, "model_evaluation_metrics.json")
    with open(output_path, 'w') as f:
        json.dump(output_metrics, f, indent=2)
    print(f"\n[OK] Metrics saved to: {output_path}")
    
    print("\n" + "="*70)
    print("EVALUATION COMPLETE")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
