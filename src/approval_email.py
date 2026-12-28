
import os
import base64
import uuid

from src.approval_store import save_approval
from email.mime.text import MIMEText
from pathlib import Path

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

# Send emails and read approval replies.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly"
]


def get_gmail_service():
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)

        TOKEN_FILE.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)



def send_approval_email(order_id, refund_amount, graph_thread_id=None):
    service = get_gmail_service()

    recipient = os.getenv("APPROVAL_EMAIL")

    if not recipient:
        raise ValueError("APPROVAL_EMAIL is missing in .env")

    approval_id = f"APR-{uuid.uuid4().hex[:12].upper()}"

    subject = (
        f"Refund Approval Required - Order {order_id} - {approval_id}"
    )

    body = f"""
Hello,

A customer refund request requires your approval.

Order ID: {order_id}
Refund Amount: ₹{refund_amount}
Approval ID: {approval_id}

Please reply with exactly one of the following:

APPROVE {approval_id}
REJECT {approval_id}

No refund will be processed without approval.

Regards,
Customer Support Agent
"""

    message = MIMEText(body)
    message["to"] = recipient
    message["subject"] = subject

    raw_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    result = service.users().messages().send(
        userId="me",
        body={"raw": raw_message}
    ).execute()

    save_approval(
        approval_id=approval_id,
        order_id=order_id,
        refund_amount=refund_amount,
        gmail_message_id=result["id"],
        gmail_thread_id=result["threadId"],
        graph_thread_id=graph_thread_id
    )

    print("Approval email sent successfully.")
    print("Approval ID:", approval_id)
    print("Gmail Message ID:", result["id"])
    print("Gmail Thread ID:", result["threadId"])

    return {
        "approval_id": approval_id,
        "message_id": result["id"],
        "thread_id": result["threadId"]
    }


if __name__ == "__main__":
    result = send_approval_email(
        order_id="ORD1001",
        refund_amount=55000
    )

    print(result)
