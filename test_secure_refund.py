from src.refund_workflow import start_refund_workflow

order_id = "ORD1002"
thread_id = "refund-CUST002-ORD1002-security"

result = start_refund_workflow(order_id, thread_id)

print("\n========== SECURITY INTEGRATION TEST ==========")
print("Response:", result["response"])
print("Approval ID:", result.get("approval_id"))
print("Thread ID:", result.get("graph_thread_id"))