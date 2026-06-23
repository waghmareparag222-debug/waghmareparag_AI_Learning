# Objective — Test Case Generator Application

## North Star
Generate complete, traceable functional and non-functional test cases from a 
BRD and/or Jira ticket, output as a CSV/Excel file matching a fixed column 
template — with zero invented requirements.

## In Scope
- Parse BRD documents (.docx/.pdf) and Jira tickets (URL, pasted text, or export)
- Generate functional test cases (valid + invalid scenarios)
- Generate non-functional test cases (only where BRD provides sufficient basis)
- Apply Inbound File and Outbound File generic test suites as baseline patterns
- Include database validation test cases wherever file-to-DB behavior is described
- Map all output to the exact columns of a user-supplied test suite template
- Export as downloadable CSV or .xlsx

## Out of Scope (for now)
- Automated test execution (this app generates test cases, it does not run them)
- Jira ticket creation/write-back
- Multi-language BRD support (unless specified later)

## Non-Negotiable Rules
- No invented feature IDs, APIs, error codes, UI elements, or "typical" behavior
- Every test case traceable to a specific BRD/Jira section
- Ambiguous/missing info → ask a clarifying question or output 
  "Insufficient information to determine."
- Inferred details labeled "Inference (low confidence)"

## Definition of Done
A user can upload a BRD + template + generic test suites, optionally provide 
a Jira link, and download a correctly formatted, traceable test case suite — 
with any ambiguities surfaced as questions rather than guessed.

## Out-of-Date Trigger
Revisit this file if: input file types change, output template changes, or 
a third feature type (beyond Inbound/Outbound/DB) is added to scope.