# Barton Industrial Supply — Customer Billing Review Agent

A read-only conversational AI agent that enables billing specialists to compare a customer's actual billing and payment behavior against their contracted payment terms, identify mismatches, and obtain a justified recommendation in one place.

## Business challenge

Billing specialists at Barton Industrial Supply must manually cross-reference two separate systems — the billing module for invoices and payment history, and the contract management system for agreed payment terms — to identify when a customer is not paying in line with their contract. This process takes 15–20 minutes per account, and 15–20% of minor deviations (e.g., paying Net 45 instead of contracted Net 30) go unnoticed until a larger issue arises. The agent consolidates both data sources into a single conversational interface, surfaces all active contract deviations, and produces a Customer Billing Review Summary with a justified recommendation.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Customer billing review time per account | 15–20 min | < 5 min (75% reduction) | 90 days | Customer Billing Review | user |
| Contract deviation catch rate | ~80% (15–20% go unnoticed) | 100% of active deviations surfaced | 90 days | Contract Payment Term Compliance | user |

## Key Milestones

1. **Request Received** — Agent receives and validates the billing specialist's customer review request.
2. **Billing Information Retrieved** — Agent retrieves customer billing data using the Customer Billing Information capability.
3. **Contract Information Retrieved** — Agent retrieves customer contract terms using the Contract Information capability.
4. **Comparison Performed** — Agent identifies relevant differences between actual payment behavior and contracted terms.
5. **Customer Billing Review Summary Generated** — Agent produces a consolidated summary with a justified recommendation.

## Business Architecture (RBA)

### End-to-End Process

Finance → Invoice to Cash (generic)

### Process Hierarchy

```
Finance (E2E)
└── Invoice to Cash (generic)
    └── Process accounts receivables and collect payment (BPS-366)
        └── Process accounts receivable (AR)
```

### Summary

The billing review challenge maps directly to the Invoice to Cash E2E process under Finance, specifically the Process Accounts Receivables and Collect Payment sub-process (BPS-366), which covers review of open items, payment behavior analysis, and contract compliance checks.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|------------------------|------------------------|------------|-------------------|--------------------|--------------------|---------------------|------|---------------------|
| Retrieve customer billing data (invoices, payment history) | SAP S/4HANA — Billing Document | `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1` | — | — | — | — | No | Covered via Customer Billing Information capability; read-only |
| Retrieve customer contract payment terms | SAP S/4HANA — Contract Account | `sap.s4:apiResource:CONTRACTACCOUNT_0001:v1` | — | — | — | — | No | Covered via Contract Information capability; read-only |
| Compare billing behavior vs. contract terms | Custom agent logic | — | — | — | — | — | Yes | No standard SAP tool; agent performs comparison and surfaces deviations |
| Generate Customer Billing Review Summary | Custom agent logic | — | — | — | — | — | Yes | Agent produces consolidated summary with justified recommendation |
| Decline out-of-scope requests (write/action) | Agent guardrails | — | — | — | — | — | No | Agent is strictly read-only; write operations, credit actions, collections are explicitly declined |

### Key findings

- SAP S/4HANA provides the necessary APIs for both billing data and contract terms; no MCP servers exist for these APIs — the agent will use the provided Customer Billing Information and Contract Information capabilities directly.
- No MCP servers are available in the landscape; capabilities will be integrated as agent tools.
- The agent must handle three request types: billing-only, contract-only, and full customer review (both capabilities).
- All write operations, credit adjustments, payment arrangement changes, and collections actions are explicitly out of scope and must be declined.
- The agent will be tested in Preview using generated mock data, so no live SAP connectivity is required during development.
- No external workflow invocations (n8n webhooks) are needed; the agent operates fully within its conversational scope.

## Recommendations

### Read-Only Conversational Billing Review Agent

#### Executive Summary

AI agent giving billing specialists instant contract vs. payment mismatch visibility.

#### Recommended Solution

A Python-based AI agent (A2A protocol) deployed on SAP BTP. The agent exposes two read-only capabilities — **Customer Billing Information** (retrieves invoices and payment history) and **Contract Information** (retrieves contracted payment terms). For billing-only or contract-only requests, the agent uses the respective single capability. For a full customer review, it uses both, compares the results, and produces a Customer Billing Review Summary with a justified recommendation. All out-of-scope requests (modifications, write operations, collections actions) are clearly declined. The agent will be validated in Preview mode using generated mock data.

#### Recommended solution category

AI Agent

#### Intent fit
95%
