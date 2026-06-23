import json
from pathlib import Path

from parse_brd import extract_brd_text
from parse_template import extract_template_headers
from jira_handshake import fetch_jira_ticket, verify_jira_connection


def run_handshake(brd_path: str, template_path: str, jira_ticket_url: str | None = None, skip_jira: bool = False):
    print("=== Phase 2 Handshake ===")
    print("1) Extracting BRD text...")
    brd_text = extract_brd_text(brd_path)
    preview = brd_text[:1000].replace("\n", " ")
    print(f"BRD text extracted ({len(brd_text)} chars). Preview:\n{preview}\n")

    print("2) Extracting template headers...")
    headers = extract_template_headers(template_path)
    print(f"Template headers: {headers}\n")

    jira_account = None
    jira_ticket = None
    if skip_jira:
        print("3) Skipping Jira connectivity verification as requested.\n")
    else:
        print("3) Verifying Jira connectivity...")
        jira_account = verify_jira_connection()
        print(f"Jira connection verified. Current user: {jira_account.get('displayName')} ({jira_account.get('emailAddress')})\n")
        if jira_ticket_url:
            print("4) Fetching Jira ticket...")
            jira_ticket = fetch_jira_ticket(jira_ticket_url)
            print(f"Ticket fetched successfully: {jira_ticket.get('key')}\n")

    print("Phase 2 handshake completed successfully.")
    return {
        "brd_preview": preview,
        "template_headers": headers,
        "jira_account": jira_account,
        "jira_ticket": jira_ticket,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run Phase 2 handshake for BRD parse, template parse, and Jira connection.")
    parser.add_argument("brd", help="Path to BRD .docx or .pdf")
    parser.add_argument("template", help="Path to output template .csv or .xlsx")
    parser.add_argument("--jira-ticket-url", help="Optional Jira ticket URL to fetch")
    parser.add_argument("--skip-jira", action="store_true", help="Skip Jira connectivity verification")
    args = parser.parse_args()

    result = run_handshake(args.brd, args.template, args.jira_ticket_url, args.skip_jira)
    print(json.dumps(result, indent=2))
