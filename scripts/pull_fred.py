"""Pull national context series from FRED (Federal Reserve Bank of St. Louis).

  TDSP     Household debt service payments as a percent of disposable personal income (quarterly)
  PSAVERT  Personal saving rate (monthly)

I use the public fredgraph.csv endpoint, which needs no API key, so anyone can rerun this.

Output: data/raw/fred_<date>.parquet  long: series_id, obs_date, value
"""

from __future__ import annotations

import io
import time

import pandas as pd
import requests

from _common import RAW_DIR, TODAY, save_parquet, write_checksum

SERIES = ["TDSP", "PSAVERT"]
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"
DROP_COLUMNS: list[str] = []


def get_with_retry(url: str, tries: int = 4) -> str:
    """FRED sometimes drops a connection; retry with a short backoff before giving up."""
    for i in range(tries):
        try:
            # FRED stalls on some custom User-Agent strings, so use the library default here.
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(2 ** (i + 1))
    raise RuntimeError("unreachable")


def main() -> None:
    print("FRED")
    frames = []
    for sid in SERIES:
        text = get_with_retry(URL.format(sid))
        orig = RAW_DIR / "originals" / f"fred_{sid}_{TODAY}.csv"
        orig.parent.mkdir(parents=True, exist_ok=True)
        orig.write_text(text)
        write_checksum(orig)
        df = pd.read_csv(io.StringIO(text))
        df.columns = ["obs_date", "value"]
        df["value"] = pd.to_numeric(df["value"], errors="coerce")  # FRED uses "." for missing
        df["series_id"] = sid
        frames.append(df.dropna())
        print(f"  {sid}: {len(df)} obs, last {df['obs_date'].iloc[-1]}")
    out = pd.concat(frames, ignore_index=True)
    out["obs_date"] = pd.to_datetime(out["obs_date"]).dt.date
    save_parquet(out[["series_id", "obs_date", "value"]], "fred", DROP_COLUMNS)


if __name__ == "__main__":
    main()
