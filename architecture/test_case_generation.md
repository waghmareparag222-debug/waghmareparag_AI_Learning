# Test Case Generation SOP

## Purpose
Define how the application uses the LLM to generate test cases from BRD and Jira source material.

## Inputs
- Raw BRD text from `tools/parse_brd.py`
- Optional Jira ticket JSON from `tools/jira_handshake.py`
- Template headers from `tools/parse_template.py`

## Rules
- Use Groq as the designated LLM.
- Embed the QA Generation Rules from `gemini.md` verbatim in the system prompt.
- Inferences are allowed only when explicitly labeled `Inference (low confidence)`.
- Insufficient or missing information must be returned as `Insufficient information to determine.`.
- Output must be valid JSON that matches the internal schema.

## Output structure
- `test_cases`: array of objects with the exact fields defined in `gemini.md`.
- `clarifying_questions`: list of strings when the source is ambiguous.

## Validation
- Parse the LLM response as JSON.
- Reject and retry if the response is not valid JSON.
- Check that every test case includes a `traceability_ref`.
