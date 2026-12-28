
import sys

from langgraph.types import Command
from src.approval_handler import check_approval_reply
from src.refund_workflow import create_refund_graph, start_refund_workflow

def run_refund(order_id, thread_id, action="start"):

    graph, connection = create_refund_graph()

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:

        if action == "start":
            snapshot = graph.get_state(config)

            if snapshot.values:
                print("A workflow already exists for this thread ID.")
                print("Thread ID:", thread_id)
                print("Current state:", snapshot.values)
                print("Use resume or choose a new thread ID.")
                return

            initial_state = {
                "order_id": order_id,
                "graph_thread_id": thread_id
            }

            result = graph.invoke(initial_state, config)

            print("\nWorkflow execution result:")
            print(result)

            # Check whether LangGraph paused
            snapshot = graph.get_state(config)

            if snapshot.interrupts:

                state = snapshot.values

                print("\nWorkflow paused for human approval.")
                print("Approval ID:", state.get("approval_id"))
                print("Order ID:", state.get("order_id"))

                return {
                    "status": "pending_approval",
                    "approval_id": state.get("approval_id"),
                    "order_id": state.get("order_id"),
                    "thread_id": thread_id
                }

        elif action == "resume":

            snapshot = graph.get_state(config)
            state = snapshot.values

            if not state:
                print("No existing workflow found.")
                return

            approval_id = state.get("approval_id")

            if not approval_id:
                print("Approval ID missing from workflow state.")
                return

            approval = check_approval_reply(approval_id)

            print("\nGmail approval status:")
            print(approval)

            if approval["status"] not in ("approved", "rejected"):
                print("Workflow remains paused.")
                return

            result = graph.invoke(
                Command(resume=approval["status"]),
                config
            )

            print("\nResumed workflow result:")
            print(result)

        else:
            print("Invalid action. Use start or resume.")

    finally:
        connection.close()


if __name__ == "__main__":

    if len(sys.argv) < 3:
        print("Usage:")
        print("python -m src.refund_runner start ORD1001")
        print("python -m src.refund_runner resume ORD1001")
        sys.exit(1)

    action = sys.argv[1]
    order_id = sys.argv[2]

    thread_id = "refund-CUST002-ORD1002-security"

    run_refund(order_id, thread_id, action)
