"""Figures for the Next stpes.docx primary report (option_a.py outputs), in the style of report_figures.py.
Run:  python -m pilot.replication.option_a_figures   (REPORT_FIG_DPI=300 for the report copies)"""
import os

import numpy as np
import pandas as pd

from .report_figures import BLUE, GREY, INK, INK2, ORANGE, OUT, RES, fig, save, sig, whisker

A = f"{RES}/option_a"
NM = {"kansas_2011_2015": "Kansas 2011–2015", "sw_nebraska": "SW Nebraska", "texas_high_plains": "Texas High Plains",
      "kansas_2016_2024": "Kansas 2016–2024*"}
MINUS = lambda s: s.replace("-", "−")


def a01_primary():
    p = pd.read_csv(f"{A}/primary.csv")
    pool = pd.read_csv(f"{A}/pool.csv").iloc[0]
    rows = [(s, n) for s, n in NM.items() if s != "kansas_2016_2024"] + [("pool", "Pool of the three samples"),
                                                                        ("kansas_2016_2024", NM["kansas_2016_2024"])]
    f, ax = fig(MINUS(f"Primary test: pooled {pool.contrast_mm:+.1f} mm ({pool.lo_mm:+.1f} to {pool.hi_mm:+.1f}); "
                      "every sample negative"),
                "July–August ET, 20 m minus 70 m field, per 200 mm more deficit; 95% interval; hollow: includes "
                "zero; grey diamond: corrected for thickness error")
    for i, (s, n) in enumerate(rows):
        y = i + (0.4 if s == "kansas_2016_2024" else 0)
        if s == "pool":
            whisker(ax, y, pool.contrast_mm, pool.lo_mm, pool.hi_mm, BLUE, filled=sig(pool.lo_mm, pool.hi_mm), ms=10)
            r = pool
        else:
            u = p[(p["sample"] == s) & (p.version == "uncorrected")].iloc[0]
            whisker(ax, y, u.contrast_mm, u.lo_mm, u.hi_mm, ORANGE if s == "kansas_2016_2024" else INK2,
                    filled=sig(u.lo_mm, u.hi_mm))
            c = p[(p["sample"] == s) & (p.version != "uncorrected")]
            if len(c) and np.isfinite(c.contrast_mm.iloc[0]):
                c = c.iloc[0]
                ax.plot([c.lo_mm, c.hi_mm], [y + 0.22] * 2, color=GREY, lw=1.6)
                ax.plot(c.contrast_mm, y + 0.22, "D", color=GREY, ms=6)
            r = u
        ax.text(-0.02, y, n, transform=ax.get_yaxis_transform(), ha="right", va="center", color=INK, fontsize=11.5,
                fontweight="bold" if s == "pool" else "normal")
        ax.text(max(r.hi_mm, 0) + 1, y, MINUS(f"{r.contrast_mm:+.1f} ({r.lo_mm:+.1f} to {r.hi_mm:+.1f})"), va="center",
                fontsize=10.5, color=INK)
    ax.axhline(3.7, color=GREY, lw=1)
    ax.axvline(0, color=INK2, ls="--", lw=1.2)
    ax.set_yticks([])
    ax.set_ylim(len(rows) + 0.2, -0.7)
    ax.set_xlim(-45, 38)
    ax.set_xlabel("mm   (← thin-aquifer fields lose more ET)")
    f.tight_layout(rect=(0.15, 0.04, 1, 0.88))
    save(f, "a01_primary_forest.png", "* Kansas 2016–2024: the pilot's own years, exploratory, not pooled. Pool: inverse "
         "variance, uncorrected. Source: replication/option_a", tight=False)


def a02_secondary():
    p = pd.read_csv(f"{A}/primary.csv").query("version == 'uncorrected'").assign(test="primary")
    s = pd.concat([p, pd.read_csv(f"{A}/secondary.csv")], ignore_index=True)
    order = ["primary", "peak month", "whole-cell ET", "thermal mean (4 models)", "model eemetric", "model ssebop",
             "model geesebal", "model disalexi", "model ptjpl", "model sims", "thickness uncapped",
             "soil-moisture contrast (peak month)", "without pumping-limit cells", "rainfed placebo (whole cell)"]
    lab = {o: o.replace("model ", "").replace(" (whole cell)", "").replace(" (peak month)", "") for o in order}
    lab.update({"eemetric": "eeMETRIC"})
    f, axs = fig("Secondary tests lean negative in Kansas, mixed in Nebraska and Texas",
                 "Each row changes one thing from the primary; mm, 20 m vs 70 m (soil moisture: S 10th percentile vs "
                 "median); 95% interval; hollow = includes zero", ncols=4, sharey=True)
    for ax, (sm, n) in zip(axs, NM.items()):
        g = s[s["sample"] == sm].set_index("test")
        for i, t in enumerate(order):
            if t not in g.index:
                continue
            r = g.loc[t]
            c = BLUE if t == "primary" else (GREY if t.startswith("rainfed") else INK2)
            whisker(ax, i, r.contrast_mm, r.lo_mm, r.hi_mm, c, filled=sig(r.lo_mm, r.hi_mm), ms=6)
        ax.axvline(0, color=INK2, ls="--", lw=1)
        ax.set_title(n, fontsize=11)
        ax.set_xlabel("mm")
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(range(len(order)), [lab[o].replace("eemetric", "eeMETRIC").replace("ssebop", "SSEBop")
                                          .replace("geesebal", "geeSEBAL").replace("disalexi", "DisALEXI")
                                          .replace("ptjpl", "PT-JPL").replace("sims", "SIMS") for o in order], fontsize=9.5)
    axs[0].invert_yaxis()
    save(f, "a02_secondary_tests.png", "* exploratory. Without pumping-limit cells: Nebraska 6 counties, Texas 9 — too few "
         "for a reliable interval. Soil moisture: no SMAP before 2015. Source: replication/option_a")


