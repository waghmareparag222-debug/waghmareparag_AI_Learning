import json
import os
import sys
from pathlib import Path

current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(project_root))

from parse_brd import extract_brd_text
from parse_template import extract_template_headers
from generate_test_cases import generate_test_cases
from export_csv_xlsx import export_test_cases
from jira_handshake import fetch_jira_ticket, verify_jira_connection


def load_jira_ticket_text(ticket_url: str) -> str:
    ticket = fetch_jira_ticket(ticket_url)
    return json.dumps(ticket)


def run_phase3(brd_path: str, template_path: str, jira_ticket_url: str | None, output_path: str):
    brd_text = extract_brd_text(brd_path)
    headers = extract_template_headers(template_path)

    jira_text = None
    if jira_ticket_url:
        verify_jira_connection()
        jira_text = load_jira_ticket_text(jira_ticket_url)

    generated = generate_test_cases(brd_text, jira_text, headers)

    temp_json = Path(output_path).with_suffix(".json")
    temp_json.parent.mkdir(parents=True, exist_ok=True)
    with open(temp_json, "w", encoding="utf-8") as f:
        json.dump(generated, f, indent=2)

    export_test_cases(generated.get("test_cases", []), template_path, output_path)
    print(f"Phase 3 completed. Output written to {output_path}")
    return generated


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run Phase 3 generation to produce mapped test cases and export them.")
    parser.add_argument("brd", help="Path to BRD .docx or .pdf")
    parser.add_argument("template", help="Path to CSV/XLSX template file")
    parser.add_argument("output", help="Path to output CSV or XLSX file")
    parser.add_argument("--jira-ticket-url", help="Optional Jira ticket URL to include Jira content")
    args = parser.parse_args()

    run_phase3(args.brd, args.template, args.jira_ticket_url, args.output)
