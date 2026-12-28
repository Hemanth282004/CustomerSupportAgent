from src.support_agent import support_graph

result = support_graph.invoke({
    "customer_id": "CUST001",
    "customer_message": "I want a refund for ORD1001"
})

print("\n========== REFUND TEST RESULT ==========")
print("Agent response:", result["response"])
print("Order ID:", result.get("order_id"))
print("Approval ID:", result.get("approval_id"))
print("Thread ID:", result.get("graph_thread_id"))