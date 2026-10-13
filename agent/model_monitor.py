"""
MODEL MONITORING AND PERFORMANCE TRACKING
- Track prediction accuracy
- Monitor for model drift
- Log all decisions for audit
- Generate performance reports
"""

import json
import os
from datetime import datetime, timedelta
from collections import defaultdict


class ModelMonitor:
    """Monitor model performance in production"""
    
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        self.today = datetime.now().date()
        self.predictions_log = os.path.join(log_dir, f"predictions_{self.today}.jsonl")
        self.metrics_file = os.path.join(log_dir, "daily_metrics.json")
        
        self.daily_metrics = self._load_metrics()
    
    def _load_metrics(self):
        """Load existing metrics"""
        if os.path.exists(self.metrics_file):
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def log_prediction(self, log_entry, threat_assessment, actual_label=None):
        """
        Log a prediction for audit trail and performance tracking
        
        Args:
            log_entry: Original log entry
            threat_assessment: Assessment from hybrid detector
            actual_label: True label if available (for retraining)
        """
        
        prediction_record = {
            'timestamp': datetime.utcnow().isoformat(),
            'user': log_entry.get('user'),
            'ip': log_entry.get('ip'),
            'risk_level': threat_assessment['risk_level'],
            'combined_score': threat_assessment['combined_score'],
            'ml_score': threat_assessment['component_scores']['ml_anomaly_score'],
            'rule_score': threat_assessment['component_scores']['rule_based_score'],
            'detected_rules': threat_assessment['detected_rules'],
            'actual_label': actual_label,  # For future model evaluation
            'prediction_id': self._generate_id()
        }
        
        # Append to JSONL file
        with open(self.predictions_log, 'a') as f:
            f.write(json.dumps(prediction_record) + '\n')
        
        # Update daily metrics
        self._update_daily_metrics(threat_assessment, actual_label)
    
    def _generate_id(self):
        """Generate unique prediction ID"""
        return datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    
    def _update_daily_metrics(self, threat_assessment, actual_label):
        """Update daily performance metrics"""
        
        today_str = str(self.today)
        
        if today_str not in self.daily_metrics:
            self.daily_metrics[today_str] = {
                'total_predictions': 0,
                'critical_alerts': 0,
                'high_alerts': 0,
                'medium_alerts': 0,
                'low_alerts': 0,
                'tp': 0,  # True positives (alert + actual threat)
                'fp': 0,  # False positives (alert + no threat)
                'tn': 0,  # True negatives (no alert + no threat)
                'fn': 0,  # False negatives (no alert + threat)
                'avg_score': 0,
                'scores': [],
                'rules_triggered': defaultdict(int)
            }
        
        metrics = self.daily_metrics[today_str]
        
        # Count alert types
        metrics['total_predictions'] += 1
        risk_level = threat_assessment['risk_level']
        metrics[risk_level.lower() + '_alerts'] = metrics.get(risk_level.lower() + '_alerts', 0) + 1
        
        # Calculate metrics if we have ground truth
        if actual_label is not None:
            is_alert = threat_assessment['risk_level'] in ['HIGH', 'CRITICAL']
            
            if is_alert and actual_label == 1:
                metrics['tp'] += 1
            elif is_alert and actual_label == 0:
                metrics['fp'] += 1
            elif not is_alert and actual_label == 0:
                metrics['tn'] += 1
            elif not is_alert and actual_label == 1:
                metrics['fn'] += 1
        
        # Track scores
        metrics['scores'].append(threat_assessment['combined_score'])
        metrics['avg_score'] = sum(metrics['scores']) / len(metrics['scores'])
        
        # Track rules
        for rule in threat_assessment['detected_rules'].keys():
            metrics['rules_triggered'][rule] += 1
        
        # Save metrics
        self._save_metrics()
    
    def _save_metrics(self):
        """Save metrics to file"""
        # Convert defaultdict to regular dict for JSON serialization
        metrics_copy = {}
        for date, data in self.daily_metrics.items():
            metrics_copy[date] = {
                **data,
                'rules_triggered': dict(data['rules_triggered'])
            }
        
        with open(self.metrics_file, 'w') as f:
            json.dump(metrics_copy, f, indent=2)
    
    def get_daily_performance(self, date=None):
        """Get performance metrics for a specific day"""
        if date is None:
            date = self.today
        
        date_str = str(date)
        
        if date_str not in self.daily_metrics:
            return None
        
        metrics = self.daily_metrics[date_str]
        
        # Calculate accuracy metrics if we have ground truth
        total = metrics['tp'] + metrics['fp'] + metrics['tn'] + metrics['fn']
        
        if total > 0:
            accuracy = (metrics['tp'] + metrics['tn']) / total
            precision = metrics['tp'] / (metrics['tp'] + metrics['fp']) if (metrics['tp'] + metrics['fp']) > 0 else 0
            recall = metrics['tp'] / (metrics['tp'] + metrics['fn']) if (metrics['tp'] + metrics['fn']) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        else:
            accuracy = precision = recall = f1 = 0
        
        return {
            'date': date_str,
            'total_predictions': metrics['total_predictions'],
            'alert_distribution': {
                'critical': metrics.get('critical_alerts', 0),
                'high': metrics.get('high_alerts', 0),
                'medium': metrics.get('medium_alerts', 0),
                'low': metrics.get('low_alerts', 0)
            },
            'performance': {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1
            },
            'confusion_matrix': {
                'tp': metrics['tp'],
                'fp': metrics['fp'],
                'tn': metrics['tn'],
                'fn': metrics['fn']
            },
            'avg_risk_score': metrics['avg_score'],
            'top_rules': sorted(
                metrics['rules_triggered'].items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }
    
    def detect_model_drift(self, window_days=7):
        """
        Detect if model performance is degrading
        
        Args:
            window_days: Number of days to look back
            
        Returns:
            drift_report: Dictionary with drift indicators
        """
        
        today = datetime.now().date()
        window_start = today - timedelta(days=window_days)
        
        recent_metrics = []
        for date_str, metrics in self.daily_metrics.items():
            date = datetime.fromisoformat(date_str).date()
            if window_start <= date <= today:
                recent_metrics.append(metrics)
        
        if len(recent_metrics) < 2:
            return None
        
        # Calculate average recall across window
        recalls = []
        for metrics in recent_metrics:
            total = metrics['tp'] + metrics['fn']
            if total > 0:
                recall = metrics['tp'] / total
                recalls.append(recall)
        
        if recalls:
            avg_recall = sum(recalls) / len(recalls)
            min_recall = min(recalls)
            max_recall = max(recalls)
            
            drift_detected = False
            drift_reasons = []
            
            if min_recall < 0.7:  # Recall below 70%
                drift_detected = True
                drift_reasons.append(f"Recall dropped to {min_recall:.2%}")
            
            if max_recall - min_recall > 0.3:  # High variance
                drift_detected = True
                drift_reasons.append(f"High variance in recall ({min_recall:.2%} to {max_recall:.2%})")
            
            return {
                'drift_detected': drift_detected,
                'avg_recall': avg_recall,
                'min_recall': min_recall,
                'max_recall': max_recall,
                'days_monitored': len(recent_metrics),
                'drift_reasons': drift_reasons,
                'recommendation': 'Consider retraining' if drift_detected else 'Model performing normally'
            }
        
        return None
    
    def generate_report(self):
        """Generate comprehensive monitoring report"""
        today_performance = self.get_daily_performance()
        drift_report = self.detect_model_drift()
        
        report = {
            'generated_at': datetime.utcnow().isoformat(),
            'today_performance': today_performance,
            'drift_analysis': drift_report,
            'recommendations': self._get_recommendations(today_performance, drift_report)
        }
        
        return report
    
    def _get_recommendations(self, today_perf, drift_report):
        """Generate recommendations based on performance"""
        recommendations = []
        
        if today_perf:
            if today_perf['performance']['recall'] < 0.8:
                recommendations.append(
                    "Recall below target (80%). Consider increasing contamination rate in training."
                )
            
            if today_perf['performance']['precision'] < 0.7:
                recommendations.append(
                    "Precision below acceptable level (70%). Too many false positives - review rule thresholds."
                )
            
            critical_count = today_perf['alert_distribution']['critical']
            if critical_count == 0 and today_perf['total_predictions'] > 100:
                recommendations.append(
                    "No critical alerts in high volume - verify detection thresholds are not too high."
                )
        
        if drift_report and drift_report['drift_detected']:
            recommendations.append(
                f"Model drift detected: {', '.join(drift_report['drift_reasons'])}"
            )
            recommendations.append(
                "Schedule retraining with recent data."
            )
        
        if not recommendations:
            recommendations.append("Model performing normally - no action required.")
        
        return recommendations


# Example usage function
def example_monitoring():
    """Example of how to use the monitor"""
    
    monitor = ModelMonitor()
    
    # Example log entry
    log_entry = {
        'user': 'john.doe',
        'ip': '192.168.1.100',
        'country': 'US',
        'timestamp': datetime.utcnow().isoformat()
    }
    
    # Example threat assessment (from hybrid detector)
    threat_assessment = {
        'timestamp': datetime.utcnow().isoformat(),
        'risk_level': 'HIGH',
        'combined_score': 65.5,
        'component_scores': {
            'ml_anomaly_score': 45.0,
            'rule_based_score': 50.0,
            'context_multiplier': 1.2
        },
        'detected_rules': {'BRUTE_FORCE': 40, 'FAILED_LOGIN': 10},
        'detected_signals': ['BRUTE_FORCE', 'FAILED_LOGIN'],
        'context_factors': []
    }
    
    # Log the prediction
    monitor.log_prediction(log_entry, threat_assessment, actual_label=1)  # 1 = true threat
    
    # Get performance report
    report = monitor.generate_report()
    
    print(json.dumps(report, indent=2))
