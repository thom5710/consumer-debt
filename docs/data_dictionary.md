# Data dictionary

Every rate in this project is on a 0 to 100 scale (percent). Dollar amounts are nominal U.S. dollars.
Each table below is a dbt mart and a CSV in `outputs/tableau/`.

## How the measures differ

| Measure | Counts | Late means | Source |
|---|---|---|---|
| `pct_balance_90plus` | **dollars** of balances | 90+ days | NY Fed |
| `pct_new_serious_delinq` | **dollars** of balances that *newly* went 90+ days late (annualized flow) | 90+ days | NY Fed |
| `pct_card_delinquent`, `pct_auto_delinquent`, `pct_student_delinquent` | **people** who hold that debt | 60+ days | Urban |
| `pct_in_collections` | **people** with any credit record | any debt in collections | Urban |
| `pct_consumers_in_collections` | **people** with a third-party collection on their Equifax file | in collections | NY Fed |

The two collections measures look alike but aren't. Urban's 23.5% (Aug 2026) and the NY Fed's 4.9%
(Q3 2026) use different definitions of "in collections" and different credit files. I never put them on
one chart.

Debt-to-income (`dti_*`) is published by the Fed as a range, not a value. Treat `dti_range_rank` as an
ordered category (1 = lowest of 10 ranges). The top range has no upper bound (`dti_high` is null).

## mart_national_quarter
Grain: one row per quarter per debt type, 2003 Q1 to 2026 Q3.

| Column | Meaning |
|---|---|
| `quarter_end` | Last day of the quarter |
| `year`, `quarter` | Calendar year and quarter |
| `debt_type` | mortgage, he_revolving, auto, credit_card, student_loan, other, all |
| `debt_type_label`, `sort_order` | Display label and legend order |
| `balance_trillions` | Outstanding balance, trillions of dollars (`all` = sum of the six types) |
| `pct_balance_90plus` | % of outstanding balance that is 90+ days late (a stock) |
| `pct_new_serious_delinq` | % of balance that newly became 90+ days late, annualized (a flow; the early-warning measure) |

## mart_national_context
Grain: one row per quarter.

| Column | Meaning |
|---|---|
| `debt_service_ratio` | Required household debt payments as % of disposable income (FRED TDSP). Lags one quarter. |
| `personal_saving_rate` | Personal saving as % of disposable income, quarterly average (FRED PSAVERT). Null until all three months are out. |
| `pct_consumers_in_collections` | % of consumers with a third-party collection (NY Fed) |
| `avg_collection_amount_usd` | Average collection amount per person with one (NY Fed) |

## mart_state_year
Grain: one row per state (plus U.S., `state_fips` = '00') per year per debt type. Q4 of 2003 to 2025.

| Column | Meaning |
|---|---|
| `state_fips`, `state_abbr`, `state_name`, `census_region` | Geography |
| `year` | Year (value is as of Q4) |
| `debt_type` | auto, credit_card, mortgage, student_loan, all |
| `balance_per_capita_usd` | Balance per person with a credit file |
| `pct_balance_90plus` | % of that debt type's balance 90+ days late (null for `all`) |

## mart_state_snapshot / mart_county_snapshot
Grain: one row per state (plus U.S.) / one row per county (3,143). Urban measures are August 2026.

| Column | Meaning |
|---|---|
| `pct_in_collections` | % of people with a credit record who have any debt in collections |
| `pct_in_collections_coc` / `_white` | Same, for people living in majority-people-of-color / majority-white zip codes |
| `median_collections_usd` | Median amount in collections, among people with any |
| `pct_medical_collections` | % with medical debt in collections (see Limitations: reporting rules changed) |
| `pct_card_delinquent` | % of card holders 60+ days late |
| `pct_auto_delinquent` | % of auto/retail loan holders 60+ days late |
| `pct_student_delinquent` | % of student loan holders 60+ days late or in default |
| `pct_with_student_debt` | % of people with any student loan debt (county only) |
| `avg_household_income` | Average household income, 2024 dollars (ACS 2024 or 2020-24) |
| `income_quintile` | County's national income fifth, 1 = lowest (county only) |
| `pct_people_of_color`, `pct_uninsured`, `pct_rural` | ACS / Census context (county only for some) |
| `dti_year`, `dti_range_label`, `dti_range_rank`, `dti_low`, `dti_high` | Latest Q4 Fed debt-to-income range (county only) |
| `urban_edition` | The Urban data folder the numbers came from (e.g. `20261022-update`) |

Nulls mean the source suppressed the value (fewer than 50 people) or the place has no such communities.

## mart_dti_year
Grain: one row per state or county per year, Q4 values, 2003 to 2025.
Columns: `geo_level`, `fips`, `geo_name`, `state_abbr`, `census_region`, `year`, `dti_low`, `dti_high`,
`dti_range_label`, `dti_range_rank`.

Connecticut counties are missing after 2023 (the Fed switched the state to its new planning regions in
2025 Q1 and published none for the other quarters), so Connecticut shows blank on the county DTI map.
