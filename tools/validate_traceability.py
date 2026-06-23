import json
from typing import List


def check_traceability(test_cases: List[dict]) -> List[str]:
    issues = []
    for idx, case in enumerate(test_cases, start=1):
        ref = case.get("traceability_ref", "")
        if not ref or str(ref).strip() == "":
            issues.append(f"Row {idx}: missing traceability_ref")
        if case.get("confidence_label") not in ["Confirmed", "Inference (low confidence)", "Insufficient information to determine."]:
            issues.append(f"Row {idx}: invalid confidence_label '{case.get('confidence_label')}'")
    return issues


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Validate traceability fields in generated test cases.")
    parser.add_argument("input", help="Path to generated test cases JSON file")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        payload = json.load(f)

    issues = check_traceability(payload.get("test_cases", []))
    if issues:
        print("Traceability issues found:")
        for issue in issues:
            print("-", issue)
    else:
        print("No traceability issues found.")
