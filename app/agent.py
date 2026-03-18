import json

from openai import OpenAI, RateLimitError

from app.config import OPENAI_API_KEY
from app.schemas import EmailData, EmailDecision

# Create the OpenAI client once so it can be reused for all email analyses.
client = OpenAI(api_key=OPENAI_API_KEY)


def clean_json_text(text: str) -> str:
    """
    Clean model output before parsing it as JSON.

    Sometimes language models wrap JSON in markdown code fences like:
    ```json
    { ... }
    ```

    This function removes those wrappers if they appear.
    """
    text = text.strip()

    if text.startswith("```json"):
        text = text.removeprefix("```json").strip()
    elif text.startswith("```"):
        text = text.removeprefix("```").strip()

    if text.endswith("```"):
        text = text.removesuffix("```").strip()

    return text


def analyze_email(email: EmailData) -> EmailDecision:
    """
    Send a parsed email to the LLM and return a structured EmailDecision.

    The model is asked to:
    - classify the email
    - estimate priority
    - decide an action
    - explain its reasoning
    - generate a draft reply when appropriate
    """

    prompt = f"""
You are an AI email assistant.

Return ONLY valid raw JSON.
Do not use markdown.
Do not wrap the response in triple backticks.

Your task is to analyze the email and return a JSON object with exactly these fields:
- category
- priority
- action
- reason
- draft_reply

Rules:
- category must be one of: job/internship, personal, newsletter, marketing, meeting, support/admin, spam, other
- priority must be one of: low, medium, high
- action must be one of: reply, ignore, review
- draft_reply should be professional, concise, and relevant to the email
- if no reply is needed, set draft_reply to an empty string
- do not invent facts
- if the email asks for information not provided, write a clarification-style reply

Email sender: {email.sender}
Email subject: {email.subject}
Email snippet: {email.snippet}
Email body: {email.body}
"""

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt,
        )
    except RateLimitError:
        raise ValueError(
            "OpenAI API quota/billing limit reached. Check your API billing and available credits."
        )

    raw_text = response.output_text.strip()
    cleaned_text = clean_json_text(raw_text)

    try:
        parsed = json.loads(cleaned_text)
    except json.JSONDecodeError:
        raise ValueError(f"Model did not return valid JSON:\n{raw_text}")

    return EmailDecision(**parsed)