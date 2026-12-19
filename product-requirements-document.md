# Product Requirements Document (PRD)

**Title:** Barton Industrial Supply — Customer Billing Review Agent  
**Date:** 2026-12-18  
**Owner:** Barton Industrial Supply — Finance / Billing Operations  
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**  
Billing specialists waste 15–20 minutes per account manually cross-referencing two separate systems to check whether a customer is paying in line with their contract. The Customer Billing Review Agent consolidates both data sources into a single conversational interface, surfaces all active deviations, and delivers a justified recommendation in under 5 minutes.

**Business Need:**  
Billing specialists must currently log into the billing module for invoices and payment history, then separately consult the contract management system for agreed payment terms, then manually compare the two. This fragmented process is slow, error-prone, and results in 15–20% of minor deviations (e.g., paying Net 45 instead of contracted Net 30) going unnoticed until they escalate into larger issues.

**Expected Value:**  
- Billing review time reduced by 75% (from 15–20 min to under 5 min per account)
- Contract deviation catch rate increased to 100% of active deviations

**Product Objectives (Prioritized):**
1. Reduce per-account billing review time to under 5 minutes within 90 days
2. Surface 100% of active contract payment deviations within 90 days
3. Provide a consolidated, justified Customer Billing Review Summary in a single conversational interaction

---

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Customer billing review time per account | 15–20 min | < 5 min (75% reduction) | 90 days | Customer Billing Review | user |
| Contract deviation catch rate | ~80% (15–20% go unnoticed) | 100% of active deviations surfaced | 90 days | Contract Payment Term Compliance | user |

---

## User Profiles & Personas

### Primary Persona: Alex — Billing Specialist

Alex is a 34-year-old billing specialist at Barton Industrial Supply, managing a portfolio of 80–120 customer accounts. Each day, Alex reviews open accounts, responds to payment queries, and identifies customers who are not paying in line with their contracted terms. The review process requires toggling between the billing system and the contract repository — a routine that consumes most of Alex's morning. Alex is comfortable with business software but frustrated by the lack of a unified view. Alex's success is measured by how quickly and accurately potential payment issues are flagged before they become disputes.

**Pain points:**
- 15–20 minutes per account to complete a manual cross-system review
- Minor deviations (e.g., Net 45 vs. contracted Net 30) are easy to miss during high-volume periods
- No single place that shows both billing history and contract terms side by side

### Secondary Persona: Maria — Billing Manager / Team Lead

Maria oversees a team of 6–8 billing specialists and is responsible for the team's compliance performance and escalation handling. She does not perform individual account reviews daily but needs confidence that her team's reviews are thorough and consistent. Maria wants assurance that deviations are being caught systematically, not at the discretion of each specialist.

**Pain points:**
- Inconsistent review quality across the team
- No visibility into whether minor deviations are being tracked
- Escalations that could have been caught earlier if deviations had been flagged sooner

---

## Goals and Non-Goals

### Goals (In Scope)

- Retrieve customer billing data (invoices, payment history) from SAP S/4HANA via the Customer Billing Information capability
- Retrieve customer contract payment terms from SAP S/4HANA via the Contract Information capability
- Support three request modes: billing-only, contract-only, and full customer review (both capabilities)
- Compare actual payment behaviour against contracted terms and identify all active deviations
- Generate a Customer Billing Review Summary with a justified recommendation
- Decline all out-of-scope requests clearly and gracefully

### Non-Goals (Out of Scope)

- Writing, modifying, or updating any billing record, invoice, or contract
- Initiating credit adjustments, payment arrangements, or collections actions
- Sending notifications or emails to customers
- Multi-customer batch reviews (the agent handles one customer per conversation)
- Integration with systems other than SAP S/4HANA billing and contract APIs

---

## Requirements

### Must-Have Requirements

**R1: Full Customer Billing Review**

