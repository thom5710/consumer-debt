"""Key findings and preview charts.

Reads the dbt marts only (never the raw files), computes the numbers quoted in the README,
and saves three preview PNGs to outputs/figures/. The Tableau dashboard is the main output;
these charts let the README stand on its own and give me a check on the dashboard's numbers.

Run from the repo root:  python notebooks/01_key_findings.py
"""

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
FIG = REPO / "outputs" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(REPO / "data" / "household_debt.duckdb"), read_only=True)


def df(sql: str):
    return con.sql(sql).df()


# Shared chart styling: thin marks, recessive axes, one hue per debt type in a fixed order.
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = {"credit_card": "#257de0", "student_loan": "#f47230", "auto": "#00b894", "mortgage": "#f2a600"}
LABELS = {"credit_card": "Credit card", "student_loan": "Student loan", "auto": "Auto loan", "mortgage": "Mortgage"}
ONE = "#257de0"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
})


def finish(ax, title, subtitle, source, path):
    ax.set_title(title, loc="left", fontsize=13, color=INK, pad=24, fontweight="bold")
    ax.text(0, 1.02, subtitle, transform=ax.transAxes, color=INK2, fontsize=10)
    ax.figure.text(0.01, 0.01, source, color=INK2, fontsize=8)
    ax.figure.tight_layout(rect=(0, 0.06, 1, 1))
    ax.figure.savefig(path, dpi=200)
    plt.close(ax.figure)
    print(f"  saved {path.relative_to(REPO)}")


# ---------------------------------------------------------------------------
# Finding 1: is it getting worse? National flow into serious delinquency, by debt type.
# ---------------------------------------------------------------------------
nat = df("""
    select quarter_end, debt_type, pct_new_serious_delinq, pct_balance_90plus
    from mart_national_quarter
    where debt_type in ('credit_card','student_loan','auto','mortgage')
    order by quarter_end
""")
latest_q = nat["quarter_end"].max()
card = nat[nat.debt_type == "credit_card"].set_index("quarter_end")
card_now = card.loc[latest_q, "pct_balance_90plus"]
card_peak = card["pct_balance_90plus"].max()
card_peak_q = card["pct_balance_90plus"].idxmax()
ctx = df("select * from mart_national_context order by quarter_end")
dsr = ctx.dropna(subset=["debt_service_ratio"]).iloc[-1]
dsr_2019 = ctx[ctx.year == 2019]["debt_service_ratio"].mean()

fig, ax = plt.subplots(figsize=(9, 5))
for dt, color in SERIES.items():
    s = nat[nat.debt_type == dt]
    ax.plot(s.quarter_end, s.pct_new_serious_delinq, color=color, linewidth=2)
    last = s.iloc[-1]
    ax.annotate(f"{LABELS[dt]} {last.pct_new_serious_delinq:.1f}%", (last.quarter_end, last.pct_new_serious_delinq),
                xytext=(6, 0), textcoords="offset points", va="center", color=INK, fontsize=9)
ax.set_ylabel("% of balances newly 90+ days late (annualized)")
ax.set_xlim(nat.quarter_end.min(), latest_q + (latest_q - nat.quarter_end.min()) * 0.2)
ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(4, month=1, day=1))
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
finish(ax, "Card, auto and mortgage debt are going bad faster than in 2019",
       "Share of each debt type's balances that newly went seriously delinquent, U.S., 2003 to Q3 2026",
       "Source: New York Fed Consumer Credit Panel/Equifax, Household Debt and Credit Report Q3 2026.\n"
       "Student loan reporting was paused 2020-2025, so the drop and the 2025 spike reflect the pause and its end.",
       FIG / "01_national_flow_by_type.png")

# ---------------------------------------------------------------------------
# Finding 2: where? Income, not debt-to-income, tracks distress across counties.
# ---------------------------------------------------------------------------
quint = df("""
    select income_quintile, median(pct_in_collections) as coll,
           min(avg_household_income) as lo, max(avg_household_income) as hi, count(*) as n
    from mart_county_snapshot where income_quintile is not null group by 1 order by 1
""")
dti = df("""
    select dti_range_rank, dti_range_label, median(pct_in_collections) as coll, count(*) as n
    from mart_county_snapshot where dti_range_label is not null group by 1, 2 order by 1
""")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
ax = axes[0]
xl = [f"${lo/1000:.0f}k-{hi/1000:.0f}k" for lo, hi in zip(quint.lo, quint.hi)]
ax.bar(range(5), quint.coll, color=ONE, width=0.7)
for i, v in enumerate(quint.coll):
    ax.text(i, v + 0.6, f"{v:.0f}%", ha="center", color=INK, fontsize=9)
