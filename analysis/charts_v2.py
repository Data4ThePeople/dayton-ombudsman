"""Chart for dayton-ombudsman-child-care, redrawn in the new site design.

Follows ~/.claude/d4tp-process/CHARTS.md, "Rebuilding an older chart": only the look changes. The numbers
come from make_chart.py's own functions, which recompute them from the office's published CSVs in data/.
The cover (a 1971 newspaper cartoon) is kept.

Writes the PNG, a CSV (date, value, series) and a .meta.json to posts/<slug>/images/v2/.

    .venv/bin/python analysis/charts_v2.py
"""
import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
from make_chart import child_care, published_totals  # noqa: E402
import d4tp_chart_style as d4  # noqa: E402

OUT = HERE.parent / "posts" / "dayton-ombudsman-child-care" / "images" / "v2"


def main():
    (tot_cases, tot_all), (cc_cases, cc_all, withheld) = published_totals(), child_care()
    years = sorted(y for y in tot_all if tot_all[y])
    lines = [("Share of cases the\noffice investigated", [100 * cc_cases[y] / tot_cases[y] if tot_cases[y] else 0 for y in years], 17.5),
             ("Share of everything\nthat came in, cases\nand referral calls", [100 * cc_all[y] / tot_all[y] for y in years], 12.5)]
    d4.use()
    fig, ax = d4.figure()
    for slot, (name, v, y) in enumerate(lines):
        ax.plot(years, v, color=d4.SERIES[slot], lw=3.2, zorder=4 - slot)
        ax.plot(years[-1], v[-1], "o", color=d4.SERIES[slot], zorder=5)
        d4.label_end(ax, years[-1], v[-1], f"{v[-1]:.1f}%", slot, dx_pt=9)
        ax.text(1997, y, name, color=d4.SERIES_TEXT[slot], fontsize=d4.LABEL_PT, fontweight="semibold", va="center",
                linespacing=1.2, bbox=dict(facecolor=d4.BG, edgecolor="none", pad=3), zorder=6)
    ax.set_yticks(range(0, 21, 5), [f"{t}%" for t in range(0, 21, 5)])
    ax.set_ylim(0, 21.5)
    ax.set_xlim(years[0] - 0.5, years[-1] + 3.6)
    ax.set_xticks([y for y in years if y % 5 == 0 and y < years[-1]])
    OUT.mkdir(parents=True, exist_ok=True)
    stem = OUT / "01-child-care-share"
    d4.save(fig, f"{stem}.png")
    with open(f"{stem}.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "value", "series"])
        w.writerows((y, round(a, 2), n.replace("\n", " ")) for n, v, _ in lines for y, a in zip(years, v))
    n = sum(1 for y in years if withheld.get(y))
    d4.write_meta(
        stem, title="Child care’s share of the Dayton ombudsman’s work", source="Dayton Ombudsman Office open data",
        caption="Percent of records, yearly, 1997 to June 2026. 2026 covers January to June only. The office withholds any "
                f"count under 3, so in {n} of the years the true share may be up to 2 records higher.",
        alt="Line chart of child care as a share of the Dayton ombudsman’s work, 1997 to June 2026. The blue line, the share "
            "of cases investigated, stays under 2% until 2012. It dips to 1.9% in 2020, climbs to 12.0% in 2023, and reaches "
            "18.2% in the first half of 2026. The orange line, the share of everything that came in, cases and referral "
            "calls, has a similar shape but sits lower, and ends at 8.9%.",
        data_through="2026-06-30", cadence="yearly")


if __name__ == "__main__":
    main()