def a03_s_deciles():
    d = pd.read_csv(f"{A}/s_deciles.csv")
    ss = [s for s in NM if s in set(d["sample"])]
    f, axs = fig("Irrigation lifts peak-month ET well above rainfed land at every level of regional soil moisture",
                 "Peak-month ET against deciles of regional soil moisture S: rainfed, thin and thick cohort cells; mean of "
                 "county means, bars 95% across counties", ncols=len(ss))
    for ax, s in zip(np.atleast_1d(axs), ss):
        g = d[d["sample"] == s]
        for gr, c in (("rainfed", GREY), ("thin", ORANGE), ("thick", BLUE)):
            h = g[(g.group == gr) & (g.counties >= 3)].sort_values("S")     # Next stpes.docx task 8: >= 3 counties
            ax.errorbar(h.S, h.et_mm, yerr=h.half_mm, color=c, marker="o", ms=5, lw=2, capsize=0, label=gr)
        ax.set_title(NM[s], fontsize=11)
        ax.set_xlabel("S (standardised anomaly; dry ← → wet)")
    np.atleast_1d(axs)[0].set_ylabel("peak-month ET, mm")
    np.atleast_1d(axs)[0].legend(loc="lower right")
    save(f, "a03_et_by_soil_moisture.png", "* exploratory. Thirds cut on uncapped cohort thickness; points from fewer than "
         "3 counties not drawn. Descriptive: no fixed effects. Source: replication/option_a/s_deciles.csv")


def a04_surface():
    d = pd.read_csv(f"{A}/surface.csv")
    from . import primary_b as PB
    cols = {10: ORANGE, 20: ORANGE, 40: "#b8461b", 70: "#6da7ec", 100: BLUE}
    f, axs = fig("Descriptive surface: thinner aquifer, lower irrigated ET, most clearly in Kansas",
                 "Top: seasonal deficit of the cohort cell-years behind each curve. Bottom: July–August ET (irrigated "
                 "pixels) at fixed thickness; quadratic, year effects only", ncols=4, nrows=2, sharex="col",
                 gridspec_kw=dict(height_ratios=[1, 3.2]))
    for j, (s, n) in enumerate(NM.items()):
        hx, ax = axs[0, j], axs[1, j]
        co = PB.design(s, et_cols=["et_ensemble_mad_irr_julaug"], require_y=False)
        D = co.loc[(co.irr > 0) & co.et_ensemble_mad_irr_julaug.notna(), "deficit_season_mm"]
        hx.hist(D, bins=30, color=GREY, edgecolor="white", linewidth=0.5)
        hx.set_title(n, fontsize=11)
        hx.set_yticks([])
        hx.grid(False)
        hx.spines["left"].set_visible(False)
        g = d[d["sample"] == s]
        for a, h in g.groupby("A_m"):
            ax.plot(h.deficit_mm, h.et_mm, color=cols.get(int(a), INK2), lw=2.4, label=f"{a:.0f} m")
        ax.set_xlabel("seasonal deficit, mm")
        ax.legend(loc="lower left", fontsize=9)
    axs[0, 0].set_ylabel("cell-years", fontsize=10)
    axs[1, 0].set_ylabel("July–August ET, mm")
    save(f, "a04_surface.png", "* exploratory. Curves span the 1st–99th percentile of deficit; year effects only, so "
         "they compare places (confounded by geography). Source: replication/option_a")


def a05_surface_diff():
    d = pd.read_csv(f"{A}/surface.csv")
    f, axs = fig("Difference from the thinnest level shown, with 95% intervals",
                 "July–August ET at each thickness minus ET at the lowest thickness shown in that sample, against "
                 "seasonal deficit (same surface as before)", ncols=4)
    for ax, (s, n) in zip(axs, NM.items()):
        g = d[d["sample"] == s]
        lo_a = g.lowest_A.iloc[0]
        for a, h in g[g.A_m != lo_a].groupby("A_m"):
            ax.fill_between(h.deficit_mm, h.lo, h.hi, color=BLUE, alpha=0.12, lw=0)
            ax.plot(h.deficit_mm, h.diff_from_lowest_mm, color=BLUE, lw=2, alpha=0.4 + 0.6 * (a / 100))
            ax.text(h.deficit_mm.iloc[-1], h.diff_from_lowest_mm.iloc[-1], f" {a:.0f} m", fontsize=9, va="center")
        ax.axhline(0, color=INK2, lw=1)
        ax.set_title(f"{n}\n(minus {lo_a:.0f} m)", fontsize=10.5)
        ax.set_xlabel("seasonal deficit, mm")
    axs[0].set_ylabel("ET difference, mm")
    save(f, "a05_surface_difference.png", "* exploratory. A sample shows only levels inside its 5–95% thickness range "
         "(Texas: 20 and 40 m only). Source: replication/option_a/surface.csv")


