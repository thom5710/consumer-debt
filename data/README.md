# Data

Nothing in `data/raw/` is committed. `make pull` rebuilds it. Every pull keeps the original file
(`data/raw/originals/`), writes a tidy parquet snapshot named `<source>_<YYYYMMDD>.parquet`, and writes a
SHA-256 checksum next to each, so every number in this repo traces back to one exact download.

| Snapshot | Source | Link | What it holds | Pulled | Size |
|---|---|---|---|---|---|
| `nyfed_national_*.parquet` | NY Fed Household Debt and Credit Report, Q3 2026 (released Nov 10, 2026) | https://www.newyorkfed.org/microeconomics/hhdc | National quarterly balances, % of balances 90+ days late, % newly 90+ late, and third-party collections, 2003 Q1 to 2026 Q3 | Dec 14, 2026 | 2,087 rows (969 KB workbook) |
| `nyfed_state_*.parquet` | NY Fed State Level Household Debt Statistics 2003-2025 (Feb 2026) | same page, `area_report_by_year.xlsx` | Per-capita balances and % of balances 90+ days late by debt type, Q4 of each year, 50 states + DC + U.S. | Dec 14, 2026 | 12,101 rows (172 KB) |
| `fed_dti_*.parquet` | Federal Reserve Enhanced Financial Accounts, household debt-to-income | https://www.federalreserve.gov/releases/z1/dataviz/household_debt/county/map/ | Debt-to-income **range** by county, metro and state, quarterly 1999 Q1 to 2025 Q4 | Dec 14, 2026 | 384,414 rows (1.3 MB zip) |
| `urban_debt_*.parquet` | Urban Institute, Debt in America (Aug 2026 credit records, updated Nov 10, 2026) | https://apps.urban.org/features/debt-interactive-map/ | Collections, medical collections, card/auto/student delinquency, plus ACS income, insurance and demographics, by county and state | Dec 14, 2026 | 178,920 rows (2.7 MB of CSVs) |
| `fred_*.parquet` | FRED, Federal Reserve Bank of St. Louis | https://fred.stlouisfed.org/series/TDSP, https://fred.stlouisfed.org/series/PSAVERT | Household debt service ratio (quarterly, to 2026 Q2) and personal saving rate (monthly, to Oct 2026) | Dec 14, 2026 | 900 rows |

`dbt/seeds/` holds small lookup files that are safe to commit (state FIPS codes and
Census regions, county names, debt-type labels, Urban metric definitions).

## What is deliberately not here

- No lender, issuer or brand data of any kind. None of the sources above has a lender field; each pull
  script still carries an empty `DROP_COLUMNS` list so that rule is visible in code.
- No CFPB complaint data (it names companies).
- No individual-level records. Every number is an aggregate for a place.

## Terms

All sources are public. NY Fed data: cite "New York Fed Consumer Credit Panel/Equifax." Federal Reserve
and FRED data are public domain. Urban Institute data: cite "Urban Institute, Debt in America: An
Interactive Map" (Braga, McKernan and Garon, 2026).
