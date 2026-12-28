from src.approval_store import consume_approved_refund, get_approval

approval_id = "APR-530043988E1A"

result = consume_approved_refund(
    approval_id=approval_id,
    order_id="ORD1001",
    refund_amount=55000
)

print("Consume result:", result)
print("Updated record:", get_approval(approval_id))