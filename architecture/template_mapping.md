# Template Mapping SOP

## Purpose
Map generated test cases to the exact columns of the user-supplied output template.

## Inputs
- Generated test case objects
- Template header list extracted from the uploaded template

## Mapping strategy
- Preserve template order exactly.
- For each template column, use the corresponding field from the generated test case object.
- If the generated object lacks a required column, fill the column with an empty string.
- Do not add extra columns beyond those present in the template.

## Notes
- Template columns may not exactly match internal field names. Future improvements should support a configurable column mapping layer.
- Current implementation assumes the uploaded template includes the headers that directly match generated field names.
