import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email_alert(alert: dict):
    """
    Sends an email alert using Gmail App Password.
    Builds a nice HTML body with the alert details.
    """
    
    sender_email = os.getenv("GMAIL_USER")
    sender_password = os.getenv("GMAIL_PASSWORD")
    recipient_email = os.getenv("ALERT_RECIPIENT", sender_email) # Default to self if not set

    if not sender_email or not sender_password:
        print("Skipping email alert: GMAIL_USER or GMAIL_PASSWORD not set.")
        return

    subject = f"🚨 AI Security Alert: Threat Detected ({alert.get('severity', 'UNKNOWN')})"
    
    # Create HTML body
    html_body = f"""
    <html>
      <body>
        <h2>Security Threat Detected</h2>
        <p><strong>Severity:</strong> {alert.get('severity')}</p>
        <p><strong>Risk Score:</strong> {alert.get('risk_score')}</p>
        <p><strong>User:</strong> {alert.get('user')}</p>
        <p><strong>IP:</strong> {alert.get('ip')}</p>
        
        <h3>AI Analysis</h3>
        <p>{alert.get('summary', 'No summary available.')}</p>
        
        <h3>Signals</h3>
        <ul>
    """
    
    for signal in alert.get("signals", []):
        html_body += f"<li>{signal}</li>"
        
    html_body += """
        </ul>
        <p>Please investigate immediately.</p>
      </body>
    </html>
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(html_body, 'html'))

    try:
        # Connect to Gmail SMTP server
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"Email alert sent to {recipient_email}")
    except Exception as e:
        print(f"Failed to send email alert: {e}")
