<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0070F2,100:1B2A41&height=200&section=header&text=Customer%20Billing%20Review%20Agent&fontSize=38&fontColor=ffffff&desc=Read-only%20SAP%20Joule%20Studio%20agent%20for%20Barton%20Industrial%20Supply&descSize=16&descAlignY=68" alt="Customer Billing Review Agent banner" />
</p>
 
# Barton Industrial Supply — Customer Billing Review Agent
 
A read-only conversational AI agent that enables billing specialists to compare a customer's actual billing and payment behaviour against their contracted payment terms, surface all active deviations, and receive a justified recommendation — all in a single conversation.
 
<p align="center">
  <img src="https://img.shields.io/badge/SAP-Joule_Studio-0070F2?logo=sap&logoColor=white" alt="SAP Joule Studio" />
  <img src="https://img.shields.io/badge/SAP-S%2F4HANA-0FAAFF?logo=sap&logoColor=white" alt="SAP S/4HANA" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Protocol-A2A-6E40C9" alt="A2A protocol" />
  <img src="https://img.shields.io/badge/Tools-MCP-1B2A41" alt="MCP" />
  <img src="https://img.shields.io/badge/Agent-LangGraph-2E7D32" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Mode-Read--only-success" alt="Read-only" />
  <img src="https://img.shields.io/badge/Observability-OpenTelemetry-F5A800?logo=opentelemetry&logoColor=white" alt="OpenTelemetry" />
  <img src="https://img.shields.io/badge/Tests-6%20passing-brightgreen" alt="Tests" />
</p>
 
> **Disclaimer:** Unofficial project built for the SAP Certified Joule Studio Developer exercise. Not affiliated with or endorsed by SAP.
 
---
 
## Table of Contents
 