- **Problem to Solve:** Billing specialists need a single interaction to compare a customer's payment behaviour against their contract terms without switching systems.
- **User Story:** As a billing specialist, I need to request a full customer billing review so that I can identify all active contract deviations and receive a justified recommendation in one place.
- **Acceptance Criteria:**
  - Given a customer identifier, when I request a full review, then the agent retrieves both billing data and contract terms, compares them, and returns a Customer Billing Review Summary with all deviations listed and a recommendation.
- **Maps to Objective:** Objectives 1, 2, and 3
- **Priority Rank:** 1

**R2: Billing-Only Retrieval**

- **Problem to Solve:** Billing specialists sometimes need a quick check of invoice and payment history without a full contract comparison.
- **User Story:** As a billing specialist, I need to retrieve billing-only data for a customer so that I can quickly review invoice and payment history without triggering a full review.
- **Acceptance Criteria:**
  - Given a customer identifier, when I request billing information only, then the agent retrieves and presents invoice and payment history without requesting contract data.
- **Maps to Objective:** Objective 1
- **Priority Rank:** 2

**R3: Contract-Only Retrieval**

- **Problem to Solve:** Billing specialists sometimes need to verify agreed payment terms without reviewing billing history.
- **User Story:** As a billing specialist, I need to retrieve contract-only data for a customer so that I can verify their agreed payment terms quickly.
- **Acceptance Criteria:**
  - Given a customer identifier, when I request contract information only, then the agent retrieves and presents the contracted payment terms without requesting billing data.
- **Maps to Objective:** Objective 1
- **Priority Rank:** 3

**R4: Customer Billing Review Summary with Justified Recommendation**

- **Problem to Solve:** Billing specialists need an actionable output, not just raw data, to decide what follow-up is needed.
- **User Story:** As a billing specialist, I need a consolidated summary with a justified recommendation so that I can act on deviations immediately without additional analysis.
- **Acceptance Criteria:**
  - Given retrieved billing and contract data, when a full review is performed, then the agent produces a summary listing all identified deviations and a justified recommendation on the appropriate next step.
- **Maps to Objective:** Objectives 2 and 3
- **Priority Rank:** 4

**R5: Out-of-Scope Request Handling**

- **Problem to Solve:** Users must understand the agent's boundaries without confusion or frustration.
- **User Story:** As a billing specialist, I need the agent to clearly decline out-of-scope requests so that I understand what the agent can and cannot do without ambiguity.
- **Acceptance Criteria:**
  - Given a request to modify a record, adjust a credit, or initiate a collections action, when the agent receives it, then the agent declines clearly, explains it is read-only, and suggests the appropriate alternative channel.
- **Maps to Objective:** Objective 3
- **Priority Rank:** 5

---

## Solution Architecture

**Architecture Overview:**  
A Python-based AI agent implementing the A2A protocol, deployed on SAP BTP. The agent exposes two read-only tools — Customer Billing Information and Contract Information — backed by SAP S/4HANA APIs. Comparison logic and summary generation are handled by the agent's internal reasoning layer. The agent is validated in Preview mode using generated mock data; no live SAP connectivity is required during development.

**Key Components:**

- **Customer Billing Review Agent** — conversational AI agent (Python, A2A protocol); orchestrates tool calls, comparison, and summary generation
- **Customer Billing Information tool** — read-only retrieval of invoices and payment history (SAP S/4HANA Billing Document API: `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1`)
- **Contract Information tool** — read-only retrieval of contracted payment terms (SAP S/4HANA Contract Account API: `sap.s4:apiResource:CONTRACTACCOUNT_0001:v1`)
- **Comparison & Summary Engine** — internal agent logic; identifies deviations and generates the Customer Billing Review Summary

**Integration Points:**

- SAP S/4HANA Billing Document API: read-only, inbound to agent, on-demand per customer request
- SAP S/4HANA Contract Account API: read-only, inbound to agent, on-demand per customer request

**Deployment Environments:**

- Preview / Development: mock data generated by the agent; no live SAP connectivity required
- Production: live SAP S/4HANA connectivity via authenticated API calls

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
- The agent is designed with capability-level extension points: new data retrieval tools (e.g., dispute history, credit limit) can be added without modifying the core comparison or summary logic.
- Future capabilities such as collections risk scoring or automated escalation routing should be integrated as additional tools, keeping the agent's read-only contract intact until explicitly extended.

