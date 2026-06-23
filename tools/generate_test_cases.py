import json
import os
import time
from typing import Any

import requests
from dotenv import load_dotenv


def load_groq_config():
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError("GROQ_API_KEY must be set in .env")
    return api_key


def build_groq_prompt(brd_text: str, jira_text: str | None, template_headers: list[str]) -> str:
    system = (
        "You are a senior QA functional test engineer. Generate complete, traceable test cases "
        "from the provided BRD and Jira content. Do not invent requirements. If information is missing, use exactly 'Insufficient information to determine.' "
        "Label any inferred detail as 'Inference (low confidence)'. All output must be valid JSON only, with no explanation text."
    )
    schema = {
        "test_cases": [
            {
                "test_case_id": "string",
                "module": "string",
                "feature_type": "Inbound File | Outbound File | Database | Other",
                "test_type": "Functional - Valid | Functional - Invalid | Non-Functional",
                "precondition": "string",
                "test_steps": "string",
                "expected_result": "string",
                "traceability_ref": "string",
                "confidence_label": "Confirmed | Inference (low confidence) | Insufficient information to determine.",
                "priority": "string"
            }
        ],
        "clarifying_questions": ["string"]
    }
    return (
        f"{system}\n\n"
        "Use these exact output field names and JSON structure. If any field cannot be determined from the inputs, use 'Insufficient information to determine.' for that field. "
        "Include a traceability_ref for each test case tied to a source section, heading, or line.\n\n"
        f"BRD TEXT:\n{brd_text}\n\n"
        f"JIRA TEXT:\n{jira_text or 'None'}\n\n"
        f"TEMPLATE HEADERS:\n{json.dumps(template_headers, indent=2)}\n\n"
        f"OUTPUT SCHEMA:\n{json.dumps(schema, indent=2)}\n"
    )


def call_groq(prompt_text: str) -> dict[str, Any]:
    api_key = load_groq_config()
    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    url = f"{base_url.rstrip('/')}/responses"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "input": prompt_text,
        "max_output_tokens": 3000,
        "temperature": 0.0,
        "top_p": 1.0,
    }
    backoff = 1
    for attempt in range(1, 5):
        response = requests.post(url, json=payload, headers=headers, timeout=120)
        if response.status_code == 429:
            if attempt == 4:
                raise requests.HTTPError(
                    f"Groq rate limit exceeded after {attempt} attempts: {response.status_code} {response.text}",
                    response=response,
                )
            time.sleep(backoff)
            backoff *= 2
            continue
        if response.status_code >= 400:
            raise requests.HTTPError(
                f"Groq request failed: {response.status_code} {response.text}",
                response=response,
            )
        return response.json()
    raise RuntimeError("Groq request failed after retries")


def _extract_text_from_output_item(item: dict[str, Any]) -> str | None:
    if not isinstance(item, dict):
        return None
    if isinstance(item.get("text"), str):
        return item["text"]
    content = item.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                return part["text"]
    return None


def _extract_json_from_text(text: str, root_key: str = "test_cases") -> str | None:
    try:
        return json.dumps(json.loads(text))
    except json.JSONDecodeError:
        pass

    start = text.find(f'"{root_key}"')
    if start == -1:
        start = text.find(root_key)
        if start == -1:
            return None
    brace_start = text.rfind("{", 0, start)
    if brace_start == -1:
        brace_start = text.find("{", start)
        if brace_start == -1:
            return None

    depth = 0
    for index in range(brace_start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                candidate = text[brace_start:index + 1]
                try:
                    json.loads(candidate)
                    return candidate
                except json.JSONDecodeError:
                    continue
    return None


def parse_generation_response(response: dict[str, Any]) -> dict[str, Any]:
    if "output" in response and isinstance(response["output"], list) and response["output"]:
        # Prefer the assistant/message response that contains JSON
        for item in response["output"]:
            text = _extract_text_from_output_item(item)
            if not text:
                continue
            if item.get("type") in ("message", "assistant"):
                json_text = _extract_json_from_text(text)
                if json_text:
                    return json.loads(json_text)
        # Fallback: try any output item text
        for item in response["output"]:
            text = _extract_text_from_output_item(item)
            if not text:
                continue
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                json_text = _extract_json_from_text(text)
                if json_text:
                    return json.loads(json_text)
    if "choices" in response and response["choices"]:
        content = response["choices"][0].get("message", {}).get("content") or response["choices"][0].get("text")
        if isinstance(content, str):
            json_text = _extract_json_from_text(content)
            if json_text:
                return json.loads(json_text)
    if isinstance(response.get("text"), str):
        json_text = _extract_json_from_text(response["text"])
        if json_text:
            return json.loads(json_text)
    raise ValueError("Unable to parse JSON from LLM response")


def generate_test_cases(brd_text: str, jira_text: str | None, template_headers: list[str]) -> dict[str, Any]:
    prompt_payload = build_groq_prompt(brd_text, jira_text, template_headers)
    response = call_groq(prompt_payload)
    return parse_generation_response(response)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate test cases with Groq from BRD and Jira content.")
    parser.add_argument("brd_text", help="Path to text file containing BRD content")
    parser.add_argument("template_headers", help="Path to JSON file containing template headers")
    parser.add_argument("--jira_text", help="Path to text file containing Jira content", default=None)
    parser.add_argument("--output", help="Path to write JSON output", default=".tmp/generated_test_cases.json")
    args = parser.parse_args()

    with open(args.brd_text, "r", encoding="utf-8") as f:
        brd_text = f.read()
    jira_text = None
    if args.jira_text:
        with open(args.jira_text, "r", encoding="utf-8") as f:
            jira_text = f.read()
    with open(args.template_headers, "r", encoding="utf-8") as f:
        template_headers = json.load(f)

    output = generate_test_cases(brd_text, jira_text, template_headers)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"Generated test cases written to {args.output}")
