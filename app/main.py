from app.gmail_client import GmailClient
from app.email_parser import parse_email_message
from app.agent import analyze_email


def main():
    """
    Main app entry point.

    Flow:
    1. Connect to Gmail
    2. Fetch unread emails
    3. Parse each email
    4. Analyze it with the AI model
    5. Print the decision
    6. Create a Gmail draft if the model recommends replying
    """
    gmail = GmailClient()

    unread_messages = gmail.get_unread_messages(max_results=5)

    if not unread_messages:
        print("No unread emails found.")
        return

    print(f"Found {len(unread_messages)} unread email(s).\n")

    for item in unread_messages:
        message_id = item["id"]
        raw_message = gmail.get_message_details(message_id)
        parsed_email = parse_email_message(raw_message)

        print("=" * 80)
        print("EMAIL")
        print(f"From: {parsed_email.sender}")
        print(f"Subject: {parsed_email.subject}")
        print(f"Snippet: {parsed_email.snippet}")
        print()

        try:
            decision = analyze_email(parsed_email)

            print("AI DECISION")
            print(f"Category: {decision.category}")
            print(f"Priority: {decision.priority}")
            print(f"Action: {decision.action}")
            print(f"Reason: {decision.reason}")
            print("Draft Reply:")
            print(decision.draft_reply or "[No reply needed]")
            print()

            # Only create a Gmail draft if the model decided a reply is needed.
            if decision.action == "reply" and decision.draft_reply.strip():
                created_draft = gmail.create_reply_draft(
                    original_message=raw_message,
                    draft_body=decision.draft_reply,
                )
                print(
                    f"Gmail draft created successfully. Draft ID: {created_draft.get('id')}"
                )
            else:
                print("No Gmail draft created for this email.")

        except Exception as exc:
            print(f"Failed to analyze email: {exc}")

        print("=" * 80)
        print()


if __name__ == "__main__":
    main()