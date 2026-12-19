---
name: billing-review
description: Step-by-step instructions for performing a customer billing review — retrieving billing data, retrieving contract terms, comparing payment behaviour, classifying deviations, and generating the Customer Billing Review Summary.
allowed-tools:
  - get_customer_billing_information
  - get_contract_information
---

# Customer Billing Review Skill

## Purpose

This skill guides the execution of a customer billing review. Load this skill when the user requests a full review (billing + contract comparison) or asks for deviation analysis.

## Request Modes

### Mode 1: Billing-Only

**When:** User asks only for billing data, invoice history, or payment history (no contract comparison requested).

**Steps:**
1. Confirm the customer identifier is available. If not, ask for it.
2. Call `get_customer_billing_information` with the `customer_id`.
3. Present the results: invoice list, payment dates, amounts, and payment terms used per invoice.
4. If no billing records exist, state: "No billing records found for customer {customer_id}."
5. Do NOT retrieve contract data.

---

### Mode 2: Contract-Only

**When:** User asks only for contract terms, payment terms, or contracted conditions (no billing data requested).

**Steps:**
1. Confirm the customer identifier is available. If not, ask for it.
2. Call `get_contract_information` with the `customer_id`.
3. Present the results: payment term code, description, net due days, and any discount terms.
4. If no contract exists, state: "No contract terms found for customer {customer_id}."
5. Do NOT retrieve billing data.

---

### Mode 3: Full Customer Review

**When:** User requests a full review, wants to see deviations, or wants a Customer Billing Review Summary.

**Steps:**
1. Confirm the customer identifier is available. If not, ask for it.
2. Call `get_customer_billing_information` with the `customer_id`.
   - If this fails, inform the user of the failure and offer to proceed with contract data only or retry.
3. Call `get_contract_information` with the `customer_id`.
   - If this fails, inform the user of the failure and offer to proceed with billing data only or retry.
4. Perform the deviation comparison (see section below).
5. Generate the Customer Billing Review Summary (see template below).

---

## Deviation Classification Rules

Compare each invoice's actual payment behaviour against the contracted terms:

| Deviation Type | Description | Example |
|---------------|-------------|---------|
| Payment Term Mismatch | Actual payment terms applied to the invoice differ from the contracted payment term code | Invoice uses Net 45; contract specifies Net 30 |
| Late Payment | Invoice was paid after the contracted net due date | Due on Day 30, paid on Day 47 |
| Early Payment | Invoice was paid before the contracted early payment discount window, or discount was taken without entitlement | Discount deducted but discount terms not applicable |
| Outstanding Overdue | Invoice is currently unpaid and past the contracted due date | Due on Day 30, still unpaid at Day 45 |
| No Deviation | Invoice paid within contracted terms | Paid on Day 28, contracted Net 30 — compliant |

**How to compare:**
- Contracted net due days = number from contract payment terms (e.g., Net 30 = 30 days from invoice date)
- Actual days to pay = (payment date - invoice date) in calendar days
- If actual days to pay > contracted net due days → Late Payment deviation
- If the payment term code on the invoice differs from the contracted code → Payment Term Mismatch
- If the invoice due date has passed and no payment date exists → Outstanding Overdue
- If none of the above apply → No Deviation

Produce a deviation list. An empty list is valid and means the customer is fully compliant.

---

## Customer Billing Review Summary Template

Produce the summary in this structure:

```
CUSTOMER BILLING REVIEW SUMMARY
================================
Customer ID: {customer_id}
Review Date: {today's date}

BILLING OVERVIEW
----------------
Total Invoices Reviewed: {count}
Total Outstanding Amount: {sum of unpaid invoice amounts}
Average Days to Pay: {average across all paid invoices}
Payment Term Used (most frequent): {most common payment term code on invoices}

CONTRACTED PAYMENT TERMS
------------------------
Payment Term Code: {code}
Description: {description}
Net Due Days: {days}
Discount Terms: {discount terms or "None"}

DEVIATION ANALYSIS
------------------
[If no deviations:]
No payment term deviations identified. Customer is fully compliant with contracted terms.

[If deviations exist, list each:]
{count} deviation(s) identified:

1. Deviation Type: {type}
   Invoice: {invoice_number}
   Invoice Date: {date}
   Due Date: {due_date}
   Payment Date: {payment_date or "Unpaid"}
   Contracted Terms: {contracted_code} ({contracted_days} days)
   Actual Terms: {actual_code or actual_days} days
   Detail: {specific description of the deviation}

[Repeat for each deviation]

RECOMMENDATION
--------------
{One of the following based on findings:}

No Action Required:
"Customer {customer_id} is fully compliant with contracted payment terms (Net {days}). No action required."

Minor Deviations (1-2 late payments, isolated):
"Customer {customer_id} shows {count} isolated payment deviation(s). Monitor over the next billing cycle. No immediate action required unless pattern continues."

Moderate Deviations (recurring late payments or term mismatches):
"Customer {customer_id} is consistently paying outside contracted terms ({pattern}). Recommend initiating a payment review conversation with the customer to confirm current contracted terms are understood and agreed."

Significant Deviations (multiple overdue invoices or large amounts):
"Customer {customer_id} has {count} overdue invoice(s) totalling {amount}. Recommend escalation to the collections team and a formal payment term review meeting. Do not extend further credit until terms are resolved."
```

---

## Important Constraints

- Never fabricate billing or contract data. If a tool call fails, report the error verbatim.
- Never recommend write actions (adjustments, collections initiation, emails) — these are out of scope. Direct the user to the appropriate team.
- If both billing and contract data are unavailable, inform the user and end the review gracefully.
- Deviation analysis is only possible when both billing and contract data are available. If only one is available, present what is available without attempting a comparison.
