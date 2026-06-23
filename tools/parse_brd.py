import os
from pathlib import Path
from typing import List

import docx
import pdfplumber


def extract_text_from_docx(path: str) -> str:
    doc = docx.Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def extract_text_from_pdf(path: str) -> str:
    text_parts: List[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_brd_text(path: str) -> str:
    path_obj = Path(path)
    suffix = path_obj.suffix.lower()
    if suffix == ".docx":
        return extract_text_from_docx(path)
    if suffix == ".pdf":
        return extract_text_from_pdf(path)
    raise ValueError(f"Unsupported BRD file type: {suffix}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Extract raw text from a BRD document.")
    parser.add_argument("input", help="Path to .docx or .pdf file")
    parser.add_argument("--output", help="Optional path to write extracted text")
    args = parser.parse_args()

    raw_text = extract_brd_text(args.input)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(raw_text)
    else:
        print(raw_text)
