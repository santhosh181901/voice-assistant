import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Tuple
from src.config import Config

logger = logging.getLogger(__name__)

class EmailService:
    """Service to send emails via smtplib with support for real SMTP and safe test/mock mode."""

    def __init__(self):
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT
        self.username = Config.SMTP_USERNAME
        self.password = Config.SMTP_PASSWORD
        self.sender_email = Config.DEFAULT_SENDER_EMAIL
        self.mock_mode = Config.MOCK_EMAIL or not (self.username and self.password)

    def send_email(self, recipient: str, subject: str, body: str) -> Tuple[bool, str]:
        """Sends an email to the specified recipient. Returns (success, status_message)."""
        if not recipient:
            return False, "Recipient email address was not specified."

        subject = subject or "Message from Voice Assistant"
        body = body or "Sent via Python Voice Assistant."

        if self.mock_mode:
            logger.info(f"[MOCK EMAIL SENT] To: {recipient} | Subject: {subject} | Body: {body}")
            print(f"\n--- [DEMO EMAIL LOG] ---")
            print(f"From: {self.sender_email or 'assistant@local.test'}")
            print(f"To: {recipient}")
            print(f"Subject: {subject}")
            print(f"Body: {body}")
            print(f"------------------------\n")
            return True, f"Mock email logged successfully for {recipient}."

        try:
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = recipient
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.sender_email, recipient, msg.as_string())

            return True, f"Email successfully sent to {recipient}."
        except Exception as err:
            logger.error(f"Failed to send email: {err}")
            return False, f"Failed to send email: {str(err)}"
