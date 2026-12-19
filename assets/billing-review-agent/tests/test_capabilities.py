"""Unit tests for the two core agent capabilities:
  - get_customer_billing_information
  - get_contract_information

These are built-in Python tools that run without any external system connectivity.
"""
import json
import sys
from pathlib import Path

import pytest

app_path = str(Path(__file__).parent.parent / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)

from tools.billing import get_customer_billing_information_tool
from tools.contract import get_contract_information_tool


# ---------------------------------------------------------------------------
# get_customer_billing_information
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_billing_returns_invoices_for_known_customer():
    tool = get_customer_billing_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    assert data["customer_id"] == "CUST-10001"
    assert data["customer_name"] == "Acme Corp"
    assert len(data["invoices"]) == 3


@pytest.mark.asyncio
async def test_billing_invoice_has_required_fields():
    tool = get_customer_billing_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    invoice = data["invoices"][0]
    for field in ("invoice_number", "invoice_date", "due_date", "amount", "currency",
                  "payment_terms_applied", "net_due_days_applied", "status"):
        assert field in invoice, f"Missing field: {field}"


@pytest.mark.asyncio
async def test_billing_includes_payment_dates():
    tool = get_customer_billing_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    paid = [i for i in data["invoices"] if i["status"] == "Paid"]
    assert len(paid) >= 1
    for inv in paid:
        assert inv["payment_date"] is not None
        assert inv["days_to_pay"] is not None


@pytest.mark.asyncio
async def test_billing_overdue_invoice_has_no_payment_date():
    tool = get_customer_billing_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    overdue = [i for i in data["invoices"] if i["status"] == "Overdue"]
    assert len(overdue) == 1
    assert overdue[0]["payment_date"] is None


@pytest.mark.asyncio
async def test_billing_returns_empty_invoices_for_customer_with_no_history():
    tool = get_customer_billing_information_tool()
    result = await tool.coroutine(customer_id="CUST-10003")
    data = json.loads(result)
    assert data["customer_id"] == "CUST-10003"
    assert data["invoices"] == []


@pytest.mark.asyncio
async def test_billing_returns_error_for_unknown_customer():
    tool = get_customer_billing_information_tool()
    result = await tool.coroutine(customer_id="CUST-99999")
    data = json.loads(result)
    assert "error" in data
    assert "CUST-99999" in data["error"]


@pytest.mark.asyncio
async def test_billing_customer_id_is_case_insensitive():
    tool = get_customer_billing_information_tool()
    result_upper = await tool.coroutine(customer_id="CUST-10001")
    result_lower = await tool.coroutine(customer_id="cust-10001")
    assert json.loads(result_upper)["customer_id"] == json.loads(result_lower)["customer_id"]


# ---------------------------------------------------------------------------
# get_contract_information
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_contract_returns_data_for_known_customer():
    tool = get_contract_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    assert data["customer_id"] == "CUST-10001"
    assert data["contract_number"] == "CON-2023-0188"
    assert data["contract_status"] == "Active"


@pytest.mark.asyncio
async def test_contract_has_required_payment_terms_fields():
    tool = get_contract_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    terms = data["payment_terms"]
    for field in ("code", "description", "net_due_days"):
        assert field in terms, f"Missing payment_terms field: {field}"


@pytest.mark.asyncio
async def test_contract_net30_for_cust10001():
    tool = get_contract_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    assert data["payment_terms"]["net_due_days"] == 30
    assert "30" in data["payment_terms"]["code"]


@pytest.mark.asyncio
async def test_contract_net45_with_discount_for_cust10003():
    tool = get_contract_information_tool()
    result = await tool.coroutine(customer_id="CUST-10003")
    data = json.loads(result)
    assert data["payment_terms"]["net_due_days"] == 45
    assert data["payment_terms"]["early_payment_discount_days"] == 10
    assert data["payment_terms"]["early_payment_discount_percent"] == 2.0


@pytest.mark.asyncio
async def test_contract_returns_error_for_unknown_customer():
    tool = get_contract_information_tool()
    result = await tool.coroutine(customer_id="CUST-99999")
    data = json.loads(result)
    assert "error" in data
    assert "CUST-99999" in data["error"]


@pytest.mark.asyncio
async def test_contract_customer_id_is_case_insensitive():
    tool = get_contract_information_tool()
    result_upper = await tool.coroutine(customer_id="CUST-10002")
    result_lower = await tool.coroutine(customer_id="cust-10002")
    assert json.loads(result_upper)["contract_number"] == json.loads(result_lower)["contract_number"]


@pytest.mark.asyncio
async def test_contract_has_credit_limit():
    tool = get_contract_information_tool()
    result = await tool.coroutine(customer_id="CUST-10001")
    data = json.loads(result)
    assert "credit_limit" in data
    assert data["credit_limit"] > 0
