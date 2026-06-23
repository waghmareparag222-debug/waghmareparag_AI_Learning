import json
from pathlib import Path
from typing import List

import pandas as pd

INTERNAL_FIELD_NAMES = {
    "test_case_id": ["test case id", "testcase id", "id"],
    "module": ["module", "module name"],
    "feature_type": ["feature type", "feature_type"],
    "test_type": ["test type", "test_type"],
    "precondition": ["precondition", "pre conditions", "pre-condition", "pre conditions"],
    "test_steps": ["test steps", "test_steps"],
    "expected_result": ["expected result", "expected results", "expected_result"],
    "traceability_ref": ["traceability ref", "traceability reference", "traceability_ref"],
    "confidence_label": ["confidence label", "confidence_label", "confidence"],
    "priority": ["priority"]
}


def normalize_header(value: str) -> str:
    return " ".join(value.strip().lower().replace("_", " ").split())


def find_internal_field_for_header(header: str) -> str | None:
    normalized = normalize_header(header)
    for internal, aliases in INTERNAL_FIELD_NAMES.items():
        if normalized == internal.replace("_", " "):
            return internal
        if normalized in [normalize_header(alias) for alias in aliases]:
            return internal
    return None


def map_test_cases_to_columns(test_cases: List[dict], columns: List[str]) -> pd.DataFrame:
    rows = []
    for case in test_cases:
        row = {}
        for col in columns:
            internal_field = find_internal_field_for_header(col)
            if internal_field and internal_field in case:
                row[col] = case.get(internal_field, "")
            else:
                row[col] = case.get(col, "")
        rows.append(row)
    return pd.DataFrame(rows, columns=columns)


def write_csv(df: pd.DataFrame, path: str) -> None:
    df.to_csv(path, index=False, encoding="utf-8")


def write_excel(df: pd.DataFrame, path: str) -> None:
    df.to_excel(path, index=False)


def export_test_cases(test_cases: List[dict], template_path: str, output_path: str) -> None:
    template_headers = pd.read_excel(template_path, nrows=0).columns.astype(str).tolist()
    df = map_test_cases_to_columns(test_cases, template_headers)
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() == ".csv":
        write_csv(df, output_path)
    else:
        write_excel(df, output_path)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Export generated test cases to CSV or Excel using a template.")
    parser.add_argument("generated_json", help="Path to generated test cases JSON file")
    parser.add_argument("template", help="Path to CSV/XLSX template file")
    parser.add_argument("output", help="Output path for CSV or XLSX file")
    args = parser.parse_args()

    with open(args.generated_json, "r", encoding="utf-8") as f:
        payload = json.load(f)

    test_cases = payload.get("test_cases", [])
    export_test_cases(test_cases, args.template, args.output)
    print(f"Exported test cases to {args.output}")
