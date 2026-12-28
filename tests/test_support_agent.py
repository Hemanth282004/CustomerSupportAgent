from types import SimpleNamespace
from src import support_agent


def test_support_agent_returns_response(monkeypatch):

    # Arrange: provide a fake LLM response
    fake_result = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Hello! How can I help you?"
                )
            )
        ]
    )

    # Replace the real API call with our fake response
    monkeypatch.setattr(
        support_agent,
        "completion",
        lambda **kwargs: fake_result
    )

    # Act: execute the agent
    result = support_agent.support_graph.invoke({
        "customer_message": "Hello"
    })

    # Assert: verify the response
    assert result["response"] == "Hello! How can I help you?"
    assert result["response"] != ""