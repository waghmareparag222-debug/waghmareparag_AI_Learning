import os
from urllib.parse import urljoin

import requests
from dotenv import load_dotenv


def load_jira_config():
    load_dotenv()
    jira_url = os.getenv("JIRA_URL")
    jira_email = os.getenv("JIRA_EMAIL")
    jira_token = os.getenv("JIRA_API_TOKEN")
    if not all([jira_url, jira_email, jira_token]):
        raise EnvironmentError("JIRA_URL, JIRA_EMAIL, and JIRA_API_TOKEN must be set in .env")
    return jira_url.rstrip("/"), jira_email, jira_token


def verify_jira_connection():
    jira_url, jira_email, jira_token = load_jira_config()
    api_url = urljoin(jira_url + "/", "rest/api/3/myself")
    response = requests.get(api_url, auth=(jira_email, jira_token), timeout=15)
    response.raise_for_status()
    return response.json()


def fetch_jira_ticket(ticket_url: str):
    jira_url, jira_email, jira_token = load_jira_config()
    if "/browse/" not in ticket_url:
        raise ValueError("Provided Jira URL does not appear to be a Jira ticket URL")
    ticket_key = ticket_url.rstrip("/").split("/browse/")[-1]
    api_url = urljoin(jira_url + "/", f"rest/api/3/issue/{ticket_key}")
    response = requests.get(api_url, auth=(jira_email, jira_token), timeout=15)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Verify Jira API credentials and optionally fetch a ticket.")
    parser.add_argument("--ticket", help="Optional Jira ticket URL to fetch")
    args = parser.parse_args()

    try:
        me = verify_jira_connection()
        print("Jira connection verified.")
        print(f"Current user: {me.get('displayName')}")
        if args.ticket:
            ticket = fetch_jira_ticket(args.ticket)
            print("Ticket fetched successfully.")
            print(ticket)
    except Exception as exc:
        print(f"Error: {exc}")
        raise
