from mcp.server.mcpserver import MCPServer

from src.approval_store import (
    initialize_db,
    consume_approved_refund
)

server = MCPServer("CustomerSupportTools")

initialize_db()

ORDERS = {
    "ORD1001": {
        "order_id": "ORD1001",
        "customer_id": "CUST001",
        "product": "Laptop",
        "status": "Shipped",
        "amount": 55000,
        "return_eligible": True
    },
    "ORD1002": {
        "order_id": "ORD1002",
        "customer_id": "CUST002",
        "product": "Headphones",
        "status": "Delivered",
        "amount": 2500,
        "return_eligible": True
    }
}


@server.tool()
def lookup_order(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    return order if order else {"error": "Order not found"}


@server.tool()
def check_refund_eligibility(order_id: str) -> dict:
    order = ORDERS.get(order_id)

    if not order:
        return {"error": "Order not found"}

    return {
        "order_id": order_id,
        "eligible": order["return_eligible"],
        "amount": order["amount"]
    }


@server.tool()
def execute_refund(
    order_id: str,
    approval_id: str
) -> dict:
    """Execute refund only after validating the registered human approval."""

    order = ORDERS.get(order_id)

    if not order:
        return {"status": "rejected", "message": "Order not found."}

    if not order["return_eligible"]:
        return {"status": "rejected", "message": "Order is not refund eligible."}

    validation = consume_approved_refund(
        approval_id=approval_id,
        order_id=order_id,
        refund_amount=order["amount"]
    )

    if validation["status"] != "approved_for_execution":
        return validation

    # Simulated refund execution
    return {
        "status": "success",
        "order_id": order_id,
        "refund_amount": order["amount"],
        "approval_id": approval_id
    }


if __name__ == "__main__":
    server.run()