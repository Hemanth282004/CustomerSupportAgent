
import pytest

from mcp_server.order_server import (
    lookup_order,
    check_refund_eligibility,
    execute_refund
)


def test_lookup_order():
    result = lookup_order("ORD1001")

    assert result["order_id"] == "ORD1001"
    assert result["status"] == "Shipped"


def test_check_refund_eligibility():
    result = check_refund_eligibility("ORD1001")

    assert result["eligible"] is True
    assert result["amount"] == 55000


def test_refund_requires_approval():
    result = execute_refund("ORD1001", False)

    assert result["status"] == "rejected"