def a06_by_month():
    d = pd.read_csv(f"{A}/by_month.csv")
    f, axs = fig("By month: the effect, where there is one, falls in July and August",
                 "Each month's ET (irrigated pixels) on that month's deficit; 20 m vs 70 m at the month's 90th vs 50th "
                 "percentile deficit; 95% interval", ncols=4, sharex=True)
    mn = ["May", "Jun", "Jul", "Aug", "Sep"]
    for ax, (s, n) in zip(axs, NM.items()):
        g = d[d["sample"] == s].sort_values("month")
        for x, r in zip(range(5), g.itertuples()):
            ax.plot([x, x], [r.lo_mm, r.hi_mm], color=INK2, lw=2)
            ax.plot(x, r.contrast_mm, "o", ms=7, color=BLUE if sig(r.lo_mm, r.hi_mm) else "white", mec=BLUE, mew=1.8)
        ax.axhline(0, color=INK2, ls="--", lw=1)
        ax.set_xticks(range(5), mn)
        ax.set_title(n, fontsize=11)
    axs[0].set_ylabel("mm")
    save(f, "a06_by_month.png", "* exploratory. Filled = interval excludes zero; with 20 comparisons some are expected by "
         "chance. Source: replication/option_a/by_month.csv")


def a07_yearly_gap():
    g = pd.read_csv(f"{A}/yearly_gap.csv")
    t = pd.read_csv(f"{A}/yearly_trend.csv").set_index("sample")
    f, axs = fig("Year to year, the thin-minus-thick gap does not widen in drier years",
                 "July–August ET anomaly (each cell's mean removed), thin minus thick third of cohort cells, each year "
                 "against its seasonal deficit; 95% intervals", ncols=4)
    for ax, (s, n) in zip(axs, NM.items()):
        h = g[g["sample"] == s]
        ax.errorbar(h.deficit_mm, h.gap_mm, yerr=[h.gap_mm - h.lo_mm, h.hi_mm - h.gap_mm], fmt="o", color=BLUE,
                    ecolor=GREY, ms=6)
        for r in h.itertuples():
            ax.annotate(str(r.year)[2:], (r.deficit_mm, r.gap_mm), xytext=(4, 3), textcoords="offset points", fontsize=9,
                        color=INK2)
        tr = t.loc[s]
        xs = np.linspace(h.deficit_mm.min(), h.deficit_mm.max(), 2)
        ax.plot(xs, h.gap_mm.mean() + tr.slope_per_200mm / 200 * (xs - h.deficit_mm.mean()), color=ORANGE, lw=2)
        ax.axhline(0, color=INK2, lw=1)
        ax.set_title(MINUS(f"{n}\nslope {tr.slope_per_200mm:+.1f}\n({tr.lo:+.1f} to {tr.hi:+.1f}) per 200 mm"), fontsize=10)
        ax.set_xlabel("seasonal deficit, mm")
    axs[0].set_ylabel("thin − thick, mm")
    save(f, "a07_yearly_gap.png", "* exploratory. Thirds cut on uncapped cohort thickness. Orange: OLS across years, "
         "t(years − 2) interval. Source: replication/option_a/yearly_gap.csv")


def a08_share():
    d = pd.read_csv(f"{A}/cohort_share.csv")
    f, ax = fig("Where the aquifer is thicker, more of the cropland is irrigated",
                "Share of historically irrigated (cohort) cells among cohort and rainfed cropland cells, by 10 m class of "
                "uncapped thickness (classes with at least 30 cells)")
    for (s, n), c in zip(NM.items(), (INK2, BLUE, ORANGE, GREY)):
        g = d[(d["sample"] == s) & (d.cells >= 30)]
        ax.plot((g.A_from_m + g.A_to_m) / 2, 100 * g.cohort_share, marker="o", ms=6, lw=2.2, color=c, label=n)
    ax.set_xlabel("saturated thickness, m (last class 120 m and above)")
    ax.set_ylabel("cohort share, %")
    ax.legend(loc="lower right")
    save(f, "a08_irrigated_share.png", "* exploratory. Rainfed cells: cropland never irrigated in the baseline years; cells "
         "irrigated in some but not most years are left out. Source: replication/option_a/cohort_share.csv")


def main():
    os.makedirs(OUT, exist_ok=True)
    for g in (a01_primary, a02_secondary, a03_s_deciles, a04_surface, a05_surface_diff, a06_by_month, a07_yearly_gap,
              a08_share):
        g()


if __name__ == "__main__":
    main()
