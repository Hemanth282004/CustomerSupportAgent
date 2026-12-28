from src.support_agent import support_graph

messages = [
    "",
    "   ",
    "What is your return policy?",
    "A" * 2001
]

for message in messages:
    result = support_graph.invoke({
        "customer_id": "CUST001",
        "customer_message": message
    })

    print("\nInput:", repr(message[:50]))
    print("Response:", result.get("response"))
    print("Input valid:", result.get("input_valid"))