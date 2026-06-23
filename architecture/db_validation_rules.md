# Database Validation Rules SOP

## Purpose
Define when and how database validation test cases should be generated.

## Rules
- Generate DB validation cases only when the BRD or Jira content explicitly describes file-to-database behavior or database-driven processing.
- Do not add database test cases for generic UI actions unless the document mentions persistence, storage, or record creation.
- Include traceability references to the exact BRD/Jira section that describes the database behavior.

## Example triggers
- "store file uploads in database"
- "validate database record count"
- "persist transaction details"
- "retrieve from database"

## Output
- `feature_type` should be `Database` when database validation applies.
- `test_steps` and `expected_result` should explicitly mention the source database object or persistence behavior.
