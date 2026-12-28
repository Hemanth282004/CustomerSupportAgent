from src.support_agent import support_graph
from src.customer_memory import get_customer_memory

questions = [
    "I prefer email communication.",
    "Actually, I prefer phone calls instead.",
    "I prefer carrier pigeon communication."
]

for question in questions:
    result = support_graph.invoke({
        "customer_id": "CUST001",
        "customer_message": question
    })

    print("\nCustomer:", question)
    print("Agent:", result.get("response"))
    print("Memory:", get_customer_memory("CUST001"))