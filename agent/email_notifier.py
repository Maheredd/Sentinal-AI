import smtplib
import os
import html
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger("email_notifier")

def send_email_alert(alert: dict):
    """
    Sends an email alert using Gmail App Password.
    HTML-escapes every value inserted to prevent injection.
    """
    sender_email = os.getenv("GMAIL_USER")
    sender_password = os.getenv("GMAIL_PASSWORD")
    recipient_email = os.getenv("ALERT_RECIPIENT", sender_email)

    if not sender_email or not sender_password:
        logger.info("Skipping email alert: GMAIL_USER or GMAIL_PASSWORD not set.")
        return

    severity_esc = html.escape(str(alert.get('severity', 'UNKNOWN')))
    risk_score_esc = html.escape(str(alert.get('risk_score', 0)))
    user_esc = html.escape(str(alert.get('user', 'unknown')))
    ip_esc = html.escape(str(alert.get('ip', 'unknown')))
    country_esc = html.escape(str(alert.get('country', 'unknown')))
    summary_esc = html.escape(str(alert.get('summary', 'No summary available.')))

    subject = f"🚨 AI Security Alert: Threat Detected ({severity_esc})"

    signals_html = ""
    for signal in alert.get("signals", []):
        signals_html += f"<li><code>{html.escape(str(signal))}</code></li>"

    html_body = f"""<!DOCTYPE html>
<html>
  <head>
    <meta charset="utf-8">
  </head>
  <body style="font-family: Arial, sans-serif; background-color: #0f172a; color: #f8fafc; padding: 24px;">
    <div style="max-width: 600px; margin: 0 auto; background-color: #1e293b; border-radius: 8px; border: 1px solid #334155; padding: 24px;">
      <h2 style="color: #f43f5e; margin-top: 0;">🚨 Security Threat Detected</h2>
      <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px; font-size: 14px;">
        <tr><td style="padding: 6px 0; color: #94a3b8;">Severity:</td><td style="font-weight: bold; color: #f43f5e;">{severity_esc}</td></tr>
        <tr><td style="padding: 6px 0; color: #94a3b8;">Risk Score:</td><td style="font-weight: bold;">{risk_score_esc} / 100</td></tr>
        <tr><td style="padding: 6px 0; color: #94a3b8;">Target User:</td><td>{user_esc}</td></tr>
        <tr><td style="padding: 6px 0; color: #94a3b8;">Attacker IP:</td><td>{ip_esc} ({country_esc})</td></tr>
      </table>

      <h3 style="color: #38bdf8; border-bottom: 1px solid #334155; padding-bottom: 8px;">Threat Signals</h3>
      <ul style="color: #cbd5e1;">
        {signals_html}
      </ul>

      <h3 style="color: #38bdf8; border-bottom: 1px solid #334155; padding-bottom: 8px;">AI Incident Analysis</h3>
      <div style="background-color: #0f172a; padding: 12px; border-radius: 6px; font-size: 13px; line-height: 1.5; color: #e2e8f0; white-space: pre-wrap;">
{summary_esc}
      </div>

      <p style="margin-top: 24px; font-size: 12px; color: #64748b; text-align: center;">
        Generated automatically by Sentinel-AI Autonomous Cloud Security Agent.
      </p>
    </div>
  </body>
</html>"""

    msg = MIMEMultipart("alternative")
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(html_body, 'html'))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        logger.info(f"Email alert sent to {recipient_email}")
    except Exception as e:
        logger.error(f"Failed to send email alert: {e}")
