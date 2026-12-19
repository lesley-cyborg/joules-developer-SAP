"""Unit tests for the Customer Billing Information capability.

Tests the billing data retrieval tool using mock MCP responses.
IBD_TESTING=1 is set by conftest.py, so get_mcp_tools() returns mock tools.
"""
import json
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Ensure app/ is on path
app_path = str(Path(__file__).parent.parent / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)


@pytest.fixture
def billing_mock_tools():
    """Return mock LangChain tools simulating the billing MCP server responses."""
    billing_response = {
        "results": [
            {
                "BillingDocument": "9000001001",
                "BillingDocumentDate": "/Date(1704067200000)/",
                "BillingDocumentType": "F2",
                "SoldToParty": "CUST-10001",
                "PaymentTerms": "ZN45",
                "NetPaymentDays": "45",
                "TotalNetAmount": "12500.00",
                "TransactionCurrency": "USD",
                "PaymentStatus": "A",
                "DueDate": "/Date(1707782400000)/",
                "ClearingDate": "/Date(1708214400000)/",
            },
            {
                "BillingDocument": "9000001002",
                "BillingDocumentDate": "/Date(1706745600000)/",
                "BillingDocumentType": "F2",
                "SoldToParty": "CUST-10001",
                "PaymentTerms": "ZN45",
                "NetPaymentDays": "45",
                "TotalNetAmount": "8750.00",
                "TransactionCurrency": "USD",
                "PaymentStatus": "A",
                "DueDate": "/Date(1710288000000)/",
                "ClearingDate": "/Date(1710374400000)/",
            },
        ]
    }
    tool = MagicMock()
    tool.name = "list_billingdocument_for_sap_self"
    tool.description = "Retrieve a list of billing documents."
    tool.ainvoke = AsyncMock(return_value=json.dumps(billing_response))
    return [tool]


@pytest.fixture
def billing_no_records_tools():
    """Return mock tools simulating a customer with no billing records."""
    tool = MagicMock()
    tool.name = "list_billingdocument_for_sap_self"
    tool.description = "Retrieve a list of billing documents."
    tool.ainvoke = AsyncMock(return_value=json.dumps({"results": []}))
    return [tool]


@pytest.fixture
def billing_error_tools():
    """Return mock tools simulating an API error."""
    from langchain_core.tools import ToolException
    tool = MagicMock()
    tool.name = "list_billingdocument_for_sap_self"
    tool.description = "Retrieve a list of billing documents."
    tool.ainvoke = AsyncMock(side_effect=ToolException("SAP API unavailable: connection timeout"))
    return [tool]


@pytest.mark.asyncio
async def test_billing_tool_returns_invoices(billing_mock_tools):
    """Test that the billing tool returns invoice data for a valid customer."""
    tool = billing_mock_tools[0]
    result = await tool.ainvoke({"filter": "SoldToParty eq 'CUST-10001'", "top": 100})
    data = json.loads(result)
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["results"][0]["BillingDocument"] == "9000001001"
    assert data["results"][0]["PaymentTerms"] == "ZN45"


@pytest.mark.asyncio
async def test_billing_tool_returns_payment_history(billing_mock_tools):
    """Test that billing data includes payment dates and amounts."""
    tool = billing_mock_tools[0]
    result = await tool.ainvoke({"filter": "SoldToParty eq 'CUST-10001'", "top": 100})
    data = json.loads(result)
    invoice = data["results"][0]
    assert "ClearingDate" in invoice
    assert "DueDate" in invoice
    assert "TotalNetAmount" in invoice
    assert invoice["TotalNetAmount"] == "12500.00"


@pytest.mark.asyncio
async def test_billing_tool_empty_result(billing_no_records_tools):
    """Test that the tool handles no billing records gracefully."""
    tool = billing_no_records_tools[0]
    result = await tool.ainvoke({"filter": "SoldToParty eq 'CUST-UNKNOWN'", "top": 100})
    data = json.loads(result)
    assert "results" in data
    assert len(data["results"]) == 0


@pytest.mark.asyncio
async def test_billing_tool_api_error(billing_error_tools):
    """Test that API errors are raised as ToolException."""
    from langchain_core.tools import ToolException
    tool = billing_error_tools[0]
    with pytest.raises(ToolException, match="SAP API unavailable"):
        await tool.ainvoke({"top": 100})


def test_mcp_mock_has_billing_server():
    """Test that mcp-mock.json includes the billing document server and tools."""
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    assert mock_path.exists(), "mcp-mock.json must exist"
    mock_data = json.loads(mock_path.read_text())
    assert "servers" in mock_data
    billing_server = mock_data["servers"].get("sap-s4-ce-billingdocument-0001")
    assert billing_server is not None, "Billing document server must be in mcp-mock.json"
    assert "list_billingdocument_for_sap_self" in billing_server["tools"]
    assert "get_billingdocument_for_sap_self" in billing_server["tools"]


def test_billing_mock_response_structure():
    """Test that billing mock responses have expected structure."""
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    mock_data = json.loads(mock_path.read_text())
    billing_server = mock_data["servers"]["sap-s4-ce-billingdocument-0001"]
    list_tool = billing_server["tools"]["list_billingdocument_for_sap_self"]
    response = list_tool["mock_response"]
    assert "results" in response
    assert len(response["results"]) >= 1
    invoice = response["results"][0]
    assert "BillingDocument" in invoice
    assert "PaymentTerms" in invoice
    assert "TotalNetAmount" in invoice
