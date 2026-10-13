"""
HYBRID THREAT DETECTOR
- Combines rule-based detection with ML anomaly scores
- Proper weighted ensemble approach
- Context-aware threat assessment
"""

import json
from datetime import datetime


class HybridThreatDetector:
    """Combined rule-based + ML anomaly detection"""
    
    # Weight configuration (can be tuned based on operational experience)
    WEIGHTS = {
        'ml_score': 0.40,      # 40% - ML anomaly detection
        'rule_score': 0.35,    # 35% - Rule-based patterns
        'context_score': 0.25  # 25% - Contextual factors
    }
    
    # Rule-based thresholds
    RULE_SCORES = {
        'FAILED_LOGIN': 10,
        'BRUTE_FORCE': 40,
        'API_ABUSE': 30,
        'IMPOSSIBLE_TRAVEL': 25,
        'NEW_LOCATION': 15,
        'SQL_INJECTION': 50,
        'OFF_HOURS_LOGIN': 20,
        'RARE_COUNTRY': 15,
        'SUSPICIOUS_USER_AGENT': 15
    }
    
    # Context-based risk multipliers
    CONTEXT_MULTIPLIERS = {
        'admin_access': 1.5,           # Higher risk for admin accounts
        'sensitive_resource': 1.3,     # Higher risk for sensitive resources
        'multiple_failures': 1.4,      # Multiple failures increase risk
        'new_ip_location': 1.2,        # Access from new IP/location
    }
    
    @staticmethod
    def calculate_rule_score(signals):
        """
        Calculate risk score from rule-based signals
        
        Args:
            signals: List of detected threat signals
            
        Returns:
            score: 0-100 risk score
        """
        score = 0
        detected_rules = {}
        
        for signal in signals:
            rule_score = HybridThreatDetector.RULE_SCORES.get(signal, 0)
            score += rule_score
            detected_rules[signal] = rule_score
        
        # Cap score at 100
        score = min(100, score)
        
        return score, detected_rules
    
    @staticmethod
    def calculate_risk_level(combined_score):
        """Convert numerical score to risk level"""
        if combined_score >= 80:
            return "CRITICAL"
        elif combined_score >= 60:
            return "HIGH"
        elif combined_score >= 40:
            return "MEDIUM"
        elif combined_score >= 20:
            return "LOW"
        else:
            return "MINIMAL"
    
    @staticmethod
    def get_recommended_action(risk_level):
        """Get recommended security action based on risk level"""
        actions = {
            'CRITICAL': [
                'IMMEDIATE block user session',
                'Trigger incident response',
                'Notify security team immediately',
                'Enable MFA requirement',
                'Log for forensics'
            ],
            'HIGH': [
                'Block user session temporarily',
                'Require additional authentication',
                'Log detailed event',
                'Alert security team',
                'Monitor for further activity'
            ],
            'MEDIUM': [
                'Flag for review',
                'Log event',
                'Monitor user activity',
                'Request reauthentication'
            ],
            'LOW': [
                'Log event',
                'Monitor activity'
            ],
            'MINIMAL': [
                'Standard logging'
            ]
        }
        return actions.get(risk_level, [])
    
    @classmethod
    def detect_threat(cls, log, ml_detector, detected_signals=None, context=None):
        """
        Comprehensive threat detection combining multiple signals
        
        Args:
            log: Log entry dictionary
            ml_detector: ML anomaly detector instance
            detected_signals: List of rule-based signals (optional)
            context: Contextual information (optional)
            
        Returns:
            threat_assessment: Comprehensive threat assessment dictionary
        """
        
        if detected_signals is None:
            detected_signals = []
        if context is None:
            context = {}
        
        # Get ML anomaly score and prediction
        ml_result = ml_detector.get_anomaly_score(log)
        ml_score = ml_result['score'] * 100  # Convert to 0-100 scale
        
        # Get rule-based score
        rule_score, detected_rules = cls.calculate_rule_score(detected_signals)
        
        # Calculate context-based adjustments
        context_multiplier = 1.0
        context_factors = []
        
        if context.get('is_admin', False):
            context_multiplier *= cls.CONTEXT_MULTIPLIERS['admin_access']
            context_factors.append('admin_access')
        
        if context.get('sensitive_resource', False):
            context_multiplier *= cls.CONTEXT_MULTIPLIERS['sensitive_resource']
            context_factors.append('sensitive_resource')
        
        if context.get('recent_failures', 0) > 2:
            context_multiplier *= cls.CONTEXT_MULTIPLIERS['multiple_failures']
            context_factors.append('multiple_failures')
        
        if context.get('new_ip_location', False):
            context_multiplier *= cls.CONTEXT_MULTIPLIERS['new_ip_location']
            context_factors.append('new_ip_location')
        
        # Calculate weighted ensemble score
        combined_score = (
            (cls.WEIGHTS['ml_score'] * ml_score) +
            (cls.WEIGHTS['rule_score'] * rule_score) +
            (cls.WEIGHTS['context_score'] * (context_multiplier - 1.0) * 100)
        )
        
        # Apply context multiplier
        combined_score *= context_multiplier
        combined_score = min(100, max(0, combined_score))  # Clamp to 0-100
        
        # Determine risk level
        risk_level = cls.calculate_risk_level(combined_score)
        
        # Get recommended actions
        recommended_actions = cls.get_recommended_action(risk_level)
        
        # Build comprehensive threat assessment
        threat_assessment = {
            'timestamp': datetime.utcnow().isoformat(),
            'combined_score': float(combined_score),
            'risk_level': risk_level,
            'confidence': float(ml_result['confidence']),
            
            # Component scores
            'component_scores': {
                'ml_anomaly_score': float(ml_score),
                'rule_based_score': float(rule_score),
                'context_multiplier': float(context_multiplier)
            },
            
            # Detected patterns
            'detected_rules': detected_rules,
            'detected_signals': detected_signals,
            'context_factors': context_factors,
            
            # ML details
            'ml_details': {
                'prediction': ml_result['prediction'],
                'severity': ml_result['severity'],
                'confidence': float(ml_result['confidence']),
                'raw_decision': float(ml_result['raw_decision'])
            },
            
            # Recommended actions
            'recommended_actions': recommended_actions,
            
            # Log reference
            'log_summary': {
                'user': log.get('user', 'unknown'),
                'ip': log.get('ip', 'unknown'),
                'country': log.get('country', 'unknown'),
                'timestamp': log.get('timestamp', 'unknown')
            }
        }
        
        return threat_assessment
    
    @staticmethod
    def format_threat_report(threat_assessment):
        """Format threat assessment for human readability"""
        report = f"""
THREAT ASSESSMENT REPORT
========================
Timestamp: {threat_assessment['timestamp']}
Risk Level: {threat_assessment['risk_level']}
Combined Score: {threat_assessment['combined_score']:.2f}/100
Confidence: {threat_assessment['confidence']:.2%}

LOG INFORMATION
===============
User: {threat_assessment['log_summary']['user']}
IP: {threat_assessment['log_summary']['ip']}
Country: {threat_assessment['log_summary']['country']}
Time: {threat_assessment['log_summary']['timestamp']}

DETECTION COMPONENTS
====================
ML Anomaly Score: {threat_assessment['component_scores']['ml_anomaly_score']:.2f}/100
Rule-Based Score: {threat_assessment['component_scores']['rule_based_score']:.2f}/100
Context Multiplier: {threat_assessment['component_scores']['context_multiplier']:.2f}x

DETECTED PATTERNS
=================
Rules Triggered:
"""
        for rule, score in threat_assessment['detected_rules'].items():
            report += f"  • {rule}: +{score} points\n"
        
        if threat_assessment['context_factors']:
            report += "\nContext Factors:\n"
            for factor in threat_assessment['context_factors']:
                report += f"  • {factor}\n"
        
        report += f"""
RECOMMENDED ACTIONS
===================
"""
        for i, action in enumerate(threat_assessment['recommended_actions'], 1):
            report += f"{i}. {action}\n"
        
        return report


# Convenience functions for integration
def detect_threat_hybrid(log, ml_detector, signals=None, context=None):
    """Wrapper function for hybrid detection"""
    return HybridThreatDetector.detect_threat(log, ml_detector, signals, context)


def get_threat_report(threat_assessment):
    """Wrapper function for threat report"""
    return HybridThreatDetector.format_threat_report(threat_assessment)
