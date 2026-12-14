"""Pull the Urban Institute's "Debt in America" county and state data.

Source: Urban Institute, Debt in America: An Interactive Map (https://apps.urban.org/features/debt-interactive-map/)
Built from a 4% sample of de-identified credit bureau records (August 2026) plus ACS context.
See the technical appendix: .../downloadable-docs/debt_interactive_technical_appendix_2026.pdf

The map loads its CSVs from a dated folder (for example data/20261022-update/). I read the folder name
out of the map's own JavaScript, so a new edition is picked up automatically, and I record it.

Shares in these files are fractions (0.27 = 27%). I keep them as published here and convert to
percent in dbt staging, so the raw file stays identical to the source.

Output: data/raw/urban_debt_<date>.parquet  long: geo_level, geo_code, metric, community, value, edition
"""

from __future__ import annotations

import re

import pandas as pd
import requests

from _common import HEADERS, RAW_DIR, TODAY, download, save_parquet

MAP = "https://apps.urban.org/features/debt-interactive-map/"
APPENDIX = MAP + "downloadable-docs/debt_interactive_technical_appendix_2026.pdf"
DROP_COLUMNS: list[str] = []  # credit-bureau aggregates by place; no lender fields
TABS = ["overall", "medical", "auto", "student"]  # "youth" is state-only; left out of scope

ID_COLS = {"county", "id", "abbr", "state", "state_id"}


def edition_folder() -> str:
    js = requests.get(MAP + "js/minified-main.js", headers=HEADERS, timeout=60).text
    m = re.search(r'pathFiles="(data/[^"]+/)"', js)
    if not m:
        raise RuntimeError("Could not find the data folder in the map's JavaScript; check the site.")
    return m.group(1)


def melt(df: pd.DataFrame, level: str, tab: str) -> pd.DataFrame:
    # Both files key places by 'id': county FIPS, or state FIPS with 'USA' for the national row.
    df = df.rename(columns={"id": "geo_code"})
    value_cols = [c for c in df.columns if c not in ID_COLS | {"geo_code"}]
    long = df.melt(id_vars=["geo_code"], value_vars=value_cols, var_name="column", value_name="value")
    # Columns end in _com_col (communities of color) or _white (majority-white); otherwise all.
    long["community"] = "all"
    long.loc[long["column"].str.endswith("_com_col"), "community"] = "communities_of_color"
    long.loc[long["column"].str.endswith("_white"), "community"] = "majority_white"
    long["metric"] = long["column"].str.replace(r"_(com_col|white)$", "", regex=True)
    long["value"] = pd.to_numeric(long["value"], errors="coerce")  # "NA" -> null (suppressed, <50 people)
    long["geo_level"] = level
    long["tab"] = tab
    return long.drop(columns="column")


def main() -> None:
    print("Urban Institute Debt in America")
    folder = edition_folder()
    print(f"  edition folder: {folder}")
    download(APPENDIX, RAW_DIR / "originals" / f"urban_technical_appendix_{TODAY}.pdf")
    frames = []
    for tab in TABS:
        for level, prefix in [("county", "county_"), ("state", "state_national_")]:
            path = download(MAP + folder + f"{prefix}{tab}.csv",
                            RAW_DIR / "originals" / f"urban_{prefix}{tab}_{TODAY}.csv")
            df = pd.read_csv(path, dtype=str)
            frames.append(melt(df, level, tab))
    out = pd.concat(frames, ignore_index=True)
    # The same metric (e.g. medcoll, household_income_avg) appears on several tabs; keep one copy.
    out = out.drop_duplicates(subset=["geo_level", "geo_code", "metric", "community"])
    out["edition"] = folder.strip("/").split("/")[-1]
    save_parquet(out, "urban_debt", DROP_COLUMNS)


if __name__ == "__main__":
    main()
