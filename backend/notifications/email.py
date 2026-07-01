"""Email notification sender via SMTP."""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


async def send_email(subject: str, body: str, to: str = ""):
    """Send an email via SMTP."""
    host = os.getenv("SMTP_HOST", "")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER", "")
    pwd = os.getenv("SMTP_PASS", "")
    sender = os.getenv("EMAIL_FROM", user)
    recipient = to or os.getenv("EMAIL_TO", "")

    if not host or not user or not recipient:
        print("[notify] Email SMTP not configured — skipping")
        return False

    msg = MIMEMultipart("alternative")
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    msg.attach(MIMEText(body.replace("\n", "<br>"), "html"))

    try:
        with smtplib.SMTP(host, port) as server:
            server.starttls()
            server.login(user, pwd)
            server.sendmail(sender, recipient, msg.as_string())
        return True
    except Exception as e:
        print(f"[notify] Email error: {e}")
        return False