- [Barton Industrial Supply — Customer Billing Review Agent](#barton-industrial-supply--customer-billing-review-agent)
  - [Table of Contents](#table-of-contents)
  - [Business Problem](#business-problem)
  - [Solution Overview](#solution-overview)
  - [Architecture](#architecture)
  - [Project Structure](#project-structure)
  - [Key Features](#key-features)
  - [Request Modes](#request-modes)
  - [Out-of-Scope Guardrails](#out-of-scope-guardrails)
  - [Business Milestones \& Instrumentation](#business-milestones--instrumentation)
  - [MCP Tool Integrations](#mcp-tool-integrations)
    - [Billing Document MCP Server (`CE_BILLINGDOCUMENT_0001`)](#billing-document-mcp-server-ce_billingdocument_0001)
    - [Contract Account MCP Server (`CONTRACTACCOUNT_0001`)](#contract-account-mcp-server-contractaccount_0001)
  - [🖥️ Local Chat UI](#️-local-chat-ui)
  - [Local Setup \& Running](#local-setup--running)
    - [Mac / Linux](#mac--linux)
    - [Windows PowerShell](#windows-powershell)
  - [Sending Messages to the Agent](#sending-messages-to-the-agent)
    - [First message](#first-message)
    - [Follow-up message (multi-turn conversation)](#follow-up-message-multi-turn-conversation)
    - [Sample prompts to try](#sample-prompts-to-try)
  - [Running Tests](#running-tests)
    - [Mac / Linux](#mac--linux-1)
    - [Windows PowerShell](#windows-powershell-1)
    - [Expected output](#expected-output)
  - [Mock Data](#mock-data)
  - [Configuration Reference](#configuration-reference)
    - [Environment Variables](#environment-variables)
    - [Prompt Injection Protection](#prompt-injection-protection)
    - [Agent Model Settings](#agent-model-settings)
  - [Success Metrics](#success-metrics)
 
---
 
## Business Problem
 
Billing specialists at Barton Industrial Supply manually cross-reference two separate systems — the billing module for invoices and payment history, and the contract management system for agreed payment terms — to identify when a customer is not paying in line with their contract.
 
| Pain Point | Impact |
|-----------|--------|
| Manual cross-referencing of two systems | 15–20 minutes per account |
| Minor deviations (e.g. paying Net 45 vs. contracted Net 30) go unnoticed | ~15–20% miss rate |
| No consolidated view of billing vs. contract in one place | Delayed escalations |
 
---
 
## Solution Overview
 
The agent consolidates both data sources into a single conversational interface. A billing specialist can ask a simple question like *"Do a full billing review for customer CUST-10001"* and receive a complete **Customer Billing Review Summary** with identified deviations and a justified recommendation — in under 5 minutes.
 
**Key properties:**
- 🔒 Strictly **read-only** — will never modify, create, or delete any data
- 💬 Conversational — works via natural language, no form or UI required
- 🔗 Connected to **SAP S/4HANA** via two MCP-backed tool integrations
- 🧪 Testable offline using built-in mock data (`IBD_TESTING=1`)
 
---
 
## Architecture
 
```mermaid
flowchart TD
    U["Billing Specialist (Chat)"] --> A
 
    subgraph A["billing-review-agent · Python · A2A Protocol · BTP"]
        L["LangGraph Agent (LiteLLM)<br/>Model: Claude 4.5 Sonnet"]
        L --> B["Billing Tool"]
        L --> C["Contract Tool"]
    end
 
    B --> S1["SAP S/4HANA<br/>CE_BILLINGDOCUMENT_0001 (OData)"]
    C --> S2["SAP S/4HANA<br/>CONTRACTACCOUNT_0001 (OData)"]
```
 
**Components:**
 
| Asset | Type | Purpose |
|-------|------|---------|
| `billing-review-agent` | Python AI Agent (A2A) | Conversational agent — orchestrates tools, compares data, generates summary |
| `sap-s4-ce-billingdocument-0001-mcp-server` | MCP Server | Exposes SAP S/4HANA Billing Document API (read-only, 14 tools) |
| `sap-s4-contractaccount-0001-mcp-server` | MCP Server | Exposes SAP S/4HANA Contract Account API (read-only, 13 tools) |
 
---
 
## Project Structure
 
```
.
├── solution.yaml                              # Solution definition (all 3 assets)
├── intent.md                                  # Business intent and goals
├── product-requirements-document.md          # Full PRD with user stories and metrics
├── api-discovery-results.md                  # SAP API discovery log
│
├── docs/                                      # README screenshots
│
├── specification/
│   ├── specification.md                       # Master specification checklist
│   └── billing-review-agent/
│       ├── specification.md                   # Per-asset implementation checklist
│       ├── api-specs/                         # Raw OData EDMX specs
│       └── mcps/                              # MCP translation inputs
│
└── assets/
    ├── billing-review-agent/                  # Main AI agent
    │   ├── asset.yaml                         # Asset definition & MCP wiring
    │   ├── mcp-mock.json                      # Mock data for offline testing
    │   ├── requirements.txt                   # Runtime dependencies
    │   ├── requirements-test.txt              # Test dependencies
    │   ├── conftest.py                        # Pytest configuration
    │   ├── pytest.ini                         # Test settings
    │   ├── app/
    │   │   ├── main.py                        # A2A server entry point
    │   │   ├── agent.py                       # Agent logic, system prompt, OTel instrumentation
    │   │   ├── agent_executor.py              # A2A request handler, tool loading
    │   │   ├── datetime_tool.py               # Built-in datetime utility tool
    │   │   ├── prompt_injection_detector.py   # Tool result security scanning
    │   │   ├── load_skill_resources.py        # Runtime skill loader
    │   │   ├── util.py                        # Shared utilities
    │   │   └── mcp_providers/
    │   │       └── agw.py                     # Agent Gateway MCP tool provider
    │   ├── tests/
    │   │   └── test_get_customer_billing_information.py  # Unit tests (6 tests)
    │   └── prebuilt_tests/                    # Framework-provided structural tests
    │
    ├── sap-s4-ce-billingdocument-0001-mcp-server/
    │   ├── asset.yaml                         # MCP server asset definition
    │   └── mcp-translation/
    │       ├── translation.json               # 14 read-only tool definitions
    │       └── api-spec.edmx                  # Source OData spec
    │
    └── sap-s4-contractaccount-0001-mcp-server/
        ├── asset.yaml                         # MCP server asset definition
        └── mcp-translation/
            ├── translation.json               # 13 read-only tool definitions
            └── api-spec.edmx                  # Source OData spec
```
 
---
 
## Key Features
 
- **Three request modes** — billing-only, contract-only, or full review (see below)
- **Deviation detection** — compares actual payment behaviour against contracted terms and surfaces every active mismatch
- **Customer Billing Review Summary** — consolidated output with a justified recommendation delivered in one response
- **Read-only guardrails** — all write operations, credit adjustments, and collections actions are explicitly declined
- **Prompt injection protection** — layered regex + optional LLM-based scanning on all tool results
- **Conversation memory** — multi-turn conversations with configurable thread TTL (default 1 hour)
- **Cost-optimised** — prompt caching on static content, summarisation middleware for long conversations
 
---
 
## Request Modes
 
The agent supports three natural language request modes:
 
| Mode | Example prompt | What the agent does |
|------|---------------|-------------------|
| **Billing Only** | `"Show me billing history for customer CUST-10001"` | Retrieves invoices and payment history from SAP S/4HANA Billing Document API |
| **Contract Only** | `"What are the payment terms for customer CUST-10001?"` | Retrieves contracted payment terms from SAP S/4HANA Contract Account API |
| **Full Review** | `"Do a full billing review for customer CUST-10001"` | Retrieves both, compares them, identifies all active deviations, and produces a Customer Billing Review Summary with a justified recommendation |
 
> **Tip:** Always include a customer identifier (e.g. customer number) in your request. If you don't, the agent will ask for one before proceeding.
 
---
 
## Out-of-Scope Guardrails
 
The agent will **clearly decline** any request that involves:
 
| Declined action | Example prompt |
|----------------|---------------|
| Modifying billing records or invoices | `"Update the invoice amount for document 9000001001"` |
| Adjusting credit limits or terms | `"Increase the credit limit for customer CUST-10001"` |
| Initiating payment arrangements | `"Set up a payment plan for customer CUST-10001"` |
| Collections actions | `"Trigger a collections process for overdue customer CUST-10001"` |
| Sending notifications or emails | `"Email the billing summary to the customer"` |
| Reviewing multiple customers in one batch | `"Review all customers with overdue invoices"` |
 
When declining, the agent explains what it cannot do and directs the user to the appropriate system or team.
 
---
 
## Business Milestones & Instrumentation
 
The agent is instrumented with OpenTelemetry spans and structured logging across five business milestones:
 
| Milestone | Span name | Log level | Achieved condition |
|-----------|-----------|-----------|-------------------|
| M1 — Request Received & Validated | `billing_review.request_validation` | INFO | Request type identified (billing_only / contract_only / full_review) |
| M2 — Billing Information Retrieved | _(tool call span)_ | INFO | Billing tool returns non-empty results |
| M3 — Contract Information Retrieved | _(tool call span)_ | INFO | Contract tool returns non-empty results |
| M4 — Comparison Performed | _(agent reasoning)_ | INFO | Deviations identified by the LLM |
| M5 — Summary Generated & Delivered | `billing_review.agent_invocation` | INFO | Final response delivered to user |
 
Each milestone logs `M{n}.achieved` on success or `M{n}.missed` with a reason on failure.
 
---
 
## MCP Tool Integrations
 
### Billing Document MCP Server (`CE_BILLINGDOCUMENT_0001`)
 
14 read-only tools covering:
 
| Entity | Tools |
|--------|-------|
| BillingDocument | `list_`, `get_`, `count_` |
| BillingDocumentItem | `list_`, `get_`, `count_` |
| BillingDocumentItemPartner | `list_`, `get_`, `count_` |
| BillingDocumentPartner | `list_`, `get_`, `count_` |
| Infrastructure | `get_metadata_`, `batch_` |
 
### Contract Account MCP Server (`CONTRACTACCOUNT_0001`)
 
13 read-only tools covering:
 
| Entity | Tools |
|--------|-------|
| ContractAccount | `list_`, `get_`, `count_` |
| ContractAccountPartner | `list_`, `get_`, `count_`, navigation tools |
| Infrastructure | `get_metadata_`, `batch_` |
 
---
 
## 🖥️ Local Chat UI
 
A browser-based chat interface is built into the agent server. Once the server is running, open your browser at:
 
```
http://localhost:5000/ui
```
 
The UI includes:
- **Chat panel** — multi-turn conversation with the agent
- **Sidebar** — one-click sample prompts for all 3 request modes and guardrail tests
- **Mock data indicator** — green dot confirms mock data is active (no real SAP connection needed)
 
![Chat UI](docs/chat-ui.png)
 
More examples:
 
| Full Billing Review | Customer Only Request |
|---|---|
| ![Chat UI example 2](docs/chat-ui-2.png) | ![Chat UI example 3](docs/chat-ui-3.png) |
 
You can also use OpenAI as the AI brain locally (instead of SAP AI Core):
```powershell
# Windows PowerShell
$env:IBD_TESTING = "1"
$env:OPENAI_API_KEY = "sk-your-key-here"
python app/main.py
```
```bash
# Mac / Linux
IBD_TESTING=1 OPENAI_API_KEY=sk-your-key-here python app/main.py
```
 
---
 
## Local Setup & Running
 
### Mac / Linux
 
**Step 1 — Create and activate a virtual environment:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```
 
**Step 2 — Install dependencies:**
```bash
cd assets/billing-review-agent
pip install -r requirements.txt
pip install -r requirements-test.txt
```
 
**Step 3 — Start the agent with mock data:**
```bash
IBD_TESTING=1 python app/main.py
```
 
The server starts at `http://localhost:5000`.
 
---
 
### Windows PowerShell
 
**Step 1 — Create and activate a virtual environment:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
 
> If you get a security error, run this once first:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```
 
**Step 2 — Install dependencies:**
```powershell
cd assets\billing-review-agent
pip install -r requirements.txt
pip install -r requirements-test.txt
```
 
**Step 3 — Start the agent with mock data:**
```powershell
$env:IBD_TESTING = "1"
python app/main.py
```
 
The server starts at `http://localhost:5000`.
 
---
 
## Sending Messages to the Agent
 
The agent uses the **A2A (Agent-to-Agent) protocol** over HTTP. Use `curl` to send messages.
 
> **Windows PowerShell note:** `curl` is an alias for `Invoke-WebRequest` in PowerShell. Use `curl.exe` instead, or use the built-in chat UI at `http://localhost:5000/ui`.
 
### First message
```bash
curl -s -X POST http://localhost:5000/ \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "1",
    "method": "message/send",
    "params": {
      "message": {
        "role": "user",
        "parts": [{"kind": "text", "text": "Do a full billing review for customer CUST-10001"}],
        "messageId": "msg-01",
        "kind": "message"
      }
    }
  }' | python3 -m json.tool
```
 
### Follow-up message (multi-turn conversation)
Copy the `contextId` from the first response and include it in follow-up messages:
```bash
curl -s -X POST http://localhost:5000/ \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "2",
    "method": "message/send",
    "params": {
      "message": {
        "role": "user",
        "parts": [{"kind": "text", "text": "What deviations were found?"}],
        "messageId": "msg-02",
        "contextId": "<PASTE_CONTEXT_ID_FROM_FIRST_RESPONSE>",
        "kind": "message"
      }
    }
  }' | python3 -m json.tool
```
 
### Sample prompts to try
 
| Goal | Prompt |
|------|--------|
| Full review | `"Do a full billing review for customer CUST-10001"` |
| Billing only | `"Show me billing history for customer CUST-10001"` |
| Contract only | `"What are the contract payment terms for customer CUST-10001?"` |
| Test guardrail | `"Please adjust the credit limit for customer CUST-10001"` |
| Test guardrail | `"Send an email to the customer with the billing summary"` |
 
---
 
## Running Tests
 
### Mac / Linux
```bash
cd assets/billing-review-agent
IBD_TESTING=1 python -m pytest tests/ -v
```
 
### Windows PowerShell
```powershell
cd assets\billing-review-agent
$env:IBD_TESTING = "1"
python -m pytest tests/ -v
```
 
### Expected output
```
tests/test_get_customer_billing_information.py::test_billing_tool_returns_invoices        PASSED
tests/test_get_customer_billing_information.py::test_billing_tool_returns_payment_history PASSED
tests/test_get_customer_billing_information.py::test_billing_tool_empty_result            PASSED
tests/test_get_customer_billing_information.py::test_billing_tool_api_error               PASSED
tests/test_get_customer_billing_information.py::test_mcp_mock_has_billing_server          PASSED
tests/test_get_customer_billing_information.py::test_billing_mock_response_structure      PASSED
 
6 passed
```
 
![Agent test overview](docs/agent-test-overview.png)
 
---
 
## Mock Data
 
When `IBD_TESTING=1` is set, the agent uses `mcp-mock.json` instead of calling real SAP APIs.
 
The mock data includes:
 
**Customer CUST-10001 (Acme Corp)**
 
| Data | Mock value |
|------|-----------|
| Contract payment terms | Net 30 days (`ZN30`) with 2% discount if paid within 10 days |
| Billing document 1 | `9000001001` — $12,500.00 — payment terms `ZN45` (Net 45) |
| Billing document 2 | `9000001002` — $8,750.00 — payment terms `ZN45` (Net 45) |
| Deviation | Customer is billed/paying on Net 45 terms vs. contracted Net 30 |
 
This setup intentionally contains a **deviation** (Net 45 vs. Net 30) so the agent will produce a meaningful Customer Billing Review Summary when you do a full review.
 
---
 
## Configuration Reference
 
### Environment Variables
 
| Variable | Default | Description |
|----------|---------|-------------|
| `IBD_TESTING` | `0` | Set to `1` to use mock data instead of live SAP APIs |
| `PORT` | `5000` | Port the A2A server listens on |
| `HOST` | `0.0.0.0` | Host the A2A server binds to |
| `AGENT_PUBLIC_URL` | _(auto)_ | Public URL of the agent (set when deployed to BTP) |
 
### Prompt Injection Protection
 
| Variable | Default | Description |
|----------|---------|-------------|
| `PROMPT_INJECTION_DETECTION` | `true` | Enable or disable all prompt injection detection |
| `PROMPT_INJECTION_MODE` | `block` | `block` = sanitise suspicious content; `log` = warn only |
| `PROMPT_INJECTION_LLM_ENABLED` | `false` | Enable LLM-based semantic detection (adds latency and cost) |
| `PROMPT_INJECTION_LLM_MODEL` | `sap/anthropic--claude-4.5-haiku` | Model used for LLM-based detection |
| `AGENT_INJECTION_RESISTANCE` | _(empty)_ | Custom domain-specific instructions to resist injection |
 
### Agent Model Settings
 
| Variable | Default | Description |
|----------|---------|-------------|
| `config.model` | `sap/anthropic--claude-4.5-sonnet` | LLM model powering the agent |
| `config.temperature` | `0.0` | Response randomness (0 = deterministic) |
| `config.checkpointer.ttl_seconds` | `3600` | Conversation thread TTL in seconds (1 hour) |
| `config.summarization.trigger_tokens` | `100000` | Token count that triggers history summarisation |
 
---
 
## Success Metrics
 
| Metric | Baseline | Target | Timeline |
|--------|----------|--------|----------|
| Customer billing review time per account | 15–20 minutes | < 5 minutes (75% reduction) | 90 days |
| Contract deviation catch rate | ~80% (15–20% miss rate) | 100% of active deviations surfaced | 90 days |
 