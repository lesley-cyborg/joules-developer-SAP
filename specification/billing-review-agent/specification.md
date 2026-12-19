# Specification: billing-review-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [ ] Read the project input (`product-requirements-document.md` and `intent.md`)
- [ ] Bootstrap agent code in `assets/billing-review-agent/` using instructions from the sap-agent-bootstrap reference. (invoke from inside `assets/billing-review-agent/`, use copy commands — do NOT create files manually)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

> **Before proceeding**, read [guidelines-agent-skills.md](../guidelines-agent-skills.md).

The billing review agent requires a runtime skill to hold its domain-specific review workflow instructions (multi-step comparison logic, deviation classification rules, and summary generation template). This keeps the system prompt lean.

- [ ] Create `assets/billing-review-agent/app/skills/billing-review/SKILL.md` with:
  - YAML frontmatter: `name: billing-review`, `description: Step-by-step instructions for performing a customer billing review — retrieving billing data, retrieving contract terms, comparing payment behaviour, classifying deviations, and generating the Customer Billing Review Summary.`, `allowed-tools: [get_customer_billing_information, get_contract_information]`
  - Body: Step-by-step instructions for the three request modes (billing-only, contract-only, full review), deviation classification rules (e.g., payment term mismatch: actual Net 45 vs. contracted Net 30), and Customer Billing Review Summary output template with justified recommendation.

---

## Project-Specific Tasks

### Agent Identity & System Prompt

- [ ] In `assets/billing-review-agent/app/agent.py`, set the agent name to `Customer Billing Review Agent` and the agent description to `Read-only conversational agent that compares customer billing behaviour against contracted payment terms and produces a justified Customer Billing Review Summary.`
- [ ] Configure the system prompt to:
  - Define the agent as strictly read-only; it may only retrieve and analyse data — never create, update, or delete any record
  - Instruct the agent to support three request modes: billing-only, contract-only, and full customer review
  - Instruct the agent to load the `billing-review` runtime skill via the `load()` tool at the start of every full review or when deviation analysis is requested
  - Instruct the agent to always ask for a customer identifier if one is not provided
  - Instruct the agent to decline any request involving write operations, credit adjustments, payment arrangement changes, collections actions, batch reviews, or customer notifications — with a clear explanation and direction to the appropriate channel
  - Instruct the agent to relay tool errors verbatim and offer to retry or proceed with partial data when one capability fails

### Request Mode Routing (R1, R2, R3)

- [ ] Implement intent detection so the agent correctly routes requests to one of three modes:
  - **billing-only**: invokes `get_customer_billing_information` only
  - **contract-only**: invokes `get_contract_information` only
  - **full review**: invokes both tools, then loads the `billing-review` skill, performs comparison, and generates the Customer Billing Review Summary
- [ ] Ensure the agent prompts the user for a customer identifier if not provided before invoking any tool
- [ ] Validate that billing-only requests do NOT trigger a contract data fetch, and contract-only requests do NOT trigger a billing data fetch

### Customer Billing Information Tool (R1, R2)

- [ ] Implement `get_customer_billing_information` as an MCP-backed tool (via the generated MCP server for `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1`)
- [ ] The tool accepts a `customer_id` parameter and returns invoice list with payment history (invoice number, invoice date, due date, payment date, amount, payment terms used)
- [ ] Tool is strictly read-only — no create, update, or delete operations
- [ ] Tool handles the case where no billing records exist for the customer and returns a clear empty-state message

### Contract Information Tool (R1, R3)

- [ ] Implement `get_contract_information` as an MCP-backed tool (via the generated MCP server for `sap.s4:apiResource:CONTRACTACCOUNT_0001:v1`)
- [ ] The tool accepts a `customer_id` parameter and returns contracted payment terms (payment term code, description, net due days, discount terms if any)
- [ ] Tool is strictly read-only — no create, update, or delete operations
- [ ] Tool handles the case where no contract exists for the customer and returns a clear empty-state message

### Deviation Comparison & Summary Generation (R4)

- [ ] Implement comparison logic (within the `billing-review` skill instructions) that:
  - Compares actual payment behaviour (from billing data) against contracted terms (from contract data)
  - Identifies all active deviations — e.g., invoices paid outside the contracted net due days, payment terms applied that differ from the contracted code
  - Produces a deviation list (empty list is valid — means no deviations found)
- [ ] Generate a Customer Billing Review Summary that includes:
  - Customer identifier
  - Summary of billing behaviour (invoice count, total outstanding, average days to pay)
  - Contracted payment terms
  - Full list of identified deviations with specific invoice references
  - A justified recommendation (e.g., "Customer is consistently paying Net 45 against a contracted Net 30 — recommend formal payment term review meeting")
  - A "no deviations found" statement when the deviation list is empty

### Out-of-Scope Request Handling (R5)

