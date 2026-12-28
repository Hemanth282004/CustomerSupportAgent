
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# Keep the database location independent of the working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "customer_memory.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_memory_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customer_memory (
                customer_id TEXT NOT NULL,
                memory_key TEXT NOT NULL,
                memory_value TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (customer_id, memory_key)
            )
        """)


def save_memory(customer_id: str, memory_key: str, memory_value: str):
    if not all([customer_id, memory_key, memory_value]):
        raise ValueError("Customer ID, memory key and value are required.")

    updated_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO customer_memory (
                customer_id, memory_key, memory_value, updated_at
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(customer_id, memory_key)
            DO UPDATE SET
                memory_value = excluded.memory_value,
                updated_at = excluded.updated_at
        """, (customer_id, memory_key, memory_value, updated_at))


def get_customer_memory(customer_id: str) -> dict:
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT memory_key, memory_value
            FROM customer_memory
            WHERE customer_id = ?
        """, (customer_id,)).fetchall()

    return {key: value for key, value in rows}


def delete_customer_memory(customer_id: str):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM customer_memory
            WHERE customer_id = ?
        """, (customer_id,))


if __name__ == "__main__":
    initialize_memory_db()

    save_memory("CUST001", "preferred_language", "English")
    save_memory("CUST001", "communication_style", "Simple explanations")

    memory = get_customer_memory("CUST001")

    print("Customer memory:")
    print(memory)
