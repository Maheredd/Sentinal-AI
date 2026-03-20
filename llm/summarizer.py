import os

def summarize_safe(alert):
    try:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"""
        Act as a Cyber Security Analyst for Sentinel-AI.
        Analyze the following security alert and provide a clear, human-readable explanation.
        
        ALERT CONTEXT:
        - User: {alert.get('user', 'Unknown')}
        - IP Address: {alert.get('ip')}
        - Location: {alert.get('city', 'Unknown')}, {alert.get('country', 'Unknown')} {alert.get('flag', '')}
        - ISP: {alert.get('isp', 'Unknown')}
        - Detected Signals: {alert.get('signals', [])}
        - Severity: {alert['severity']} (Risk Score: {alert['risk_score']})
        - Anomaly Factors: {alert.get('risk_score') > 50 and 'High Risk Score' or 'Rule Violation'}
        
        INSTRUCTIONS:
        1. **Summary**: Write 1-2 sentences summarizing the event. Mention the location and user if relevant.
        2. **Root Causes**: List specific reasons for the alert (e.g., "Login from unusual location", "Known malicious ISP").
        3. **Tone**: 
           - LOW/MEDIUM: Informational/Cautionary.
           - HIGH/CRITICAL: Urgent and Warning.
        4. **Geo-Context**: Explicitly comment on the location (e.g., "This location is new for this user").
        5. **Format**: Use the following structure:
           
           **Summary:**
           [Summary text]
           
           **Root Causes:**
           - [Cause 1]
           - [Cause 2]
           
           **Recommended Action:**
           [Action based on severity]
        """

        response = model.generate_content(prompt)
        return response.text

    except Exception:
        return "Suspicious behavior detected based on security rules and anomaly analysis."
