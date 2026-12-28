
import sqlite3
import sys
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "approval_registry.db"
# print("APPROVAL DB:", DB_PATH, file=sys.stderr)

def get_connection():
    return sqlite3.connect(DB_PATH, timeout=30)


def initialize_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS refund_approvals (
                approval_id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                refund_amount REAL NOT NULL,
                gmail_message_id TEXT NOT NULL,
                gmail_thread_id TEXT NOT NULL,
                graph_thread_id TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                approver_email TEXT,
                reply_message_id TEXT,
                created_at TEXT NOT NULL,
                decided_at TEXT,
                execution_status TEXT NOT NULL DEFAULT 'pending',
                executed_at TEXT
            )
        """)

        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(refund_approvals)"
            ).fetchall()
        }

        if "execution_status" not in columns:
            conn.execute("""
                ALTER TABLE refund_approvals
                ADD COLUMN execution_status TEXT NOT NULL DEFAULT 'pending'
            """)

        if "executed_at" not in columns:
            conn.execute("""
                ALTER TABLE refund_approvals
                ADD COLUMN executed_at TEXT
            """)

def save_approval(
    approval_id,
    order_id,
    refund_amount,
    gmail_message_id,
    gmail_thread_id,
    graph_thread_id=None
):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO refund_approvals (
                approval_id,
                order_id,
                refund_amount,
                gmail_message_id,
                gmail_thread_id,
                graph_thread_id,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            approval_id,
            order_id,
            refund_amount,
            gmail_message_id,
            gmail_thread_id,
            graph_thread_id,
            datetime.now(timezone.utc).isoformat()
        ))


def get_approval(approval_id):
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute("""
            SELECT * FROM refund_approvals
            WHERE approval_id = ?
        """, (approval_id,)).fetchone()

        return dict(row) if row else None

def get_pending_approval(order_id):
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute("""
            SELECT * FROM refund_approvals
            WHERE order_id = ?
              AND status = 'pending'
            ORDER BY created_at DESC
            LIMIT 1
        """, (order_id,)).fetchone()

        return dict(row) if row else None


def record_decision(
    approval_id,
    decision,
    approver_email,
    reply_message_id
):
    if decision not in ("approved", "rejected"):
        raise ValueError("Invalid approval decision.")

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE refund_approvals
            SET status = ?,
                approver_email = ?,
                reply_message_id = ?,
                decided_at = ?
            WHERE approval_id = ?
              AND status = 'pending'
        """, (
            decision,
            approver_email,
            reply_message_id,
            datetime.now(timezone.utc).isoformat(),
            approval_id
        ))

        return cursor.rowcount == 1


def consume_approved_refund(
    approval_id: str,
    order_id: str,
    refund_amount: float
) -> dict:

    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute("""
            SELECT order_id, refund_amount, status, execution_status
            FROM refund_approvals
            WHERE approval_id = ?
        """, (approval_id,)).fetchone()

        if not row:
            return {"status": "rejected", "message": "Invalid approval ID."}

        registered_order, registered_amount, status, execution_status = row

        if registered_order != order_id:
            return {"status": "rejected", "message": "Approval does not match this order."}

        if abs(float(registered_amount) - float(refund_amount)) > 0.01:
            return {"status": "rejected", "message": "Refund amount mismatch."}

        if status != "approved":
            return {"status": "rejected", "message": "Human approval is not granted."}

        if execution_status != "pending":
            return {"status": "rejected", "message": "Refund already processed."}

        cursor = conn.execute("""
            UPDATE refund_approvals
            SET execution_status = 'executed',
                executed_at = ?
            WHERE approval_id = ?
              AND status = 'approved'
              AND execution_status = 'pending'
        """, (
            datetime.now(timezone.utc).isoformat(),
            approval_id
        ))

        if cursor.rowcount != 1:
            return {"status": "rejected", "message": "Refund already processed."}

        return {"status": "approved_for_execution"}



if __name__ == "__main__":
    initialize_db()
