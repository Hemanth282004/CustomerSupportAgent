from src.approval_store import (
    initialize_db,
    consume_approved_refund,
    save_approval,
    record_decision
)

initialize_db()

# Test with a fresh approval ID
approval_id = "APR-SECURITY-TEST-001"

save_approval(
    approval_id=approval_id,
    order_id="ORD1001",
    refund_amount=55000,
    gmail_message_id="MSG-TEST-001",
    gmail_thread_id="THREAD-TEST-001"
)

# Test 1: Pending approval
print("\nTEST 1 - Pending approval")
print(consume_approved_refund(approval_id, "ORD1001", 55000))

# Approve the test request
record_decision(
    approval_id,
    "approved",
    "test@example.com",
    "REPLY-TEST-001"
)

# Test 2: Approved request
print("\nTEST 2 - Approved request")
print(consume_approved_refund(approval_id, "ORD1001", 55000))

# Test 3: Duplicate execution
print("\nTEST 3 - Duplicate execution")
print(consume_approved_refund(approval_id, "ORD1001", 55000))

# Test 4: Wrong order
print("\nTEST 4 - Wrong order")
print(consume_approved_refund(approval_id, "ORD1002", 55000))