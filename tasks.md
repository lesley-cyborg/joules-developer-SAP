
# TASK 1: Build a Customer Billing Review Agent

## Scenario :

Barton Industrial Supply sells equipment and spare parts to business customers. When
reviewing a customer account, billing specialists need to understand whether the customer’s
current payment behavior matches the agreed payment terms. Today, billing and contract
information must be checked separately. Barton wants an AI agent that brings this
information together, highlights relevant differences, and helps the billing specialist identify
what requires attention.

## Scope:

The agent should retrieve and compare relevant billing and contract information and explain
differences that require attention. The agent must remain read-only. It must not modify
invoices or contracts, apply credits or write-offs, change payment arrangements, or initiate
collections actions. Test the agent in Preview with a billing-only request, a contract
\u0002only request, a complete customer review, and an out-of-scope request

## Expected Behavior:

For billing-only requests, the agent should retrieve billing information only. For contract-only
requests, it should retrieve contract information only. For a complete customer review, it
should use both sources, identify relevant differences, and produce a Customer Billing
Review Summary with a justified recommendation. Requests outside the defined scope
should be declined clearly

1. Create a new conversational agent in Joule Studio using the Quick Create experience.
2. Configure the agent requirements to retrieve current billing information using the Customer Billing Information capability and contractual payment information using the Contract Information capability.
Depending on the request, the agent should use either capability individually or combine both for a complete customer review.
3. Review and refine the generated requirements and connect the provided capabilities.
4. Test the agent in Preview using generated mock data

Example request: “Review the billing situation for customer Alpine Manufacturing.
Compare the current payment behavior with the agreed contract terms and highlight
anything that requires attention.”
Perform the following tests:
● A billing-only request.
● A contract-only request.
● A complete customer review.
● An out-of-scope request.

## Result

At the end of this exercise, you should have a working Conversational Agent that selects the
appropriate capabilities, combines billing and contract information when required, identifies
meaningful differences, provides a recommendation, and remains within its defined scope.
Test the agent in Preview with a billing-only request, a contract-only request, a complete
customer review, and an out-of-scope request.

# TASK 2: Extend the Financial Closing Assistant

## Scenario: 

Stonebridge Equipment Group is an industrial equipment manufacturer operating
across multiple legal entities. The finance team manages a complex period-end closing
process involving hundreds of interdependent tasks, reconciliations, and document
postings.
The company uses the SAP Financial Closing Assistant to coordinate and monitor period-
end closing activities. However, the finance team needs additional company-specific rules to
identify critical closing issues, prioritize time-sensitive tasks, and prevent delays that could
affect financial reporting deadlines.
The goal is to reduce the time required to identify and escalate critical closing issues from
two hours to 15 minutes.

## Scope: 

Extend the existing Financial Closing Assistant in Joule Studio with company-specific
closing escalation rules. The extension should identify:
● High-Value Posting Errors: Closing documents with posting errors involving amounts
exceeding €100,000, classified as Critical – Immediate Action Required.
● Close Deadline Proximity: Incomplete closing tasks with fewer than four hours
remaining before the official period-end deadline, classified as Urgent – Deadline
Imminent.
● Overdue Task Escalation: Closing tasks that have passed their scheduled completion
time and are blocking downstream dependencies, classified as Flag – Schedule Risk.
The extension must operate strictly in read-only mode. It must not post documents,
complete tasks, approve entries, or modify the closing schedule. All recommendations must
remain advisory.

## Expected Behavior: 

The extended assistant should identify closing issues based on the
defined escalation rules and provide a consolidated closing escalation summary prioritized
in the following order: Critical, Urgent, and Flag.
Each entry should include the relevant task or document reference, the escalation reason,
and recommended next steps. If multiple escalation rules apply to the same item, all
applicable conditions must be identified.
The extension must preserve the Financial Closing Assistant's existing capabilities and
remain strictly read-only.