"""Pull the Federal Reserve's household debt-to-income ratios by county, metro area and state.

Source: Federal Reserve Board, Enhanced Financial Accounts (Z.1 data visualization).
https://www.federalreserve.gov/releases/z1/dataviz/household_debt/county/map/

Important: the Fed does NOT publish an exact ratio per county. Each area-quarter is placed in a
range (low, high], for example 1.58 to 1.82. The top range has no upper bound. So downstream,
DTI is treated as an ordered category, never as a number to average or rank precisely.

Output: data/raw/fed_dti_<date>.parquet
  geo_level ('county' | 'msa' | 'state'), geo_code, year, qtr, dti_low, dti_high
"""

from __future__ import annotations

import zipfile

import pandas as pd

from _common import RAW_DIR, TODAY, download, save_parquet

URL = "https://www.federalreserve.gov/releases/z1/dataviz/download/zips/household-debt.zip"
DROP_COLUMNS: list[str] = []  # household aggregates only; no lender fields

FILES = {
    "county": ("household-debt-by-county.csv", "area_fips", 5),
    "msa": ("household-debt-by-msa.csv", "cbsa", 5),
    "state": ("household-debt-by-state.csv", "state_fips", 2),
}


def main() -> None:
    print("Federal Reserve household debt-to-income")
    zpath = download(URL, RAW_DIR / "originals" / f"fed_household_debt_{TODAY}.zip")
    frames = []
    with zipfile.ZipFile(zpath) as z:
        for level, (name, code_col, width) in FILES.items():
            # Read codes as text so leading zeros survive (01001, not 1001).
            df = pd.read_csv(z.open(name), dtype={code_col: str})
            df = df.rename(columns={code_col: "geo_code", "low": "dti_low", "high": "dti_high"})
            df["geo_code"] = df["geo_code"].str.zfill(width)
            df["geo_level"] = level
            frames.append(df[["geo_level", "geo_code", "year", "qtr", "dti_low", "dti_high"]])
    save_parquet(pd.concat(frames, ignore_index=True), "fed_dti", DROP_COLUMNS)


if __name__ == "__main__":
    main()
