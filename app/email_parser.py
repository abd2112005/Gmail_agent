from app.schemas import EmailData
from app.gmail_client import GmailClient


def parse_email_message(message: dict) -> EmailData:
    """
    Convert a raw Gmail API message into a clean EmailData object.

    We extract:
    - sender
    - subject
    - snippet
    - plain-text body
    """

    headers = message.get("payload", {}).get("headers", [])

    sender = ""
    subject = ""

    # Gmail stores metadata like From / Subject in the headers list.
    for header in headers:
        name = header.get("name", "").lower()
        value = header.get("value", "")

        if name == "from":
            sender = value
        elif name == "subject":
            subject = value

    payload = message.get("payload", {})
    body = GmailClient.extract_body(payload)

    return EmailData(
        message_id=message.get("id", ""),
        thread_id=message.get("threadId", ""),
        sender=sender,
        subject=subject,
        snippet=message.get("snippet", ""),
        body=body,
    )