# BRD Parsing SOP

## Purpose
Extract deterministic text from BRD input files so the generation engine receives the true source material.

## Supported file types
- `.docx` — extract paragraph text from document body
- `.pdf` — extract sequential page text using `pdfplumber`

## Extraction rules
- Preserve paragraph order and headings where possible.
- Merge adjacent non-empty paragraphs with newline separators.
- Exclude empty paragraphs.
- Do not infer meaning or add summaries during extraction.

## Edge cases
- If `.docx` contains tables, only paragraph text is extracted currently.
- If `.pdf` text extraction fails for a page, that page is skipped and a warning should be logged.
- Any unsupported file type raises a clear error.

## Output
- A single raw text string representing the BRD content.
- The string is used as direct input to the LLM prompt.
