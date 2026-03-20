import base64
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from .config import GMAIL_SENDER, CREDENTIALS_PATH, TOKEN_PATH

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.compose"
]


class GmailClient:

    def __init__(self):
        self.service = self._authenticate()

    def _authenticate(self):
        creds = None

        if os.path.exists(TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(
                TOKEN_PATH, SCOPES
            )

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_PATH, SCOPES
                )
                creds = flow.run_local_server(port=0)

            with open(TOKEN_PATH, "w") as token:
                token.write(creds.to_json())

        return build("gmail", "v1", credentials=creds)

    def _build_raw_message(
        self,
        to: str,
        subject: str,
        body: str,
        attachment_path: str = None
    ) -> str:
        """Shared MIME builder — used by both send() and save_gmail_draft()."""
        message = MIMEMultipart("mixed")
        message["From"] = GMAIL_SENDER
        message["To"] = to if to else ""
        message["Subject"] = subject
        alternative = MIMEMultipart("alternative")
        import re
        plain = re.sub(r'<[^>]+>', '', body).strip()
        alternative.attach(MIMEText(plain, "plain"))

        html = f"""<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">
    {body}
    </body></html>"""
        alternative.attach(MIMEText(html, "html"))
        message.attach(alternative)

        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={os.path.basename(attachment_path)}"
            )
            message.attach(part)

        return base64.urlsafe_b64encode(message.as_bytes()).decode()

    def send(
        self,
        to: str,
        subject: str,
        body: str,
        attachment_path: str = None
    ) -> dict:
        raw = self._build_raw_message(to, subject, body, attachment_path)
        result = self.service.users().messages().send(
            userId="me",
            body={"raw": raw}
        ).execute()
        return {"status": "sent", "message_id": result["id"]}

    def save_gmail_draft(
        self,
        to: str,
        subject: str,
        body: str,
        attachment_path: str = None
    ) -> dict:
        raw = self._build_raw_message(to, subject, body, attachment_path)
        result = self.service.users().drafts().create(
            userId="me",
            body={"message": {"raw": raw}}
        ).execute()
        return {"status": "draft_saved_gmail", "draft_id": result["id"]}
