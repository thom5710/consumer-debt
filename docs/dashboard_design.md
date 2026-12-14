# Dashboard design

One Tableau Public workbook with three tabs. Each one answers part of the question. Every chart lists its
source and date, because the sources don't cover the same periods.

## 1. Is it getting worse?

- **Share of balances newly going 90+ days late, by debt type, 2003 to Q3 2026.** This is my main trend
  line. It shows a change in a quarter or two, while the share of balances already late takes much longer.
- **Share of credit card balances 90+ days late**, with a reference line at the 2010 peak (13.7%).
- **Debt payments as a share of disposable income** (FRED). It's drawn as its own chart, not as a second axis
  on the first one, because the two are different measures on different scales.

Each debt type has one color across every sheet: card `#257de0`, student loan `#f47230`, auto `#00b894`,
mortgage `#f2a600`. Lines are labeled where they end, so the colors aren't the only way to tell them apart.

## 2. Where?

- **County map** with a switch for the measure shown: share with debt in collections, credit card
  delinquency, or debt-to-income range. All three use one blue scale, from light to dark. Debt-to-income is
  colored by its range number (1 to 10) and labeled with the range itself. Gray counties either had their
  values suppressed (fewer than 50 people) or weren't published.
- **12 states with the highest card delinquency**, shown as small multiples from 2003 to 2025. The panels
  share one y-axis and each has a gray national line.
- **Median county share in collections by Census region.** Clicking the map filters this chart.

## 3. Income vs. stress

- **Scatter of counties:** average household income (log scale) against share with debt in collections.
  Southern counties are highlighted.
- **Two bar charts with the same y-axis.** One shows the share in collections by county income fifth, the
  other by debt-to-income range. The first slopes down steeply and the second is flat. That contrast is the
  main finding of the project.
- **Gap by neighborhood makeup.** For each state, a dot for majority-people-of-color zip codes and a dot for
  majority-white zip codes, joined by a line. It's labeled as neighborhood makeup, because the credit data
  doesn't record race.

## Data behind each tab

| Tab | CSVs in `outputs/tableau/` |
|---|---|
| Is it getting worse? | `mart_national_quarter`, `mart_national_context` |
| Where? | `mart_county_snapshot`, `mart_state_year` |
| Income vs. stress | `mart_county_snapshot`, `mart_state_snapshot` |

Each CSV is a separate data source in Tableau. They're never joined, because each one has a different grain.
