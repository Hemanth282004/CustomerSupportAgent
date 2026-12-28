from src.refund_runner import run_refund

run_refund(
    order_id="ORD1001",
    thread_id="refund-CUST001-ORD1001",
    action="resume"
)