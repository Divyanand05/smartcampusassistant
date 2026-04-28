import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# --- Your Credentials (set via environment variables) ---
import os
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")

def send_real_email(receiver_email, subject, body):
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = receiver_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        # SSL Connection (Most Reliable)
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"SUCCESS: Email sent to {receiver_email}")
        return True
    except Exception as e:
        print(f"ERROR: Email failed: {e}")
        return False
