"""Export the dbt marts to CSV for Tableau Public.

Tableau Public can't connect to a DuckDB file, so the dashboard reads these CSVs instead.
They're small (a few MB in total), contain only aggregate public data, and are committed to the
repo so anyone can open the workbook without running the pipeline.
"""

from pathlib import Path

import duckdb

REPO_ROOT = Path(__file__).resolve().parents[1]
DB = REPO_ROOT / "data" / "household_debt.duckdb"
OUT = REPO_ROOT / "outputs" / "tableau"

MARTS = [
    "mart_national_quarter",
    "mart_national_context",
    "mart_state_year",
    "mart_state_snapshot",
    "mart_county_snapshot",
    "mart_dti_year",
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    for mart in MARTS:
        path = OUT / f"{mart}.csv"
        # FIPS codes are text with leading zeros; CSV keeps them as written ("01001").
        # Sorted so a rerun on the same data produces an identical file (clean git diffs).
        con.sql(f"copy (select * from {mart} order by all) to '{path}' (header, delimiter ',')")
        n = con.sql(f"select count(*) from {mart}").fetchall()[0][0]
        print(f"  {path.relative_to(REPO_ROOT)}: {n:,} rows")


if __name__ == "__main__":
    main()