ax.set_xticks(range(5), xl, fontsize=8)
ax.set_xlabel("County average household income, fifths")
ax.set_ylabel("Median county: % of residents with debt in collections")
ax.set_title("By income: a clear slope", loc="left", fontsize=11, color=INK)
ax = axes[1]
ax.bar(range(len(dti)), dti.coll, color=ONE, width=0.7)
ax.set_xticks(range(len(dti)), [l.replace(" to ", "-").replace(" and up", "+") for l in dti.dti_range_label],
              fontsize=7, rotation=45)
ax.set_xlabel("County household debt-to-income range (Fed, Q4 2025)")
ax.set_title("By debt-to-income: flat", loc="left", fontsize=11, color=INK)
fig.suptitle("Low income, not high debt, is what goes with debt in collections", x=0.01, ha="left",
             fontsize=13, fontweight="bold", color=INK)
fig.text(0.01, 0.01, "Sources: Urban Institute, Debt in America (Aug 2026 credit records; ACS 2020-24 income); "
         "Federal Reserve Enhanced Financial Accounts. 3,070 counties with published values.", color=INK2, fontsize=8)
fig.tight_layout(rect=(0, 0.03, 1, 0.95))
fig.savefig(FIG / "02_income_vs_dti.png", dpi=200)
plt.close(fig)
print("  saved outputs/figures/02_income_vs_dti.png")

# ---------------------------------------------------------------------------
# Finding 3: the South, and the gap inside places.
# ---------------------------------------------------------------------------
region = df("""
    select census_region, median(pct_in_collections) as coll, count(*) as n
    from mart_county_snapshot where pct_in_collections is not null group by 1 order by coll desc
""")
gap = df("""
    select count(*) as n,
           count(*) filter (where pct_in_collections_coc > pct_in_collections_white) as coc_higher,
           median(pct_in_collections_coc - pct_in_collections_white) as med_gap
    from mart_county_snapshot
    where pct_in_collections_coc is not null and pct_in_collections_white is not null
""").iloc[0]
states_over12 = df("""
    select year, count(*) filter (where pct_balance_90plus > 12) as n
    from mart_state_year where debt_type = 'credit_card' and state_abbr <> 'US' group by 1 order by 1
""").set_index("year")["n"]
r = df("select corr(pct_in_collections, avg_household_income) as r from mart_county_snapshot").iloc[0, 0]
us = df("select * from mart_state_snapshot where state_fips = '00'").iloc[0]

fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(region.census_region[::-1], region.coll[::-1], color=ONE, height=0.6)
for y, v in enumerate(region.coll[::-1]):
    ax.text(v + 0.4, y, f"{v:.0f}%", va="center", color=INK, fontsize=9)
ax.set_xlabel("Median county: % of residents with debt in collections")
ax.grid(axis="y", visible=False)
finish(ax, "Southern counties carry far more debt in collections",
       "Median county by Census region, August 2026",
       "Source: Urban Institute, Debt in America (August 2026 credit bureau records).",
       FIG / "03_collections_by_region.png")

# ---------------------------------------------------------------------------
# Write the numbers the README quotes, so every figure in the text traces back to code.
# ---------------------------------------------------------------------------
south = region.set_index("census_region").coll
lines = [
    "# Key numbers (generated by notebooks/01_key_findings.py; do not edit by hand)",
    "",
    f"- Latest NY Fed quarter: {latest_q:%Y-%m-%d}",
    f"- Card balances 90+ days late: {card_now:.1f}% now vs. peak {card_peak:.1f}% "
    f"({card_peak_q.year} Q{(card_peak_q.month - 1) // 3 + 1})",
    f"- States with >12% of card balances 90+ late: {states_over12.get(2010, 0)} in 2010, "
    f"{states_over12.get(2019, 0)} in 2019, {states_over12.iloc[-1]} in {states_over12.index[-1]}",
    f"- Debt service ratio: {dsr.debt_service_ratio:.1f}% ({dsr.quarter_end:%Y-%m}) vs {dsr_2019:.1f}% avg 2019",
    f"- U.S. share with any debt in collections (Urban, Aug 2026): {us.pct_in_collections:.1f}%",
    f"- Median county collections share by region: " + ", ".join(f"{k} {v:.1f}%" for k, v in south.items()),
    f"- Median county collections share by income fifth (low to high): "
    + ", ".join(f"{v:.1f}%" for v in quint.coll),
    f"- Median county collections share by DTI range (low to high): "
    + ", ".join(f"{v:.1f}%" for v in dti.coll),
    f"- County correlation, collections share vs average income: r = {r:.2f}",
    f"- Counties with both community types: {int(gap.n)}; communities of color higher in {int(gap.coc_higher)}; "
    f"median gap {gap.med_gap:.1f} points",
]
(REPO / "outputs" / "key_numbers.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
