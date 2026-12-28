import sqlite3

conn = sqlite3.connect("customer_memory.db")

conn.execute("""s
    DELETE FROM customer_memory
    WHERE customer_id = ?
    AND memory_key = ?
""", ("CUST001", "communication_preference"))

conn.commit()
conn.close()

print("Duplicate memory removed successfully.")