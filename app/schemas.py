from pydantic import BaseModel


class EmailData(BaseModel):
    """
    Cleaned email data that our app uses after parsing the raw Gmail response.
    """

    message_id: str
    thread_id: str
    sender: str
    subject: str
    snippet: str
    body: str


class EmailDecision(BaseModel):
    """
    Structured output returned by the AI agent after analyzing an email.
    """

    category: str
    priority: str
    action: str
    reason: str
    draft_reply: str