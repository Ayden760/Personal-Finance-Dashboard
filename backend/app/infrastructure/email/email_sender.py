import smtplib
import ssl
from email.message import EmailMessage

from app.core.config import settings


class EmailSender:
    def send_verification_email(
        self,
        recipient: str,
        verification_link: str,
    ) -> None:
        message = EmailMessage()
        message["Subject"] = "Verify your email address"
        message["From"] = settings.smtp_username
        message["To"] = recipient
        message.set_content(
            f"Verify your email address using this link:\n\n{verification_link}"
        )

        with smtplib.SMTP(
            settings.smtp_host,
            settings.smtp_port,
            timeout=15,
        ) as smtp:
            smtp.starttls(context=ssl.create_default_context())

            smtp.login(
                settings.smtp_username,
                settings.smtp_password.get_secret_value(),
            )
            smtp.send_message(message)
