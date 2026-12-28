from src.refund_workflow import start_refund_workflow

result = start_refund_workflow(
    order_id="ORD1001",
    thread_id="refund-CUST001-ORD1001"
)

print(result)