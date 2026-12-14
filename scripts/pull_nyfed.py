"""Pull the New York Fed Household Debt and Credit data.

Two files:
  * National quarterly report workbook (hhd_c_report_<YYYY>q<Q>.xlsx). The file name changes every
    quarter, so I try the most recent quarter first and step back until one exists.
  * State-level annual workbook (area_report_by_year.xlsx): one value per state per Q4, 2003 on.

Source: New York Fed Consumer Credit Panel / Equifax. Aggregates only: no lender appears anywhere.

Output:
  data/raw/nyfed_national_<date>.parquet  long: quarter_end, measure, debt_type, value, unit
  data/raw/nyfed_state_<date>.parquet     long: state_abbr, year, measure, debt_type, value, unit
"""

from __future__ import annotations

import datetime as dt

import openpyxl
import pandas as pd
import requests

from _common import HEADERS, RAW_DIR, TODAY, download, nyfed_quarter_to_date, save_parquet

BASE = "https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/xls"
DROP_COLUMNS: list[str] = []  # no lender/issuer fields exist in this source; kept for the audit trail

# Workbook sheets I use from the national report, and how to label them.
#   sheet -> (measure, unit, header_row_index)
NATIONAL_SHEETS = {
    "Page 3 Data": ("balance", "trillions_usd", 3),
    "Page 12 Data": ("pct_balance_90plus", "percent", 3),
    "Page 14 Data": ("pct_new_serious_delinq", "percent_annualized", 4),
    "Page 18 Data": ("collections", "mixed", 3),
}

# Make the debt-type labels match across sheets.
DEBT_TYPE_MAP = {
    "MORTGAGE": "mortgage", "Mortgage": "mortgage",
    "HELOC": "he_revolving", "HE Revolving": "he_revolving",
    "AUTO": "auto", "Auto Loan": "auto",
    "CC": "credit_card", "Credit Card": "credit_card",
    "STUDENT LOAN": "student_loan", "Student Loan": "student_loan",
    "OTHER": "other", "Other": "other",
    "ALL": "all", "Total": "all",
}

STATE_SHEETS = {
    # sheet: (measure, debt_type, unit)
    "population": ("panel_consumers", "all", "count"),
    "auto": ("balance_per_capita", "auto", "usd"),
    "creditcard": ("balance_per_capita", "credit_card", "usd"),
    "mortgage": ("balance_per_capita", "mortgage", "usd"),
    "studentloan": ("balance_per_capita", "student_loan", "usd"),
    "total": ("balance_per_capita", "all", "usd"),
    "auto_delinq": ("pct_balance_90plus", "auto", "percent"),
    "creditcard_delinq": ("pct_balance_90plus", "credit_card", "percent"),
    "mortgage_delinq": ("pct_balance_90plus", "mortgage", "percent"),
    "studentloan_delinq": ("pct_balance_90plus", "student_loan", "percent"),
}


def find_latest_national() -> tuple[str, str]:
    """Return (url, label) for the newest quarterly workbook that exists."""
    today = dt.date.today()
    year, q = today.year, (today.month - 1) // 3 + 1
    for _ in range(8):
        url = f"{BASE}/hhd_c_report_{year}q{q}.xlsx"
        resp = requests.head(url, headers=HEADERS, timeout=30, allow_redirects=True)
        # The site answers 200 with an HTML page for files that don't exist, so check the type too.
        if resp.status_code == 200 and "spreadsheet" in resp.headers.get("content-type", ""):
            return url, f"{year}q{q}"
        year, q = (year, q - 1) if q > 1 else (year - 1, 4)
    raise RuntimeError("No NY Fed quarterly workbook found in the last two years")


def parse_national(path) -> pd.DataFrame:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=False)
    frames = []
    for sheet, (measure, unit, header_idx) in NATIONAL_SHEETS.items():
        rows = list(wb[sheet].iter_rows(values_only=True))
        header = rows[header_idx]
        for r in rows[header_idx + 1:]:
            label = r[0]
            if not (isinstance(label, str) and ":Q" in label):
                continue
            for col, name in enumerate(header):
                if col == 0 or name is None:
                    continue
                val = r[col]
                # Page 3's Total column is an Excel formula; I recompute totals in dbt instead.
                if val is None or isinstance(val, str):
                    continue
                if measure == "collections":
                    m, u, dtype = (
                        ("pct_consumers_in_collections", "percent", "all")
                        if name.startswith("proportion")
                        else ("avg_collection_amount", "usd", "all")
                    )
                else:
                    m, u, dtype = measure, unit, DEBT_TYPE_MAP[name.strip()]
                frames.append((nyfed_quarter_to_date(label), m, dtype, float(val), u))
    return pd.DataFrame(frames, columns=["quarter_end", "measure", "debt_type", "value", "unit"])


def parse_state(path) -> pd.DataFrame:
    wb = openpyxl.load_workbook(path, read_only=True)
    out = []
    for sheet, (measure, dtype, unit) in STATE_SHEETS.items():
        rows = list(wb[sheet].iter_rows(values_only=True))
        h = next(i for i, r in enumerate(rows) if r and r[0] == "state")
        years = [int(c.split("_")[1]) if c else None for c in rows[h][1:]]
        for r in rows[h + 1:]:
            if not r or not r[0]:
                continue
            abbr = "US" if r[0] == "allUS" else r[0]
            for y, v in zip(years, r[1:]):
                if y and v is not None:
                    out.append((abbr, y, measure, dtype, float(v), unit))
    return pd.DataFrame(out, columns=["state_abbr", "year", "measure", "debt_type", "value", "unit"])


def main() -> None:
    print("NY Fed Household Debt and Credit")
    url, label = find_latest_national()
    nat_file = download(url, RAW_DIR / "originals" / f"nyfed_hhdc_{label}_{TODAY}.xlsx")
    nat = parse_national(nat_file)
    nat["release"] = label
    save_parquet(nat, "nyfed_national", DROP_COLUMNS)

    st_file = download(f"{BASE}/area_report_by_year.xlsx", RAW_DIR / "originals" / f"nyfed_state_{TODAY}.xlsx")
    save_parquet(parse_state(st_file), "nyfed_state", DROP_COLUMNS)


if __name__ == "__main__":
    main()
