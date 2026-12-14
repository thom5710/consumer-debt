# How stretched are U.S. households?

## The question

Where are U.S. households most stretched by debt, what kind of debt is behind it, and is it getting worse?

Most debt coverage quotes national totals. I wanted to see which places are struggling and with which kinds of debt.

## Data

Everything here is public and aggregated by place. I didn't use any lender-level or complaint data.

| Source | What I used | Coverage | Pulled |
|---|---|---|---|
| [NY Fed Household Debt and Credit Report](https://www.newyorkfed.org/microeconomics/hhdc) | Balances and delinquency by debt type, national (quarterly) and by state (yearly) | 2003 to Q3 2026; states through 2025 | Dec 14, 2026 |
| [Federal Reserve household debt-to-income](https://www.federalreserve.gov/releases/z1/dataviz/household_debt/county/map/) | Debt-to-income range by county and state | 1999 to Q4 2025 | Dec 14, 2026 |
| [Urban Institute, Debt in America](https://apps.urban.org/features/debt-interactive-map/) | Share of people with debt in collections, card/auto/student loan delinquency, and income, by county | August 2026 credit records | Dec 14, 2026 |
| [FRED](https://fred.stlouisfed.org/series/TDSP) | Debt payments as a share of income, personal saving rate | through Q2 2026 / Oct 2026 | Dec 14, 2026 |

The source files add up to about 7 MB. [data/README.md](data/README.md) lists sizes and terms, and
[docs/data_dictionary.md](docs/data_dictionary.md) defines every field.

## Approach

The pull scripts in `scripts/` download each file as published and keep the original. They also write a dated
parquet copy and a checksum, so any number here can be traced back to a specific download.

dbt and DuckDB do the modeling. Staging cleans each source and puts every rate on the same 0 to 100 scale.
Geography comes from Census FIPS codes. The marts are at three levels: national by quarter, state by year, and a
county snapshot. 49 dbt tests check grain, keys and value ranges.

Tableau Public can't connect to a database, so the dashboard reads CSV exports of the marts.

Some decisions I made along the way:

- I didn't combine the sources into one "stress score." They count different things: NY Fed counts dollars and
  Urban counts people. They use different cutoffs (60 days late vs. 90) and different dates (August 2026 vs. Q4
  2025). A single score would hide all of that, so each chart names its own source and date instead.
- The Fed doesn't publish an exact debt-to-income ratio by county. It puts each county in one of ten ranges.
  So I map the ranges and never average them.
- For "is it getting worse," I used the share of balances that newly went 90+ days late in each quarter. The
  share that's already 90+ days late moves more slowly and shows problems later.

## Key findings

1. Card, auto and mortgage debt are all going bad faster than in 2019. Credit cards are the worst: 6.9% of
   balances a year are newly going seriously late, compared with 5.3% in 2019. 12.9% of card balances are now
   90+ days late, close to the 2010 peak of 13.7%. Even so, debt payments take 11.1% of household income, which
   is less than in 2019 (11.6%). The average household isn't stretched, but some kinds of debt are.
2. The South stands out. In the median Southern county, 31% of people with a credit record have debt in
   collections. In every other region it's 18 to 20%. In 2025, 17 states had more than 12% of card balances
   seriously late. That's more than at the 2010 peak (13 states), and in 2019 there were none.
3. Income matters much more than debt load. Counties in the lowest income fifth have a median of 34% of people
   with debt in collections, compared with 18% in the highest fifth. Across the Fed's ten debt-to-income ranges,
   the share barely moves (23 to 26%). High debt-to-income mostly shows up in places with big mortgages and
   higher incomes, and that isn't the same as being stretched.

`notebooks/01_key_findings.py` calculates every number above and saves them to
[outputs/key_numbers.md](outputs/key_numbers.md).

## Charts

Dashboard: *Tableau Public link coming soon.* It has three tabs: "Is it getting worse?", "Where?" and "Income vs. stress". I built it in Tableau Public from the CSVs in `outputs/tableau/`.

![First tab of the Tableau dashboard](outputs/figures/dashboard_preview.png)

![Share of balances newly going 90+ days late, by debt type](outputs/figures/01_national_flow_by_type.png)
![Debt in collections by county income vs. debt-to-income](outputs/figures/02_income_vs_dti.png)

## How to run it

```bash
git clone https://github.com/thom5710/consumer-debt.git
cd consumer-debt
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make all    # pull data, dbt build, export CSVs, key numbers and charts
```

It takes under a minute. The Tableau files are in `outputs/tableau/`. [docs/dashboard_design.md](docs/dashboard_design.md)
describes how the dashboard is put together. The NY Fed's next release, in February 2027, will add Q4 2026.

## Limitations and next steps

- The sources cover different periods. The credit-record data is from August 2026, debt-to-income is from Q4
  2025, and the state trends end in Q4 2025.
- These are patterns across counties, not people. More debt in collections in lower-income counties doesn't mean
  any particular low-income person has it. The race comparison is based on the makeup of each zip code, because
  the credit data has no race field.
- Medical debt is undercounted. The credit bureaus stopped reporting most medical collections in 2022 and 2023,
  so the drop reflects a reporting change, not people paying it off. I show it but don't trend it.
- Student loan reporting was paused from 2020 to 2025. The dip and the 2025 spike come from the pause and its end.
- Urban hides values based on fewer than 50 people, so 73 counties have no collections number. Connecticut has no
  county debt-to-income data after 2023.
- Next, I'd add rent burden from my cost-of-living project to see whether housing costs or debt push more people
  into collections. Once Urban publishes another edition with the same method, I'd also add a county-level trend.
