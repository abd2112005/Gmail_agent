import os.path
import base64
from email.mime.text import MIMEText
from email.utils import parseaddr

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from app.config import GMAIL_CREDENTIALS_PATH, TOKEN_PATH

# gmail.modify allows us to:
# - read messages
# - inspect mailbox contents
# - create drafts
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


class GmailClient:
    """
    Small wrapper around the Gmail API.

    Responsibilities:
    - authenticate with OAuth
    - fetch unread emails
    - fetch full message details
    - extract plain-text bodies
    - create reply drafts in Gmail
    """

    def __init__(self):
        self.service = self._authenticate()

    def _authenticate(self):
        """
        Authenticate with Gmail using OAuth.

        On first run:
        - opens the browser
        - asks the user to sign in
        - stores token.json locally

        On later runs:
        - reuses token.json
        - refreshes it if needed
        """
        creds = None

        if os.path.exists(TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    GMAIL_CREDENTIALS_PATH,
                    SCOPES,
                )
                creds = flow.run_local_server(port=0)

            with open(TOKEN_PATH, "w") as token:
                token.write(creds.to_json())

        return build("gmail", "v1", credentials=creds)

    def get_unread_messages(self, max_results=5):
        """
        Fetch a list of unread message IDs from Gmail.

        This returns lightweight message references, not the full email body.
        """
        results = self.service.users().messages().list(
            userId="me",
            labelIds=["UNREAD"],
            maxResults=max_results,
        ).execute()

        return results.get("messages", [])

    def get_message_details(self, message_id):
        """
        Fetch the full details for a single Gmail message by ID.
        """
        message = self.service.users().messages().get(
            userId="me",
            id=message_id,
            format="full",
        ).execute()

        return message

    @staticmethod
    def extract_body(payload):
        """
        Extract the plain-text body from a Gmail message payload.

        Gmail bodies are often base64-url encoded. We decode them here.
        If the email is multipart, we search for the text/plain part.
        """
        body = ""

        if "parts" in payload:
            for part in payload["parts"]:
                mime_type = part.get("mimeType", "")
                data = part.get("body", {}).get("data")

                if mime_type == "text/plain" and data:
                    body += base64.urlsafe_b64decode(data).decode(
                        "utf-8",
                        errors="ignore",
                    )
        else:
            data = payload.get("body", {}).get("data")
            if data:
                body += base64.urlsafe_b64decode(data).decode(
                    "utf-8",
                    errors="ignore",
                )

        return body.strip()

    def create_reply_draft(self, original_message: dict, draft_body: str):
        """
        Create a Gmail reply draft linked to the original email thread.

        This function:
        - extracts the original sender
        - keeps the same subject (with Re: if needed)
        - attaches the new message to the same thread
        - creates a draft in Gmail instead of sending it automatically
        """
        headers = original_message.get("payload", {}).get("headers", [])

        subject = ""
        recipient = ""
        message_id_header = ""

        for header in headers:
            name = header.get("name", "").lower()
            value = header.get("value", "")

            if name == "subject":
                subject = value
            elif name == "from":
                recipient = parseaddr(value)[1] or value
            elif name == "message-id":
                message_id_header = value

        if not recipient:
            raise ValueError("Could not determine recipient email address.")

        if subject and not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"

        # Build a valid MIME email message for Gmail.
        mime_message = MIMEText(draft_body)
        mime_message["to"] = recipient
        mime_message["subject"] = subject

        thread_id = original_message.get("threadId")

        # These headers help Gmail keep the draft associated with the original conversation.
        if message_id_header:
            mime_message["In-Reply-To"] = message_id_header
            mime_message["References"] = message_id_header

        encoded_message = base64.urlsafe_b64encode(
            mime_message.as_bytes()
        ).decode()

        draft_payload = {
            "message": {
                "raw": encoded_message,
                "threadId": thread_id,
            }
        }

        draft = self.service.users().drafts().create(
            userId="me",
            body=draft_payload,
        ).execute()

        return draft