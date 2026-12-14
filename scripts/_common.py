"""Shared helpers for the pull scripts.

Every pull follows the same three steps, so a reviewer can trust any file in data/raw/:
  1. download the source file exactly as published and keep it (original format),
  2. reshape it into a tidy, typed table and write data/raw/<source>_<YYYYMMDD>.parquet,
  3. write a SHA-256 checksum next to both, so a finding can be tied to an exact download.

Nothing in this project comes from a lender or names one. Each pull script still carries an
explicit DROP_COLUMNS list (empty here, by design) so the "no lender names" rule is visible.
"""

from __future__ import annotations

import datetime as dt
import hashlib
from pathlib import Path

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"
TODAY = dt.date.today().strftime("%Y%m%d")

# A generic client name. No personal details go to outside services.
HEADERS = {"User-Agent": "household-debt-stress/1.0 (public-data research script)"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_checksum(path: Path) -> None:
    Path(f"{path}.sha256").write_text(f"{sha256(path)}  {path.name}\n")


def download(url: str, dest: Path) -> Path:
    """Download url to dest (original format) and write its checksum."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(url, headers=HEADERS, timeout=120)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    write_checksum(dest)
    print(f"  downloaded {url} -> {dest.relative_to(REPO_ROOT)} ({len(resp.content):,} bytes)")
    return dest


def save_parquet(df: pd.DataFrame, source: str, drop_columns: list[str]) -> Path:
    """Drop any banned columns, stamp the pull date, and write the tidy parquet snapshot."""
    df = df.drop(columns=[c for c in drop_columns if c in df.columns])
    df["pulled_on"] = dt.date.today()
    out = RAW_DIR / f"{source}_{TODAY}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    write_checksum(out)
    print(f"  wrote {out.relative_to(REPO_ROOT)}: {len(df):,} rows x {df.shape[1]} cols")
    return out


def nyfed_quarter_to_date(label: str) -> dt.date:
    """NY Fed labels quarters like '26:Q3'. Return the last day of that quarter."""
    yy, q = label.strip().split(":Q")
    year = 2000 + int(yy)
    month = int(q) * 3
    return (pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)).date()
