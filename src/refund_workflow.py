
import json
import sys

from typing import TypedDict
import uuid
import sqlite3

from src.approval_email import send_approval_email
from src.approval_handler import check_approval_reply

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver
from src.order_tools import run_mcp_tool
from src.approval_store import get_pending_approval

# Define refund workflow state
class RefundState(TypedDict, total=False):
    order_id: str
    graph_thread_id: str
    eligibility: dict
    approval: str
    approval_id: str
    gmail_message_id: str
    gmail_thread_id: str
    response: str


# Step 1: Check refund eligibility
def check_eligibility(state: RefundState) -> dict:

    result = run_mcp_tool(
        "check_refund_eligibility",
        {"order_id": state["order_id"]}
    )

    eligibility = json.loads(result.content[0].text)

    return {"eligibility": eligibility}

def route_eligibility(state: RefundState) -> str:

    if state["eligibility"].get("eligible", False):
        return "eligible"

    return "not_eligible"

def refund_not_eligible(state: RefundState) -> dict:
    return {
        "response": "Sorry, this order is not eligible for a refund."
    }

# Step 2: Send Gmail approval request
def send_approval_request(state: RefundState) -> dict:

    print("\n========== SEND APPROVAL NODE ==========")
    print("Incoming state:", state)

    email_result = send_approval_email(
        order_id=state["order_id"],
        refund_amount=state["eligibility"]["amount"],
        graph_thread_id=state.get("graph_thread_id")
    )

    print("Email result:", email_result)

    update = {
        "approval_id": email_result["approval_id"],
        "gmail_message_id": email_result["message_id"],
        "gmail_thread_id": email_result["thread_id"]
    }

    print("Returning:", update)
    print("NODE RETURN VALUE:", update)
    print("RETURN VALUE TYPE:", type(update))
    return update

# Step 3: Pause workflow for human approval
def request_approval(state: RefundState) -> dict:
    print("\n=== REQUEST APPROVAL NODE ===")
    print("Received state:", state)
    print("Available keys:", list(state.keys()))

    eligibility = state["eligibility"]

    if not eligibility.get("eligible", False):
        return {
            "approval": "rejected",
            "response": "This order is not eligible for a refund."
        }

    approval_id = state.get("approval_id")

    if not approval_id:
        raise ValueError(
            f"Approval ID missing. Available keys: {list(state.keys())}"
        )

    decision = interrupt({
        "message": "Human approval required.",
        "approval_id": approval_id,
        "order_id": state["order_id"],
        "refund_amount": eligibility["amount"]
    })

    return {"approval": decision}


# Step 3: Execute refund after approval
def execute_refund(state: RefundState) -> dict:

    approval_id = state.get("approval_id")

    if state.get("approval") != "approved" or not approval_id:
        return {
            "response": "Refund rejected. Valid human approval is required."
        }

    result = run_mcp_tool(
        "execute_refund",
        {
            "order_id": state["order_id"],
            "approval_id": approval_id
        }
    )

    # Debug: inspect raw MCP response
    print("\nDEBUG - Raw MCP response:", result)

    refund_result = json.loads(result.content[0].text)

    print("\nDEBUG - Parsed refund result:", refund_result)

    if refund_result.get("status") != "success":
        return {
            "response": str(refund_result)
        }

    return {
        "response": str(refund_result)
    }

# Build refund graph
builder = StateGraph(RefundState)

builder.add_node("check_eligibility", check_eligibility)
builder.add_node("send_approval_request", send_approval_request)
builder.add_node("request_approval", request_approval)
builder.add_node("execute_refund", execute_refund)
builder.add_node("refund_not_eligible", refund_not_eligible)
builder.add_edge(START, "check_eligibility")

builder.add_conditional_edges(
    "check_eligibility",
    route_eligibility,
    {
        "eligible": "send_approval_request",
        "not_eligible": "refund_not_eligible"
    }
)

builder.add_edge(
    "send_approval_request",
    "request_approval"
)

builder.add_edge(
    "request_approval",
    "execute_refund"
)

builder.add_edge("execute_refund", END)


# Compile graph with SQLite persistence
def create_refund_graph():

    connection = sqlite3.connect(
        "refund_checkpoints.db",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(connection)
    checkpointer.setup()

    graph = builder.compile(
        checkpointer=checkpointer
    )

    return graph, connection

def start_refund_workflow(order_id: str, thread_id: str) -> dict:

    # Check whether this order already has a pending approval
    existing = get_pending_approval(order_id)

    if existing:
        return {
            "status": "pending_approval",
            "approval_id": existing["approval_id"],
            "order_id": existing["order_id"],
            "graph_thread_id": existing["graph_thread_id"],
            "response": "A refund approval request is already pending."
        }

    graph, connection = create_refund_graph()

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        # Check whether this refund workflow already exists
        snapshot = graph.get_state(config)

        if snapshot.values:
            state = snapshot.values

            if snapshot.interrupts:
                return {
                    "response": (
                        f"Your refund request for {order_id} is "
                        "already awaiting human approval."
                    ),
                    "approval_id": state.get("approval_id"),
                    "graph_thread_id": thread_id
                }

            return {
                "response": state.get("response")
                    or "A refund workflow already exists for this order.",
                "approval_id": state.get("approval_id"),
                "graph_thread_id": thread_id
            }

        # Start a new refund workflow
        graph.invoke(
            {
                "order_id": order_id,
                "graph_thread_id": thread_id
            },
            config
        )

        # Inspect the workflow after execution
        snapshot = graph.get_state(config)
        state = snapshot.values

        if snapshot.interrupts:
            return {
                "response": (
                    f"Your refund request for {order_id} has been "
                    "submitted for human approval. "
                    "The refund will not be processed until approval."
                ),
                "approval_id": state.get("approval_id"),
                "graph_thread_id": thread_id
            }

        if state.get("eligibility", {}).get("eligible") is False:
            response = "Sorry, this order is not eligible for a refund."
        else:
            response = state.get("response", "Refund workflow completed.")

        return {
            "response": response,
            "approval_id": state.get("approval_id"),
            "graph_thread_id": thread_id
        }

    finally:
        connection.close()


if __name__ == "__main__":

    eligible_state = {
        "eligibility": {"eligible": True}
    }

    rejected_state = {
        "eligibility": {"eligible": False}
    }

    print("Eligible route:", route_eligibility(eligible_state))
    print("Rejected route:", route_eligibility(rejected_state))