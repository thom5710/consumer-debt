"""Headline graphic for the top of the README (4:5 portrait, sized for LinkedIn).

Reads the Tableau extracts in outputs/tableau/ (written by the dbt build),
so it runs without re-pulling NY Fed or Urban Institute data.

Usage: python scripts/headline_card.py
"""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAB = ROOT / "outputs" / "tableau"
OUT = ROOT / "outputs" / "figures" / "headline_card.png"

# Light, muted palette shared by all my portfolio headline graphics.
BG, INK, INK2, GRID = "#fafaf7", "#1a1a1a", "#5f5f5a", "#e3e2dc"
WARM, CONTEXT, TRACK = "#c0623a", "#a3a29c", "#e8e7e1"
plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
# Student loans are left off: late payments weren't reported during the 2020-2024 pause.
LINES = [("credit_card", "Credit card"), ("auto", "Auto loan"), ("mortgage", "Mortgage")]


def main():
    nat = pd.read_csv(TAB / "mart_national_quarter.csv", parse_dates=["quarter_end"])
    late = nat.pivot(index="quarter_end", columns="debt_type", values="pct_balance_90plus")
    card = late["credit_card"]
    peak_q = card.idxmax()
    county = pd.read_csv(TAB / "mart_county_snapshot.csv", dtype={"county_fips": str})
    region = county.groupby("census_region")["pct_in_collections"].median()
    others = region.drop("South")
    by_income = county.groupby("income_quintile")["pct_in_collections"].median()

    fig = plt.figure(figsize=(7.2, 9), dpi=200, facecolor=BG)
    fig.text(0.06, 0.955, "Late credit card debt is nearly", fontsize=19, color=INK, fontweight="bold")
    fig.text(0.06, 0.925, "back to its 2010 peak", fontsize=19, color=INK, fontweight="bold")
    fig.text(0.06, 0.895, f"U.S. household debt, 2003 to Q{card.index[-1].quarter} {card.index[-1].year}",
             fontsize=10.5, color=INK2)

    fig.text(0.06, 0.815, f"{card.iloc[-1]:.1f}%", fontsize=40, color=INK, fontweight="bold")
    fig.text(0.06, 0.795, f"of card balances are 90+ days late\n(peak: {card.max():.1f}% in {peak_q.year})",
             fontsize=10, color=INK, va="top")
    fig.text(0.54, 0.815, f"{region['South']:.0f}%", fontsize=40, color=INK, fontweight="bold")
    fig.text(0.54, 0.795, "of people have debt in collections in\nthe typical Southern county "
             f"({others.min():.0f}–{others.max():.0f}% elsewhere)", fontsize=10, color=INK, va="top")

    # Main chart: share of balances 90+ days late, credit cards highlighted.
    fig.text(0.06, 0.715, "Card balances are back near their worst", fontsize=13, color=INK, fontweight="bold")
    fig.text(0.06, 0.695, "Share of balances 90+ days late, by type of debt", fontsize=8.5, color=INK2)
    ax = fig.add_axes([0.08, 0.43, 0.74, 0.245], facecolor=BG)
    for key, label in LINES[::-1]:
        s = late[key].dropna()
        hot = key == "credit_card"
        ax.plot(s.index, s.values, color=WARM if hot else CONTEXT, lw=2.2 if hot else 1.5, zorder=3 if hot else 2)
        ax.text(s.index[-1] + pd.Timedelta(days=120), s.iloc[-1], label, fontsize=8.5, va="center",
                color=INK if hot else INK2, fontweight="bold" if hot else "normal")
    ax.set_ylim(0, 16)
    ax.set_yticks([0, 5, 10, 15], ["0", "5", "10", "15%"])
    ax.xaxis.set_major_locator(mdates.YearLocator(5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(length=0, labelsize=8, colors=INK2)
    ax.grid(axis="y", color=GRID, lw=0.8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(INK)

    # Bottom: collections share falls steadily as county income rises.
    fig.text(0.06, 0.345, "Lower-income counties carry more debt in collections", fontsize=13, color=INK,
             fontweight="bold")
    fig.text(0.06, 0.325, "Median county share of people with debt in collections, by average household income",
             fontsize=8.5, color=INK2)
    bx = fig.add_axes([0.06, 0.08, 0.88, 0.22], facecolor=BG)
    names = ["Lowest-income fifth", "Second fifth", "Middle fifth", "Fourth fifth", "Highest-income fifth"]
    top = 40
    for i, (q, v) in enumerate(by_income.items()):
        bx.barh(i, top, color=TRACK, height=0.38, zorder=1)
        bx.barh(i, v, color=WARM if i == 0 else CONTEXT, height=0.38, zorder=2)
        bx.text(0, i - 0.42, names[int(q) - 1], fontsize=8.5, color=INK, va="center")
        bx.text(top, i - 0.42, f"{v:.0f}%", fontsize=8.5, color=INK2, va="center", ha="right")
    bx.set_xlim(0, top)
    bx.set_ylim(len(by_income) - 0.5, -0.8)
    bx.axis("off")

    fig.text(0.06, 0.03, "Student loans left out: late payments weren't reported during the 2020–24 pause. Collections: August 2026 credit records.\n"
             "Source: NY Fed Household Debt and Credit Report, Urban Institute Debt in America. Chart: Percy Thomas.",
             fontsize=7, color=INK2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=BG)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