**Business Step Instrumentation:**
- All five business milestones (see Milestones section) must emit structured log statements on achievement and on miss.
- Log pattern: `[MILESTONE_ID].[achieved|missed]: [description]`
- Instrumentation enables production monitoring, debugging, and SLA tracking against the 90-day business targets.

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent (read-only scope)

**Actions the system performs without human approval:**
- Retrieves customer billing data (invoices, payment history)
- Retrieves customer contract payment terms
- Compares billing behaviour against contract terms
- Generates Customer Billing Review Summary with justified recommendation

**Actions that require human review or approval:**
- All follow-up actions based on the summary (e.g., contacting the customer, initiating a dispute, adjusting credit terms) are performed by the billing specialist outside the agent.

**Model or engine used:** SAP Generative AI Hub (LLM for reasoning, comparison, and summary generation)

**Knowledge & data sources accessed:**
- SAP S/4HANA Billing Document API — invoice and payment history; owned by Finance / Billing Operations
- SAP S/4HANA Contract Account API — contracted payment terms; owned by Finance / Contract Management

**Tools or connectors invoked:**
- Customer Billing Information tool: retrieves invoices and payment history — read-only, no side effects
- Contract Information tool: retrieves contracted payment terms — read-only, no side effects

**Guardrails & fail-safes:**
- The agent is strictly read-only; all write operations, credit adjustments, payment arrangement changes, and collections actions are explicitly declined.
- If a requested customer identifier is not found, the agent informs the user and requests clarification rather than returning empty or partial data silently.
- If an API call fails, the agent informs the user of the specific capability that could not be reached and offers to proceed with available data or retry.
- Out-of-scope requests are declined with a clear explanation and direction to the appropriate channel.

---

## Milestones

### M1: Request Received

- **Description:** The agent receives and validates the billing specialist's customer review request.
- **Achieved when:** A valid customer identifier and request type (billing-only, contract-only, or full review) have been confirmed.
- **Log on achievement:** `M1.achieved: customer review request received and validated — customer_id={id}, request_type={type}`
- **Log on miss:** `M1.missed: customer review request could not be validated — missing or invalid customer identifier or request type`

### M2: Billing Information Retrieved

- **Description:** The agent retrieves customer billing data using the Customer Billing Information capability.
- **Achieved when:** Invoice and payment history data is successfully returned from the SAP S/4HANA Billing Document API.
- **Log on achievement:** `M2.achieved: billing information retrieved successfully — customer_id={id}, record_count={n}`
- **Log on miss:** `M2.missed: billing information retrieval failed or skipped — customer_id={id}, reason={reason}`

### M3: Contract Information Retrieved

- **Description:** The agent retrieves customer contract terms using the Contract Information capability.
- **Achieved when:** Contracted payment terms are successfully returned from the SAP S/4HANA Contract Account API.
- **Log on achievement:** `M3.achieved: contract information retrieved successfully — customer_id={id}`
- **Log on miss:** `M3.missed: contract information retrieval failed or skipped — customer_id={id}, reason={reason}`

### M4: Comparison Performed

- **Description:** The agent identifies relevant differences between actual payment behaviour and contracted terms.
- **Achieved when:** The comparison logic has completed and a list of deviations (including an empty list if none found) has been produced.
- **Log on achievement:** `M4.achieved: comparison completed — customer_id={id}, deviation_count={n}`
- **Log on miss:** `M4.missed: comparison could not be completed — customer_id={id}, reason={reason}`

### M5: Customer Billing Review Summary Generated

- **Description:** The agent produces a consolidated summary with a justified recommendation.
- **Achieved when:** The Customer Billing Review Summary, including all identified deviations and a recommendation, has been delivered to the billing specialist.
- **Log on achievement:** `M5.achieved: customer billing review summary generated and delivered — customer_id={id}`
- **Log on miss:** `M5.missed: summary generation failed — customer_id={id}, reason={reason}`