- [ ] Ensure the agent declines requests for: modifying billing records, adjusting credit limits, initiating collections, sending customer notifications, batch multi-customer reviews — with a polite and clear explanation that it is read-only
- [ ] Decline messages must direct the user to the appropriate alternative channel (e.g., "Please use the billing management system to adjust this record")
- [ ] Verify decline behaviour does not terminate the conversation — the agent remains available for valid requests after declining

### Error Handling & Guardrails

- [ ] If a customer identifier is not found in either system, the agent informs the user and requests clarification (does not silently return empty data)
- [ ] If one API call fails during a full review, the agent informs the user of the specific capability that failed and offers to proceed with the available data or retry
- [ ] Agent never fabricates, estimates, or invents billing or contract data

---

## MCP API Scope

```
MCP API: sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1
MCP tool scope: read-only
Resources in scope: BillingDocument, BillingDocumentItem, BillingDocumentItemPartner
API spec file: specification/billing-review-agent/api-specs/CE_BILLINGDOCUMENT_0001.edmx
```

```
MCP API: sap.s4:apiResource:CONTRACTACCOUNT_0001:v1
MCP tool scope: read-only
Resources in scope: ContractAccount, ContractAccountPaymentCondition
API spec file: specification/billing-review-agent/api-specs/CONTRACTACCOUNT_0001.edmx
```

---

## Business Instrumentation

- [ ] Instrument all five milestones from the PRD using structured logging (`[MILESTONE_ID].[achieved|missed]: [description]`) and OpenTelemetry custom spans. See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python-specific implementation.

  | Milestone | Log on achievement | Log on miss |
  |-----------|-------------------|-------------|
  | M1: Request Received | `M1.achieved: customer review request received and validated — customer_id={id}, request_type={type}` | `M1.missed: customer review request could not be validated — missing or invalid customer identifier or request type` |
  | M2: Billing Information Retrieved | `M2.achieved: billing information retrieved successfully — customer_id={id}, record_count={n}` | `M2.missed: billing information retrieval failed or skipped — customer_id={id}, reason={reason}` |
  | M3: Contract Information Retrieved | `M3.achieved: contract information retrieved successfully — customer_id={id}` | `M3.missed: contract information retrieval failed or skipped — customer_id={id}, reason={reason}` |
  | M4: Comparison Performed | `M4.achieved: comparison completed — customer_id={id}, deviation_count={n}` | `M4.missed: comparison could not be completed — customer_id={id}, reason={reason}` |
  | M5: Summary Generated | `M5.achieved: customer billing review summary generated and delivered — customer_id={id}` | `M5.missed: summary generation failed — customer_id={id}, reason={reason}` |

- [ ] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for complete MCP integration patterns.

- [ ] Verify `api-discovery-results.md` documents ORD IDs for both required APIs:
  - `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1` (Billing Document)
  - `sap.s4:apiResource:CONTRACTACCOUNT_0001:v1` (Contract Account)
- [ ] Invoke `mcp-translation-file` skill for each API spec file in `specification/billing-review-agent/api-specs/`:
  - `CE_BILLINGDOCUMENT_0001.edmx` → generate MCP translation file scoped to read-only billing document resources
  - `CONTRACTACCOUNT_0001.edmx` → generate MCP translation file scoped to read-only contract account resources
- [ ] Invoke `setup-solution` skill to create `solution.yaml` and register the generated MCP server assets alongside the agent asset
- [ ] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — see [guidelines-agent-python.md](../guidelines-agent-python.md) for the canonical pattern. NEVER import directly from `sap_cloud_sdk.agentgateway`. NEVER create direct HTTP clients for SAP APIs.
- [ ] Add MCP server dependencies to `asset.yaml` under `requires` — one entry per generated MCP server, using the exact ORD IDs from the generated assets
- [ ] Generate `mcp-mock.json` using the `mcp-mock-config` skill (required before tests can run)

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup and patterns.

- [ ] `conftest.py` only sets `IBD_TESTING=true`
- [ ] Write unit tests in `assets/billing-review-agent/tests/`:
  - `test_get_customer_billing_information.py` — tests the billing information tool with mock MCP responses including: valid customer with invoices, customer with no billing records, API error scenario
  - `test_get_contract_information.py` — tests the contract information tool with mock MCP responses including: valid customer with contract terms, customer with no contract, API error scenario
- [ ] Write one integration test `test_billing_review_flow.py` executing end-to-end agent flow:
  - Full review: billing + contract retrieval → comparison → summary with deviations
  - Billing-only request: only billing tool invoked
  - Contract-only request: only contract tool invoked
  - Out-of-scope request: agent declines without crashing
  - (all tests use mocked LLM responses and mocked MCP tools — offline)
- [ ] Run `pytest` from `assets/billing-review-agent/` (no args) — if coverage < 70%, add tests until threshold met
- [ ] Run `pytest` again from `assets/billing-review-agent/` (no args) to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/billing-review-agent/`
