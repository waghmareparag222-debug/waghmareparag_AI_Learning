# Findings

Initial discovery notes and research findings will be recorded here.

- Verified sample BRD parsing works for `.pdf` extraction using `pdfplumber`.
- Excel template headers may be offset by blank rows; parser now scans the first 50 rows to find the header row.
- Template export mapping now resolves common header aliases (e.g. "Test Case ID", "test case id") to internal field names.
- Groq prompt now requires strict JSON-only output, exact missing-data phrases, and explicit traceability references.
- Jira API credentials in `.env` were successfully validated using `tools/jira_handshake.py`.
