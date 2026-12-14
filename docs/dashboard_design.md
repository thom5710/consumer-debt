# Dashboard design

One Tableau Public workbook with three tabs. Each one answers part of the question. The sources don't cover the same
periods, so each chart title or caption says which data and date it uses.

## 1. Is it getting worse?

- **Share of balances newly going 90+ days late, by debt type, 2003 to Q3 2026** (card, auto, mortgage,
  student loan). This is my main trend line. It shows a change in a quarter or two, while the share of
  balances already late takes much longer. The student loan spike in 2025 is missed payments showing up on
  credit reports again after the pandemic pause ended, so part of it is a backlog rather than one bad quarter.
- **Debt payments as a share of disposable income** (FRED). It's drawn as its own chart, not as a second axis
  on the first one, because the two are different measures on different scales.

## 2. Where?

- **County map** of the share of people with debt in collections (Urban Institute, August 2026 records),
  lower 48 states. Counties with suppressed values are left out.
- **Median county share in collections by Census region.** The South stands out at about 31%, against 18 to
  20% everywhere else.

## 3. Income vs. stress

- **Scatter of counties:** average household income against share with debt in collections, colored by
  region.
- **Share in collections by county income fifth.** It falls from about 34% in the lowest-income fifth to
  about 18% in the highest. The notebook shows the same cut by debt-to-income range is flat (23 to 26%),
  which is the main finding of the project.

## Ideas for a later version

- Credit card balances 90+ days late with a reference line at the 2010 peak.
- A measure switch on the map (collections, card delinquency, debt-to-income range).
- The debt-to-income bar chart next to the income fifth chart, on the same axis.
- The gap between majority-people-of-color and majority-white neighborhoods by state.

## Data behind each tab

| Tab | CSVs in `outputs/tableau/` |
|---|---|
| Is it getting worse? | `mart_national_quarter`, `mart_national_context` |
| Where? | `mart_county_snapshot` |
| Income vs. stress | `mart_county_snapshot` |

Each CSV is a separate data source in Tableau. They're never joined, because each one has a different grain.
