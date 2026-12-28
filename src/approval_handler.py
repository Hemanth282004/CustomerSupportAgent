
import os
import base64
import re
from pathlib import Path
from email.utils import parseaddr
from src.approval_store import get_approval, record_decision
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
TOKEN_FILE = BASE_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly"
]


def get_gmail_service():
    credentials = Credentials.from_authorized_user_file(
        str(TOKEN_FILE), SCOPES
    )

    # Refresh expired access token using refresh token
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    # Verify credentials after refresh
    if not credentials.valid:
        raise RuntimeError("Gmail token invalid. Re-authenticate.")

    # Save refreshed token
    TOKEN_FILE.write_text(credentials.to_json())

    return build("gmail", "v1", credentials=credentials)


def decode_body(payload):
    """Extract plain-text body, including nested MIME parts."""
    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data")
        if data:
            return base64.urlsafe_b64decode(data).decode(
                "utf-8", errors="replace"
            )

    for part in payload.get("parts", []):
        body = decode_body(part)
        if body:
            return body

    return ""


def extract_new_reply(body, approval_id):
    """Ignore quoted text and inspect only the newly written reply."""
    lines = []

    for line in body.splitlines():
        stripped = line.strip()

        if (
            stripped.startswith(">")
            or re.match(r"On .+wrote:", stripped, re.IGNORECASE)
            or stripped.startswith("---------- Forwarded message")
        ):
            break

        lines.append(stripped)

    new_text = "\n".join(lines).strip()

    pattern = (
        rf"^(APPROVE|REJECT)\s+{re.escape(approval_id)}$"
    )

    matches = re.findall(pattern, new_text, re.IGNORECASE)

    if len(matches) != 1:
        return None

    return matches[0].lower()



def check_approval_reply(approval_id):
    service = get_gmail_service()

    # Retrieve the approval request from SQLite
    approval = get_approval(approval_id)

    if not approval:
        return {"status": "not_found"}

    if approval["status"] != "pending":
        return {
            "status": approval["status"],
            "message": "Approval has already been processed."
        }

    original_message_id = approval["gmail_message_id"]
    thread_id = approval["gmail_thread_id"]

    approver_email = os.getenv(
        "APPROVAL_EMAIL", ""
    ).strip().lower()

    original = service.users().messages().get(
        userId="me",
        id=original_message_id,
        format="full"
    ).execute()

    original_time = int(original["internalDate"])

    thread = service.users().threads().get(
        userId="me",
        id=thread_id,
        format="full"
    ).execute()

    for message in thread.get("messages", []):

        if message["id"] == original_message_id:
            continue

        if int(message["internalDate"]) <= original_time:
            continue

        headers = message.get("payload", {}).get("headers", [])

        sender = next(
            (h["value"] for h in headers
             if h["name"].lower() == "from"),
            ""
        )

        sender_email = parseaddr(sender)[1].lower()

        if sender_email != approver_email:
            continue

        body = decode_body(message["payload"])
        decision = extract_new_reply(body, approval_id)

        if not decision:
            continue

        normalized = (
            "approved" if decision == "approve" else "rejected"
        )

        saved = record_decision(
            approval_id=approval_id,
            decision=normalized,
            approver_email=sender_email,
            reply_message_id=message["id"]
        )

        if not saved:
            return {"status": "already_processed"}

        return {
            "status": normalized,
            "approval_id": approval_id,
            "order_id": approval["order_id"],
            "approver": sender_email,
            "message_id": message["id"]
        }

    return {
        "status": "pending",
        "message": "Waiting for human approval."
    }


def debug_approval_thread(original_message_id):
    service = get_gmail_service()

    original = service.users().messages().get(
        userId="me",
        id=original_message_id,
        format="full"
    ).execute()

    thread_id = original["threadId"]

    thread = service.users().threads().get(
        userId="me",
        id=thread_id,
        format="full"
    ).execute()

    print("\nMessages found:", len(thread.get("messages", [])))

    for msg in thread.get("messages", []):
        headers = msg.get("payload", {}).get("headers", [])

        def header(name):
            return next(
                (h["value"] for h in headers
                 if h["name"].lower() == name.lower()),
                "Not found"
            )

        print("\n-------------------------")
        print("Message ID:", msg["id"])
        print("Thread ID:", msg["threadId"])
        print("Date:", msg.get("internalDate"))
        print("From:", header("From"))
        print("To:", header("To"))
        print("Subject:", header("Subject"))
        print("In-Reply-To:", header("In-Reply-To"))
        print("MIME type:", msg["payload"].get("mimeType"))
        print("Body:", repr(decode_body(msg["payload"])[:1000]))



def find_approval_messages(approval_id):
    service = get_gmail_service()

    query = f'in:anywhere from:me "{approval_id}"'

    results = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=20
    ).execute()

    print("Messages found:", len(results.get("messages", [])))

    for item in results.get("messages", []):
        msg = service.users().messages().get(
            userId="me",
            id=item["id"],
            format="full"
        ).execute()

        headers = msg["payload"].get("headers", [])

        print("\nMessage ID:", msg["id"])
        print("Thread ID:", msg["threadId"])
        print("Internal Date:", msg.get("internalDate"))

        for h in headers:
            if h["name"].lower() in [
                "from", "subject", "message-id",
                "in-reply-to", "references"
            ]:
                print(f"{h['name']}: {h['value']}")


if __name__ == "__main__":
    result = check_approval_reply("APR-25C7274205D9")
    print(result)

# if __name__ == "__main__":
#     find_approval_messages("TEST-001")


# if __name__ == "__main__":
#     result = check_approval_reply(
#         approval_id="TEST-001",
#         original_message_id="1a2b2a9a6781bcc7"
#     )

    print(result)
