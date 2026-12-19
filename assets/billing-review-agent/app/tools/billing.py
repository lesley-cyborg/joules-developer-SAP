"""Customer Billing Information capability.

Retrieves invoice and payment history for a given customer ID.
In production this will delegate to SAP S/4HANA via the Agent Gateway;
for now it uses rich deterministic mock data so the agent can be fully
exercised without any SAP connectivity.
"""
from __future__ import annotations

import json
import logging
from typing import Any

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

_MOCK_BILLING: dict[str, dict[str, Any]] = {
    "CUST-10001": {
        "customer_id": "CUST-10001",
        "customer_name": "Acme Corp",
        "invoices": [
            {
                "invoice_number": "INV-2024-0042",
                "invoice_date": "2024-10-15",
                "due_date": "2024-11-14",
                "payment_date": "2024-11-29",
                "amount": 12500.00,
                "currency": "USD",
                "payment_terms_applied": "Net 30",
                "net_due_days_applied": 30,
                "days_to_pay": 45,
                "status": "Paid",
            },
            {
                "invoice_number": "INV-2024-0051",
                "invoice_date": "2024-11-01",
                "due_date": "2024-12-01",
                "payment_date": "2024-12-18",
                "amount": 8750.00,
                "currency": "USD",
                "payment_terms_applied": "Net 30",
                "net_due_days_applied": 30,
                "days_to_pay": 47,
                "status": "Paid",
            },
            {
                "invoice_number": "INV-2024-0067",
                "invoice_date": "2024-12-01",
                "due_date": "2024-12-31",
                "payment_date": None,
                "amount": 15200.00,
                "currency": "USD",
                "payment_terms_applied": "Net 30",
                "net_due_days_applied": 30,
                "days_to_pay": None,
                "status": "Overdue",
            },
        ],
    },
    "CUST-10002": {
        "customer_id": "CUST-10002",
        "customer_name": "BrightTech Industries",
        "invoices": [
            {
                "invoice_number": "INV-2024-0033",
                "invoice_date": "2024-09-10",
                "due_date": "2024-10-10",
                "payment_date": "2024-10-08",
                "amount": 6300.00,
                "currency": "USD",
                "payment_terms_applied": "Net 30",
                "net_due_days_applied": 30,
                "days_to_pay": 28,
                "status": "Paid",
            },
            {
                "invoice_number": "INV-2024-0048",
                "invoice_date": "2024-10-20",
                "due_date": "2024-11-19",
                "payment_date": "2024-11-17",
                "amount": 4200.00,
                "currency": "USD",
                "payment_terms_applied": "Net 30",
                "net_due_days_applied": 30,
                "days_to_pay": 28,
                "status": "Paid",
            },
        ],
    },
    "CUST-10003": {
        "customer_id": "CUST-10003",
        "customer_name": "Summit Logistics",
        "invoices": [],
    },
}


class _BillingInput(BaseModel):
    customer_id: str = Field(
        description="The customer identifier to retrieve billing information for (e.g. CUST-10001)."
    )


async def _get_customer_billing_information(customer_id: str) -> str:
    cid = customer_id.strip().upper()
    data = _MOCK_BILLING.get(cid)
    if data is None:
        return json.dumps({
            "error": (
                f"No billing records found for customer '{customer_id}'. "
                "Please verify the customer ID and try again."
            ),
            "customer_id": customer_id,
        })
    logger.info(
        "get_customer_billing_information: returning %d invoice(s) for %s",
        len(data["invoices"]),
        cid,
    )
    return json.dumps(data)


def get_customer_billing_information_tool() -> StructuredTool:
    return StructuredTool(
        name="get_customer_billing_information",
        description=(
            "Retrieve invoice and payment history for a customer. "
            "Returns a list of invoices with invoice date, due date, payment date, "
            "amount, currency, payment terms applied, and payment status. "
            "Use this to understand a customer's actual billing and payment behaviour."
        ),
        args_schema=_BillingInput,
        coroutine=_get_customer_billing_information,
        handle_tool_error=True,
    )
