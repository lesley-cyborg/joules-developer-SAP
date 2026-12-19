"""Contract Information capability.

Retrieves contracted payment terms for a given customer ID.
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

_MOCK_CONTRACTS: dict[str, dict[str, Any]] = {
    "CUST-10001": {
        "customer_id": "CUST-10001",
        "customer_name": "Acme Corp",
        "contract_number": "CON-2023-0188",
        "contract_status": "Active",
        "effective_date": "2023-01-01",
        "payment_terms": {
            "code": "Net 30",
            "description": "Payment due within 30 days of invoice date",
            "net_due_days": 30,
            "early_payment_discount_days": None,
            "early_payment_discount_percent": None,
        },
        "credit_limit": 50000.00,
        "currency": "USD",
    },
    "CUST-10002": {
        "customer_id": "CUST-10002",
        "customer_name": "BrightTech Industries",
        "contract_number": "CON-2022-0075",
        "contract_status": "Active",
        "effective_date": "2022-06-15",
        "payment_terms": {
            "code": "Net 30",
            "description": "Payment due within 30 days of invoice date",
            "net_due_days": 30,
            "early_payment_discount_days": None,
            "early_payment_discount_percent": None,
        },
        "credit_limit": 25000.00,
        "currency": "USD",
    },
    "CUST-10003": {
        "customer_id": "CUST-10003",
        "customer_name": "Summit Logistics",
        "contract_number": "CON-2024-0211",
        "contract_status": "Active",
        "effective_date": "2024-03-01",
        "payment_terms": {
            "code": "Net 45",
            "description": "Payment due within 45 days of invoice date",
            "net_due_days": 45,
            "early_payment_discount_days": 10,
            "early_payment_discount_percent": 2.0,
        },
        "credit_limit": 30000.00,
        "currency": "USD",
    },
}


class _ContractInput(BaseModel):
    customer_id: str = Field(
        description="The customer identifier to retrieve contract information for (e.g. CUST-10001)."
    )


async def _get_contract_information(customer_id: str) -> str:
    cid = customer_id.strip().upper()
    data = _MOCK_CONTRACTS.get(cid)
    if data is None:
        return json.dumps({
            "error": (
                f"No contract found for customer '{customer_id}'. "
                "Please verify the customer ID and try again."
            ),
            "customer_id": customer_id,
        })
    logger.info(
        "get_contract_information: returning contract %s for %s",
        data["contract_number"],
        cid,
    )
    return json.dumps(data)


def get_contract_information_tool() -> StructuredTool:
    return StructuredTool(
        name="get_contract_information",
        description=(
            "Retrieve the contracted payment terms and credit information for a customer. "
            "Returns the contract number, status, effective date, payment term code, "
            "net due days, any early payment discount terms, and credit limit. "
            "Use this to understand what payment terms a customer is contractually obligated to follow."
        ),
        args_schema=_ContractInput,
        coroutine=_get_contract_information,
        handle_tool_error=True,
    )
