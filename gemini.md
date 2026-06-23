# Gemini — Project Constitution

## Data Schema (internal working shape)

```json
{
  "input": {
    "brd_document": "file (.docx/.pdf) | null",
    "jira_ticket_url": "string | null",
    "generic_test_suites": {
      "inbound_file_suite": "file (.csv/.xlsx)",
      "outbound_file_suite": "file (.csv/.xlsx)"
    },
    "output_template": "file (.csv/.xlsx defining required columns)"
  },
  "output": {
    "test_cases": [
      {
        "test_case_id": "string",
        "module": "string",
        "feature_type": "Inbound File | Outbound File | Database | Other",
        "test_type": "Functional - Valid | Functional - Invalid | Non-Functional",
        "precondition": "string",
        "test_steps": "string",
        "expected_result": "string",
        "traceability_ref": "string (source section/line)",
        "confidence_label": "Confirmed | Inference (low confidence) | Insufficient information to determine.",
        "priority": "string"
      }
    ],
    "clarifying_questions": ["string"]
  }
}
```

## QA Generation Rules (verbatim)

- Do NOT invent feature IDs, APIs, error codes, UI elements, or behaviors not present in the source documents.
- Do NOT assume "typical" or default system behavior.
- If a detail is inferred rather than explicitly stated, label it: `Inference (low confidence)`.
- If required information is missing or unclear, output: `Insufficient information to determine.`
- Every generated test case must be traceable to a specific section/line of the source BRD or Jira ticket.
- Both functional (valid + invalid scenarios) and non-functional test cases must be generated where the BRD provides sufficient basis.
- Integrate with live Jira API using `JIRA_URL`, `JIRA_EMAIL`, and `JIRA_API_TOKEN` from `.env` for ticket retrieval.
- Use Groq as the designated LLM for generation.
- Inbound File and Outbound File test scenarios must be incorporated whenever the BRD relates to either feature, using the attached generic test suites as the baseline pattern.
- Database validation test cases must be included wherever file-to-database or database-driven behavior is described.
- If a requirement is ambiguous or contradictory, the app must surface a clarifying question to the user rather than guessing.
