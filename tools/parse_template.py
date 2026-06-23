from pathlib import Path
from typing import List, Optional

import pandas as pd
import openpyxl

SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}


def _find_header_row_xlsx(path: str, max_rows: int = 50) -> List[str]:
    workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
    worksheet = workbook[workbook.sheetnames[0]]
    best_row: Optional[List[str]] = None
    best_count = 0

    for row in worksheet.iter_rows(min_row=1, max_row=max_rows, values_only=True):
        cells = [str(value).strip() for value in row if value not in (None, "")]
        count = len(cells)
        if count > best_count:
            best_count = count
            best_row = [str(value).strip() if value is not None else "" for value in row]

    if not best_row:
        return []

    headers = [value for value in best_row if value not in (None, "")]
    return headers


def extract_template_headers(path: str) -> List[str]:
    path_obj = Path(path)
    suffix = path_obj.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported template file type: {suffix}")
    if suffix == ".csv":
        df = pd.read_csv(path, nrows=0)
        return list(df.columns.astype(str))

    df = pd.read_excel(path, nrows=0)
    headers = list(df.columns.astype(str))
    if headers and any(h.strip() for h in headers):
        return [h for h in headers if h.strip()]

    return _find_header_row_xlsx(path)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Extract expected column headers from a test template.")
    parser.add_argument("input", help="Path to .csv or .xlsx template file")
    args = parser.parse_args()

    headers = extract_template_headers(args.input)
    for header in headers:
        print(header)
