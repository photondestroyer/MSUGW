"""Round 2 report figures, 1920 x 1080 (12.8 x 7.2 in at 150 dpi), from the saved replication outputs.
Writes pilot/results/complete_round_2026_11/replication/figures/figNN_*.png. Reads no ET beyond what primary_b reads.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.report_figures"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.colors import LinearSegmentedColormap

from . import primary_b as P
from .. import config as C

RES = os.path.join(os.path.dirname(__file__), "..", "results", "complete_round_2026_11", "replication")
DPI = int(os.environ.get("REPORT_FIG_DPI", "150"))            # 150 -> 1920 x 1080 (FHD); 300 -> 3840 x 2160 (print)
OUT = os.path.join(RES, "figures" if DPI == 150 else f"figures_{DPI}dpi")
SAMPLES = {"kansas_2011_2015": "Kansas 2011\u20132015", "sw_nebraska": "SW Nebraska", "texas_high_plains": "Texas High Plains"}
SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
BLUE, ORANGE, GREY = "#2a78d6", "#eb6834", "#b9b8b1"
BLUES = LinearSegmentedColormap.from_list("blues", ["#cde2fb", "#6da7ec", "#2a78d6", "#1c5cab", "#0d366b"])
CAP = 70.0
ROWS3 = [("kansas_2011_2015", "Kansas 2011\u20132015"), ("sw_nebraska", "SW Nebraska 2016\u20132024"),
         ("texas_high_plains", "Texas High Plains 2016\u20132024")]

plt.rcParams.update({"figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "font.size": 12,
                     "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 13, "axes.titleweight": "bold",
                     "axes.titlecolor": INK, "axes.titlelocation": "left", "legend.frameon": False})


def fig(title, sub, ncols=1, nrows=1, **kw):
    f, ax = plt.subplots(nrows, ncols, figsize=(12.8, 7.2), dpi=150, **kw)
    f.text(0.02, 0.965, title, fontsize=17, fontweight="bold", color=INK, va="top")
    f.text(0.02, 0.915, sub, fontsize=11.5, color=INK2, va="top")
    return f, ax


def save(f, name, note, tight=True):
    f.text(0.02, 0.015, note, fontsize=9.5, color=MUTED)
    if tight:
        f.tight_layout(rect=(0, 0.04, 1, 0.88))
    p = os.path.join(OUT, name)
    f.savefig(p, dpi=DPI)
    plt.close(f)
    from PIL import Image
    assert Image.open(p).size == (round(12.8 * DPI), round(7.2 * DPI)), p
    print("wrote", name, flush=True)


def whisker(ax, y, est, lo, hi, c, filled=True, ms=8):
    ax.plot([lo, hi], [y, y], color=c, lw=2.2, solid_capstyle="round")
    ax.plot(est, y, "o", ms=ms, color=c if filled else SURF, mec=c, mew=1.8)


def sig(lo, hi):
    return hi < 0 or lo > 0


def designs():
    out = {}
    for s in SAMPLES:
        d = P.design(s)
        d = d.drop(columns=[c for c in ("x5070", "y5070") if c in d.columns])
        cells = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{s}/cells.parquet", columns=["cell_id", "x5070", "y5070"])
        out[s] = d.merge(cells, on="cell_id", how="left")
        print("design", s, len(d), flush=True)
    return out


DX = "_dxirr"   # completed model (+ deficit x irrigated; plan section 10, 2026-11-25, after the results)


def primary_rows(suffix=""):
    r = pd.read_csv(f"{RES}/primary_B{suffix}/results.csv")
    return r[(r.version == "uncorrected") & (r.se_type == "current")].set_index("sample")


def f01_map(D):
    f, axs = fig("Cohort cells cover the whole 20\u201370 m range only in Kansas",
                 "Cohort cells coloured by mean saturated thickness (capped at 70 m); rainfed cells in grey", ncols=3)
    for ax, (s, d) in zip(axs, D.items()):
        c = d.drop_duplicates("cell_id")
        r, k = c[c.irr == 0], c[c.irr == 1].sort_values("Abar")
        ax.scatter(r.x5070 / 1e3, r.y5070 / 1e3, s=1.2, c=GREY, lw=0, rasterized=True)
        sc = ax.scatter(k.x5070 / 1e3, k.y5070 / 1e3, s=2.2, c=k.Abar, cmap=BLUES, vmin=0, vmax=CAP, lw=0, rasterized=True)
        ax.set_title(f"{SAMPLES[s]}\n{len(k):,} cohort, {len(r):,} rainfed cells", fontsize=12)
        ax.set_aspect("equal")
        ax.grid(False)
        ax.tick_params(labelsize=9)
    f.subplots_adjust(left=0.04, right=0.98, top=0.82, bottom=0.2, wspace=0.15)
    cb = f.colorbar(sc, ax=list(axs), orientation="horizontal", fraction=0.04, pad=0.1, aspect=50)
    cb.set_label("mean saturated thickness of cohort cells, m (70 = 70 or more)", color=INK2)
    save(f, "fig01_map_samples.png", "Source: cells.parquet, thickness (usable cell-years, R09); axes in km, EPSG:5070 (each panel its own extent)", tight=False)


def f02_hist(D):
    f, axs = fig("Texas sits below 30 m and Nebraska mostly above 70 m; only Kansas spans the contrast",
                 "Mean saturated thickness of cohort cells, before the 70 m cap; dashed lines at 20 m and 70 m", ncols=3)
    bins = np.arange(0, 205, 5)
    for ax, (s, d) in zip(axs, D.items()):
        c = d[d.irr == 1].drop_duplicates("cell_id")
        ax.hist(c.A_raw.clip(upper=200), bins=bins, color=BLUE, edgecolor=SURF, lw=0.6)
        for v in (20, 70):
            ax.axvline(v, color=INK2, ls="--", lw=1.2)
        share = ((c.A_raw >= 20) & (c.A_raw <= 70)).mean()
        ax.set_title(f"{SAMPLES[s]}: {share:.0%} in 20\u201370 m", fontsize=11.5)
        ax.set_xlabel("saturated thickness, m (200 = 200 or more)")
    axs[0].set_ylabel("cohort cells")
    save(f, "fig04_thickness_hist.png", "Source: primary_b.design (usable cell-years averaged per cell)")


def f03_kriging():
    f, axs = fig("External-drift kriging (A) has the smallest error on wells the base surface never saw",
                 "Held-out water-table error on wells first measured after S and more than 1 km from older wells", ncols=2)
    meth = {"A": "A, external drift (adopted)", "D23": "D23, Kansas method", "B": "B, change kriging"}
    for j, (col, lab) in enumerate((("median_abs_m", "median absolute error, m"), ("rmse_m", "RMSE, m"))):
        ax = axs[j]
        for i, (reg, name) in enumerate((("texas_high_plains", "Texas"), ("sw_nebraska", "Nebraska"))):
            v = pd.read_csv(f"{RES}/{reg}/kriging_test/validation.csv")
            v = v[v.method.str.contains("new wells > 1 km")]
            for k, (m, ml) in enumerate(meth.items()):
                r = v[v.method.str.startswith(m + " ")].iloc[0]
                y = i * 4 + k
                ax.barh(y, r[col], color=BLUE if m == "A" else GREY, height=0.7)
                ax.text(r[col], y, f"  {r[col]:.1f}", va="center", color=INK, fontsize=11)
                if j == 0:
                    ax.text(-0.02, y, f"{name}: {ml}", transform=ax.get_yaxis_transform(), ha="right", va="center",
                            color=INK, fontsize=10.5)
        ax.set_yticks([])
        ax.set_ylim(7, -1)
        ax.set_xlabel(lab)
        ax.grid(axis="y", visible=False)
        ax.set_xlim(0, ax.get_xlim()[1] * 1.15)
    axs[1].text(0.98, 0.03, "Nebraska RMSE is set by a few large errors under every method",
                transform=axs[1].transAxes, ha="right", color=INK2, fontsize=10)
    f.tight_layout(rect=(0.16, 0.04, 1, 0.88))
    save(f, "fig02_kriging_test.png", "Source: <region>/kriging_test/validation.csv (Texas 330 values from 185 wells; Nebraska 277 from 132)", tight=False)


def f04_base():
    p = pd.read_csv(f"{RES}/texas_high_plains/base_check/picks.csv", usecols=["err_twdb_m", "err_usgs_m"])
    f, ax = fig("Driller logs fit the TWDB base twice as well as the 1998 USGS base",
                "Texas: first red-bed pick in TWDB driller reports minus the base surface at the well, m")
    bins = np.arange(-60, 61, 2)
    for col, c, lab in (("err_usgs_m", ORANGE, "USGS bottom of aquifer (1998)"), ("err_twdb_m", BLUE, "TWDB HPAS v2 (adopted)")):
        x = p[col].dropna()
        mad = 1.4826 * np.median(np.abs(x - x.median()))
        ax.hist(x.clip(-60, 60), bins=bins, histtype="stepfilled", alpha=0.3, color=c, lw=0)
        ax.hist(x.clip(-60, 60), bins=bins, histtype="step", color=c, lw=2,
                label=f"{lab}: median {x.median():+.1f} m, robust SD {mad:.1f} m, {len(x):,} picks")
    ax.axvline(0, color=INK2, lw=1.2, ls="--")
    ax.set_xlabel("pick minus surface, m (values beyond \u00b160 m shown at the edge)")
    ax.set_ylabel("driller logs")
    ax.set_ylim(top=ax.get_ylim()[1] * 1.22)
    ax.legend(loc="upper left", fontsize=11)
    save(f, "fig03_base_check.png", "Source: texas_high_plains/base_check/picks.csv; single-pick noise about 3.3 m from pairs within 500 m")


def f05_version():
    v = pd.read_parquet(f"{RES}/version_check/cell_year.parquet")
    f, axs = fig("OpenET v2.0 and v2.1 agree, and their difference does not depend on thickness",
                 "Kansas cohort and rainfed cells, 2016 and 2022, July\u2013August ensemble ET", ncols=2)
    ax = axs[0]
    c = v[v.role == "cohort"].dropna(subset=["v2.0", "v2.1"])
    ax.hexbin(c["v2.0"], c["v2.1"], gridsize=70, cmap=BLUES, mincnt=1, bins="log")
    lim = [min(c["v2.0"].min(), c["v2.1"].min()), max(c["v2.0"].max(), c["v2.1"].max())]
    ax.plot(lim, lim, color=INK2, lw=1, ls="--")
    ax.set_xlabel("v2.0, mm")
    ax.set_ylabel("v2.1, mm")
    ax.set_title(f"Cohort cell-years, r = {np.corrcoef(c['v2.0'], c['v2.1'])[0, 1]:.3f}; dashed = equal", fontsize=12)
    ax = axs[1]
    for role, col in (("cohort", BLUE), ("rainfed", ORANGE)):
        r = v[v.role == role].dropna(subset=["diff", "Abar"])
        r = r.assign(b=pd.cut(r.Abar, np.arange(0, 75, 5)))
        g = r.groupby("b", observed=True)["diff"].agg(["mean", "std", "count"])
        x = np.array([i.mid for i in g.index])
        se = 1.96 * g["std"] / np.sqrt(g["count"])
        ax.fill_between(x, g["mean"] - se, g["mean"] + se, color=col, alpha=0.18, lw=0)
        ax.plot(x, g["mean"], color=col, lw=2, marker="o", ms=5, label=role)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xlabel("mean saturated thickness Abar, m (5 m bins, capped at 70)")
    ax.set_ylabel("v2.1 minus v2.0, mm (mean, 95% band)")
    ax.set_title("Difference by thickness (cohort slope \u22120.013 mm per m)", fontsize=12)
    ax.legend(loc="upper right")
    save(f, "fig06_version_check.png", "Source: version_check/cell_year.parquet; agreement rule fixed before the check (plan section 8)")


def f06_power():
    obs = primary_rows()
    f, ax = fig("Kansas and Nebraska came in more precise than projected; Texas did not",
                "95% half-width of the primary contrast: projected before ET (median, 10th\u201390th percentile) and observed, mm")
    for i, s in enumerate(SAMPLES):
        sh = pd.read_csv(f"{RES}/{s}/support_sheet.csv").set_index("item")["value"]
        med = float(sh["projected 95% half-width, Option B (median, mm)"])
        lo, hi = (float(x) for x in sh["projected 95% half-width, Option B (10th-90th pct, mm)"].split("-"))
        o = (obs.loc[s, "hi_mm"] - obs.loc[s, "lo_mm"]) / 2
        whisker(ax, i, med, lo, hi, GREY, ms=10)
        ax.plot(o, i, "D", ms=11, color=BLUE)
        ax.text(hi + 0.8, i, f"projected {med:.1f}, observed {o:.1f}", va="center", color=INK, fontsize=11)
    ax.set_yticks(range(3), list(SAMPLES.values()), fontsize=12)
    ax.set_ylim(2.6, -0.6)
    ax.set_xlim(0, 48)
    ax.set_xlabel("95% half-width, mm")
    ax.plot([], [], "o", color=GREY, label="projected (simulated with the Kansas pilot's ET noise)")
    ax.plot([], [], "D", color=BLUE, label="observed")
    ax.legend(loc="lower right")
    save(f, "fig05_power.png", "Source: <region>/support_sheet.csv, primary_B/results.csv")


def f07_forest():
    f, ax = fig("Completed model: no sample excludes zero alone; the pooled contrast is \u22123.1 mm",
                "Primary contrast, mm: 20 m vs 70 m per 200 mm deficit, irrigated minus rainfed; 95% interval; hollow = includes zero")
    labels = [n for _, n in ROWS3] + ["Pool, inverse variance"]
    for k, (suf, c, off, lab) in enumerate((("", GREY, -0.17, "as registered"),
                                             (DX, BLUE, 0.17, "completed (+ deficit \u00d7 irrigated; after the results)"))):
        r = primary_rows(suf)
        pool = pd.read_csv(f"{RES}/primary_B{suf}/pool.csv").iloc[0]
        vals = [(r.loc[s, "contrast_mm"], r.loc[s, "lo_mm"], r.loc[s, "hi_mm"]) for s, _ in ROWS3]
        vals.append((pool.contrast_mm, pool.lo_mm, pool.hi_mm))
        for i, (e, lo, hi) in enumerate(vals):
            y = i + (0.4 if i == 3 else 0) + off
            whisker(ax, y, e, lo, hi, c if k else INK2, filled=sig(lo, hi), ms=9)
            ax.text(max(hi, 0) + 1, y, f"{e:+.1f} ({lo:+.1f} to {hi:+.1f})" + (f", I\u00b2 = {pool.I2:.2f}" if i == 3 else ""),
                    va="center", fontsize=10, color=INK)
        ax.plot([], [], "o", color=c if k else INK2, label=lab)
    for i, n in enumerate(labels):
        ax.text(-0.02, i + (0.4 if i == 3 else 0), n, transform=ax.get_yaxis_transform(), ha="right", va="center",
                color=INK, fontsize=12, fontweight="bold" if i == 3 else "normal")
    ax.axvline(0, color=INK2, ls="--", lw=1.2)
    ax.axhline(2.7, color=AXIS, lw=1)
    ax.set_yticks([])
    ax.set_ylim(3.9, -0.6)
    ax.set_xlim(-30, 52)
    ax.set_xlabel("mm   (\u2190 thin-aquifer fields lose more ET)")
    f.tight_layout(rect=(0.17, 0.05, 1, 0.88))
    f.legend(*ax.get_legend_handles_labels(), loc="lower right", bbox_to_anchor=(0.99, 0.0), ncol=2, fontsize=11)
    save(f, "fig07_primary_forest.png", "Source: primary_B/ and primary_B_dxirr/ results.csv, pool.csv", tight=False)


def f08_spec():
    d = pd.read_csv(f"{RES}/primary_B/spec_check/dxirr_check.csv")
    specs = [("primary (as registered)", "as registered", INK2), ("+ D x Irr", "+ deficit \u00d7 irrigated", BLUE),
             ("county-year x Irr effects", "county-year effects split by irrigated / rainfed", ORANGE)]
    f, ax = fig("Adding the missing deficit \u00d7 irrigated term removes the effect in Kansas and Nebraska",
                "Option B contrast, mm, 95% interval; filled dot = interval excludes zero; specification check, not pre-registered")
    for i, (s, n) in enumerate(ROWS3):
        for k, (sp, lab, c) in enumerate(specs):
            r = d[(d["sample"] == s) & (d.spec == sp)].iloc[0]
            y = i * 4 + k
            whisker(ax, y, r.contrast_mm, r.lo_mm, r.hi_mm, c, filled=sig(r.lo_mm, r.hi_mm), ms=9)
            ax.text(r.hi_mm + 1, y, f"{r.contrast_mm:+.1f}", va="center", color=INK, fontsize=10.5)
        ax.text(-0.02, i * 4 + 1, n, transform=ax.get_yaxis_transform(), ha="right", va="center", color=INK, fontsize=12.5)
    for sp, lab, c in specs:
        ax.plot([], [], "o", color=c, label=lab)
    ax.axvline(0, color=INK2, ls="--", lw=1.2)
    ax.set_yticks([])
    ax.set_ylim(11, -1)
    ax.set_xlim(-32, 48)
    ax.set_xlabel("mm")
    ax.legend(loc="upper right", fontsize=11)
    f.tight_layout(rect=(0.15, 0.04, 1, 0.88))
    save(f, "fig08_spec_check.png", "Source: primary_B/spec_check/dxirr_check.csv", tight=False)


def f09_loo():
    loo = pd.read_csv(f"{RES}/primary_B{DX}/loo.csv")
    r = primary_rows(DX)
    f, ax = fig("Completed model: no single county or year flips the sign in Kansas or Nebraska",
                "Completed-model contrast with one county (dots) or one year (diamonds) left out; black bar = full-sample estimate")
    rng = np.random.default_rng(0)
    for i, (s, n) in enumerate(ROWS3):
        l = loo[loo["sample"] == s]
        cty, yr = l[l.left_out.str.startswith("county")], l[l.left_out.str.startswith("year")]
        ax.scatter(cty.contrast_mm, i - 0.12 + rng.uniform(-0.08, 0.08, len(cty)), s=26, color=BLUE, alpha=0.75, lw=0)
        ax.scatter(yr.contrast_mm, np.full(len(yr), i + 0.22), s=46, marker="D", color=ORANGE, lw=0)
        e = r.loc[s, "contrast_mm"]
        ax.plot([e, e], [i - 0.32, i + 0.36], color=INK, lw=2.5)
        for q in (yr.loc[yr.contrast_mm.idxmin()], yr.loc[yr.contrast_mm.idxmax()]):
            ax.text(q.contrast_mm, i + 0.32, q.left_out.split()[1], ha="center", va="top", fontsize=9.5, color=INK2)
    ax.axvline(0, color=INK2, ls="--", lw=1.2)
    ax.set_yticks(range(3), [n for _, n in ROWS3], fontsize=12)
    ax.set_ylim(2.6, -0.6)
    ax.set_xlabel("contrast, mm")
    ax.scatter([], [], s=26, color=BLUE, label="one county left out")
    ax.scatter([], [], s=46, marker="D", color=ORANGE, label="one year left out (lowest and highest labelled)")
    ax.legend(loc="upper right")
    save(f, "fig10_leave_one_out.png", "Source: primary_B_dxirr/loo.csv (completed model)")


def f10_binned(D):
    f, axs = fig("Raw drought slopes: rainfed land tracks thickness much as irrigated land does",
                 "Slope of July\u2013August ET on the seasonal deficit within each cell, mm per 100 mm, by fifth of cohort thickness (uncapped); 95% band, county clusters",
                 ncols=3)
    for ax, (s, d) in zip(axs, D.items()):
        q = np.quantile(d.loc[d.irr == 1].drop_duplicates("cell_id").A_raw, np.linspace(0, 1, 6))  # uncapped: the cap collapses NE fifths
        edges = np.unique(q)
        edges[0], edges[-1] = -np.inf, np.inf
        for irr, col, lab in ((1, BLUE, "irrigated (cohort)"), (0, ORANGE, "rainfed")):
            g = d[d.irr == irr].copy()
            g["bin"] = pd.cut(g.A_raw, edges)
            xs, bs, ses = [], [], []
            for _, h in g.groupby("bin", observed=True):
                yd = h.y - h.groupby("cell_id").y.transform("mean")
                Dd = h.deficit_season_mm - h.groupby("cell_id").deficit_season_mm.transform("mean")
                sxx = float((Dd ** 2).sum())
                if sxx <= 0 or h.county.nunique() < 3:
                    continue
                beta = float((yd * Dd).sum()) / sxx
                cl = (Dd * (yd - beta * Dd)).groupby(h.county).sum()
                xs.append(h.A_raw.median()); bs.append(beta * 100); ses.append(np.sqrt(float((cl ** 2).sum())) / sxx * 100)
            xs, bs, ses = map(np.array, (xs, bs, ses))
            ax.fill_between(xs, bs - 1.96 * ses, bs + 1.96 * ses, color=col, alpha=0.18, lw=0)
            ax.plot(xs, bs, color=col, lw=2.2, marker="o", ms=6, label=lab)
        ax.axhline(0, color=INK2, lw=1)
        ax.set_title(SAMPLES[s], fontsize=12)
        ax.set_xlabel("median thickness of the fifth, m (uncapped)")
    axs[0].set_ylabel("ET change per 100 mm more deficit, mm")
    axs[0].legend(loc="center left")
    save(f, "fig09_binned_response.png",
         "Descriptive: cell-demeaned slopes without county-year effects, so common weather is not removed. Fifths cut on cohort cells, same cuts for rainfed. Source: primary_b.design")


def f11_secondary():
    sec = pd.read_csv(f"{RES}/secondary_B{DX}/results.csv")
    tests = [("Option A (cohort, irrigated pixels)", "Option A (irrigated pixels)"), ("whole cell, cohort only", "Whole cell, cohort only"),
             ("rainfed placebo (whole cell)", "Rainfed placebo"), ("uncapped thickness", "Thickness uncapped"),
             ("without pumping-limit cells", "Without pumping-limit cells"), ("peak month (whole cell)", "Peak month only"),
             ("thermal mean July+August", "Thermal mean (4 models)")] + \
        [(f"model {m} July+August", lab) for m, lab in (("eemetric", "eeMETRIC"), ("ssebop", "SSEBop"), ("geesebal", "geeSEBAL"),
                                                        ("sims", "SIMS"), ("ptjpl", "PT-JPL"), ("disalexi", "DisALEXI"))]
    prim = primary_rows(DX)
    f, axs = fig("Completed model: every ET model still negative; the thermal models carry it in Nebraska",
                 "Contrast, mm, 20 m vs 70 m per 200 mm deficit, 95% interval; filled dot = interval excludes zero; blue line = completed primary",
                 ncols=2, sharey=True)
    ys = [i + (0.6 if i >= 6 else 0) for i in range(len(tests))]
    for ax, (s, n) in zip(axs, ROWS3[:2]):
        for y, (t, lab) in zip(ys, tests):
            r = sec[(sec["sample"] == s) & (sec.test == t) & (sec.version == "uncorrected")].iloc[0]
            whisker(ax, y, r.contrast_mm, r.lo_mm, r.hi_mm, INK2, filled=sig(r.lo_mm, r.hi_mm), ms=8)
        ax.axvline(0, color=INK2, ls="--", lw=1.2)
        ax.axvline(prim.loc[s, "contrast_mm"], color=BLUE, lw=1.6)
        ax.axhline(6.3 - 0.5, color=AXIS, lw=1)
        ax.set_title(n, fontsize=12)
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5 if s == "kansas_2011_2015" else 10))
        ax.set_xlabel("mm (panels use different scales)")
    axs[0].set_yticks(ys, [t[1] for t in tests], fontsize=11)
    axs[0].set_ylim(ys[-1] + 0.7, -0.7)
    save(f, "fig11_secondary_forest.png", "Source: secondary_B_dxirr/results.csv (Option B-form rows use the completed model; "
                                          "Option A, cohort-only and rainfed rows are unchanged), primary_B_dxirr/results.csv")


def f12_monthly():
    f, axs = fig("The pilot's monthly models find no thickness effect in Nebraska or Texas",
                 "Thin minus thick third, peak-month ET, mm, 95% interval (Nebraska corrected for thickness error; Texas uncorrected only)",
                 ncols=2, sharey=True)
    rows = [("C1", "sm", "soil moisture", "C1 soil moisture"), ("P1", "peak", "peak demand", "P1 peak demand"),
            ("J1", "common", "soil moisture", "J1, soil-moisture term"), ("J1", "common", "peak demand", "J1, peak-demand term")]
    for ax, (reg, n, corr) in zip(axs, (("sw_nebraska", "SW Nebraska", True), ("texas_high_plains", "Texas High Plains", False))):
        m = pd.read_csv(f"{RES}/{reg}/monthly_models/main_contrasts.csv")
        m = m[m.corrected == corr]
        for i, (mod, smp, con, lab) in enumerate(rows):
            r = m[(m.model == mod) & (m["sample"] == smp) & (m.contrast == con)].iloc[0]
            whisker(ax, i, r.value_mm, r.lo_mm, r.hi_mm, BLUE, filled=sig(r.lo_mm, r.hi_mm), ms=9)
            ax.text(r.hi_mm + 0.8, i, f"{r.value_mm:+.1f}", va="center", fontsize=10.5, color=INK)
        ax.axvline(0, color=INK2, ls="--", lw=1.2)
        ax.set_title(n, fontsize=12)
        ax.set_xlabel("mm")
    axs[0].set_yticks(range(4), [r[3] for r in rows], fontsize=11.5)
    axs[0].set_ylim(3.6, -0.6)
    save(f, "fig12_monthly_models.png",
         "Source: <region>/monthly_models/main_contrasts.csv (exploratory; Nebraska P1 and Texas C1 evaluated just outside one third's range)")


def f13_gap(D):
    d = pd.read_csv(f"{RES}/primary_B/spec_check/dxirr_check.csv")
    f, ax = fig("In a dry year a 20 m field gives up at most a few per cent more ET than a 70 m field",
                "Extra July\u2013August ET lost by a 20 m vs a 70 m irrigated field, dry year (90th-percentile deficit) vs median year; 95% interval")
    w = 0.36
    for i, (s, n) in enumerate(ROWS3[:2]):
        cy = D[s][D[s].irr == 1]
        d50, d90 = np.percentile(cy.drop_duplicates(["county", "year"]).deficit_season_mm, [50, 90])  # per county-year
        k, et = (d90 - d50) / 200, cy.y.mean()
        for j, (sp, lab, c) in enumerate((("primary (as registered)", "as registered", INK2), ("+ D x Irr", "+ deficit \u00d7 irrigated", BLUE))):
            r = d[(d["sample"] == s) & (d.spec == sp)].iloc[0]
            g, lo, hi = -r.contrast_mm * k, -r.hi_mm * k, -r.lo_mm * k
            x = i + (j - 0.5) * w
            ax.bar(x, g, width=w * 0.9, color=c, label=lab if i == 0 else None)
            ax.plot([x, x], [lo, hi], color=INK, lw=1.6)
            ax.text(x, max(hi, 0) + 0.5, f"{g:.1f} mm\n{g / et:.1%} of ET", ha="center", va="bottom", fontsize=10.5, color=INK)
        print(s, "deficit p50/p90", round(d50, 1), round(d90, 1), "cohort ET", round(et, 1), "k", round(k, 4), flush=True)
        ax.text(i, -0.1, f"deficit {d50:.0f} \u2192 {d90:.0f} mm; cohort July\u2013August ET {et:.0f} mm",
                transform=ax.get_xaxis_transform(), ha="center", fontsize=10, color=INK2)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(range(2), [n for _, n in ROWS3[:2]], fontsize=12)
    ax.set_ylabel("mm more ET lost by the thin-aquifer field")
    ax.grid(axis="x", visible=False)
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(top=ax.get_ylim()[1] * 1.15)
    ax.legend(loc="upper left")
    save(f, "fig13_dry_year_gap.png", "Texas omitted: thickness not resolvable. Deficit percentiles over county-years with cohort cells. Source: dxirr_check.csv, primary_b.design")


ORANGES = LinearSegmentedColormap.from_list("oranges", ["#fde4d6", "#f6b08f", "#eb6834", "#b8461b", "#6e2507"])


def f15_error_map(D):
    """Next stpes.docx figure: the regions with thickness error. Per cohort cell: SE of A over its usable years,
    sqrt(wse^2 + bse^2) (wse = RMS water-table SE, bse = base SE), and the base's share of that variance."""
    co = {s: d[d.irr == 1].drop_duplicates("cell_id").assign(se=lambda x: np.sqrt(x.wse ** 2 + x.bse ** 2))
          for s, d in D.items()}
    med = {s: float(c.se.median()) for s, c in co.items()}            # title from the data, not typed
    short = {"kansas_2011_2015": "Kansas", "sw_nebraska": "Nebraska", "texas_high_plains": "Texas"}
    f, axs = fig("Median thickness error: " + ", ".join(f"{med[s]:.1f} m {short[s]}" for s in D),
                 "Standard error of saturated thickness A for each cohort cell, usable years (RMS); 15 m is the "
                 "poor-thickness limit (D25 / R09)", ncols=3)
    for ax, (s, d) in zip(axs, D.items()):
        c = co[s].copy()
        base_share = float(np.median(c.bse ** 2 / c.se ** 2))
        r = d[d.irr == 0].drop_duplicates("cell_id")
        ax.scatter(r.x5070 / 1e3, r.y5070 / 1e3, s=1.0, c="#e6e5df", lw=0, rasterized=True)
        c = c.sort_values("se")
        sc = ax.scatter(c.x5070 / 1e3, c.y5070 / 1e3, s=2.2, c=c.se, cmap=ORANGES, vmin=0, vmax=20, lw=0, rasterized=True)
        ax.set_title(f"{SAMPLES[s]}\nmedian {c.se.median():.1f} m · base {base_share:.0%}", fontsize=11)
        ax.set_aspect("equal")
        ax.grid(False)
        ax.tick_params(labelsize=9)
    f.subplots_adjust(left=0.04, right=0.98, top=0.82, bottom=0.2, wspace=0.15)
    cb = f.colorbar(sc, ax=list(axs), orientation="horizontal", fraction=0.04, pad=0.1, aspect=50, extend="max")
    cb.set_label("standard error of saturated thickness, m (rainfed cells in light grey)", color=INK2)
    cb.ax.axvline(15, color=INK, lw=1.5)
    cb.ax.text(15, 1.6, "15 m limit", transform=cb.ax.get_xaxis_transform(), ha="center", fontsize=10, color=INK)
    save(f, "fig15_thickness_error_map.png",
         "'base' = the base surface's median share of the error variance. Source: thickness_cell_year (wte_se_m "
         "calibrated to 95% coverage; base_se_m from the two base surfaces, D24 share); km, EPSG:5070", tight=False)


def f14_option_a():
    """Next stpes.docx figure: one forest plot of its primary test (Option A) in the four samples, and pooled."""
    base = f"{RES}/option_A_pool"
    per = pd.read_csv(f"{base}/samples.csv").set_index("sample")
    pool = pd.read_csv(f"{base}/pool.csv").iloc[0]
    nec = os.path.exists(f"{RES}/option_A_pool_necsd/pool.csv")
    rows = [("Kansas 2016–2024 (exploratory, pilot years)", per.loc["kansas_2016_2024"], ORANGE, False),
            ("Kansas 2011–2015", per.loc["kansas_2011_2015"], INK2, False),
            ("SW Nebraska 2016–2024", per.loc["sw_nebraska"], INK2, False)]
    if nec:
        pn = pd.read_csv(f"{RES}/option_A_pool_necsd/samples.csv").set_index("sample")
        rows.append(("SW Nebraska, + UNL-CSD wells (after the results)", pn.loc["sw_nebraska"], GREY, False))
    rows += [("Texas High Plains 2016–2024", per.loc["texas_high_plains"], INK2, False),
             ("Pool of the three confirmatory samples", pool, BLUE, True)]
    if nec:
        rows.append(("Pool, Nebraska with UNL-CSD wells", pd.read_csv(f"{RES}/option_A_pool_necsd/pool.csv").iloc[0],
                     BLUE, True))
    pv = f"{pool.contrast_mm:+.1f}".replace("-", "−")
    f, ax = fig(f"Next-steps primary (Option A): pooled {pv} mm, every sample negative",
                "Cohort cells, July–August ET over baseline-irrigated pixels: 20 m vs 70 m per 200 mm deficit; 95% interval; hollow = includes zero")
    for i, (lab, r, c, pl) in enumerate(rows):
        y = i + (0.5 if pl else 0)
        whisker(ax, y, r.contrast_mm, r.lo_mm, r.hi_mm, c, filled=sig(r.lo_mm, r.hi_mm), ms=10 if pl else 9)
        ax.text(max(r.hi_mm, 0) + 1, y, f"{r.contrast_mm:+.1f} ({r.lo_mm:+.1f} to {r.hi_mm:+.1f})".replace("-", "−"),
                va="center", fontsize=10.5, color=INK)
        ax.text(-0.02, y, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", color=INK,
                fontsize=11.5, fontweight="bold" if pl else "normal")
    n_samp = sum(1 for r in rows if not r[3])
    ax.axhline(n_samp - 0.25, color=AXIS, lw=1)
    ax.axvline(0, color=INK2, ls="--", lw=1.2)
    ax.set_yticks([])
    ax.set_ylim(len(rows) + 0.1, -0.7)
    ax.set_xlim(-42, 45)
    ax.set_xlabel("mm   (← thin-aquifer fields lose more ET)")
    f.tight_layout(rect=(0.25, 0.04, 1, 0.88))
    save(f, "fig14_option_A_forest.png", "Source: option_A_pool/ (and option_A_pool_necsd/), secondary_B; Kansas 2016–2024 from "
         "stage2/primary (never pooled). Pool: inverse variance, as Next stpes.docx defines it", tight=False)


def f16_wimas():
    """Next stpes.docx figure: WIMAS acres, withdrawal and depth against deficit by thickness class (Kansas,
    2011-2023, clean unit-years; stage2/wimas/models from phase3/wimas_models.py). Unit-demeaned, by deficit fifth."""
    W = os.path.join(RES, "..", "stage2", "wimas", "models")
    u = pd.read_parquet(f"{W}/panel_unit_year.parquet")
    c = pd.read_csv(f"{W}/contrasts.csv")
    c = c[c["sample"] == "all units"].set_index("outcome")
    u["fifth"] = pd.qcut(u.D, 5)
    u["cls"] = pd.cut(u.Abar, [-np.inf, 30, 50, np.inf], right=False, labels=["< 30 m", "30–50 m", "≥ 50 m"])
    a = c.loc["af"]
    f, axs = fig(f"Thin-aquifer rights pump {abs(a.contrast):.0f} acre-feet less per 200 mm more deficit",
                 "Kansas WIMAS 2011–2023 (exploratory), clean unit-years: change from each unit's own mean, by fifth "
                 "of the county seasonal deficit and thickness class", ncols=3)
    labs = {"acres_share": ("irrigated acres, % points of the unit's largest", 100.0),
            "af": ("withdrawal, acre-feet", 1.0), "depth_mm": ("applied depth, mm", 1.0)}
    for ax, (v, (lab, sc)) in zip(axs, labs.items()):
        u["dv"] = u[v] - u.groupby("unit")[v].transform("mean")
        for cls, col in zip(["< 30 m", "30–50 m", "≥ 50 m"], (ORANGE, INK2, BLUE)):
            g = u[u.cls == cls].groupby("fifth", observed=True).agg(x=("D", "median"), y=("dv", "mean"))
            ax.plot(g.x, g.y * sc, marker="o", ms=6, lw=2.2, color=col, label=cls)
        r = c.loc[v]
        num = f"{r.contrast * sc:+.2f} ({r.lo * sc:+.2f} to {r.hi * sc:+.2f})".replace("-", "−")
        ax.set_title(f"{lab}\n20 vs 70 m: {num}", fontsize=11)
        ax.axhline(0, color=INK2, lw=1)
        ax.set_xlabel("seasonal deficit, mm")
    axs[0].set_ylabel("change from the unit's own mean")
    axs[0].legend(loc="upper left", title="thickness (cell mean, capped 70 m)", title_fontsize=10)
    save(f, "fig16_wimas_by_thickness.png",
         "Curves descriptive (common weather not removed). Panel titles: task 11 model (unit, county-year effects; county "
         "clusters; uncorrected), per 200 mm. Source: stage2/wimas/models")


NM4 = {"kansas_2011_2015": "Kansas 2011–2015", "sw_nebraska": "SW Nebraska", "texas_high_plains": "Texas High Plains",
       "kansas_2016_2024": "Kansas 2016–2024 (exploratory)"}


def f17_yearly_gap():
    """Year-to-year thin-minus-thick gap (beyond rainfed) against the year's deficit (yearly_gap.py)."""
    y = pd.read_csv(f"{RES}/yearly_gap/yearly.csv")
    t = pd.read_csv(f"{RES}/yearly_gap/trend.csv").query("gap == 'beyond_rainfed'").set_index("sample")
    f, axs = fig("Year to year, the thin-aquifer gap does not widen in drier years",
                 "July–August ET anomaly, thin minus thick third, irrigated beyond rainfed (county effects), each year "
                 "against its seasonal deficit; 95% intervals", ncols=4)
    for ax, (s, n) in zip(axs, NM4.items()):
        g = y[y["sample"] == s]
        ax.errorbar(g.deficit_mm, g.beyond_rainfed_gap_mm, yerr=[g.beyond_rainfed_gap_mm - g.beyond_rainfed_lo,
                    g.beyond_rainfed_hi - g.beyond_rainfed_gap_mm], fmt="o", color=BLUE, ecolor=GREY, ms=6, capsize=0)
        for r in g.itertuples():
            ax.annotate(str(r.year)[2:], (r.deficit_mm, r.beyond_rainfed_gap_mm), xytext=(4, 3),
                        textcoords="offset points", fontsize=9, color=INK2)
        tr = t.loc[s]
        xs = np.linspace(g.deficit_mm.min(), g.deficit_mm.max(), 2)
        b = tr.slope_per_200mm / 200
        ax.plot(xs, g.beyond_rainfed_gap_mm.mean() + b * (xs - g.deficit_mm.mean()), color=ORANGE, lw=2)
        ax.axhline(0, color=INK2, lw=1)
        ax.set_title(f"{n.replace(' (exploratory)', '*')}\nslope {tr.slope_per_200mm:+.1f}\n({tr.lo:+.1f} to "
                     f"{tr.hi:+.1f}) per 200 mm".replace("-", "−"), fontsize=10)
        ax.set_xlabel("seasonal deficit, mm")
    axs[0].set_ylabel("thin − thick ET anomaly, mm")
    save(f, "fig17_yearly_gap.png", "* exploratory. Thirds cut on uncapped cohort thickness. Labels: year (20xx). "
         "Orange: OLS across years, t(years − 2) interval. Source: replication/yearly_gap")


def f18_factors():
    """Linear (LMG share of R2) and non-linear (permutation importance) contributions (factor_importance.py)."""
    lin = pd.read_csv(f"{RES}/factor_importance/linear.csv")
    nl = pd.read_csv(f"{RES}/factor_importance/nonlinear.csv")
    sk = pd.read_csv(f"{RES}/factor_importance/skill.csv").set_index("sample")
    m = lin.merge(nl, on=["sample", "factor"])
    lab = {"thickness_m": "thickness", "depth_to_water_m": "depth to water", "rzws_mm": "root-zone storage",
           "corn_years": "corn years", "irr_years": "irrigated years", "irrigated_fraction": "irrigated fraction",
           "county_mean_deficit_mm": "county mean deficit", "limit_share": "pumping limit",
           "rainfed_sensitivity_county": "rainfed response (place)"}
    f, axs = fig("Little of the drought sensitivity is explained, and thickness adds little",
                 "Per-cell drought sensitivity of July–August ET: linear R² split by factor (LMG, bars) and "
                 "boosting permutation importance on held-out counties (dots)", ncols=4, sharey=True)
    order = list(lab)
    for ax, (s, n) in zip(axs, NM4.items()):
        g = m[m["sample"] == s].set_index("factor").reindex(order)
        yy = np.arange(len(order))
        ax.barh(yy, g.lmg_r2, color=[ORANGE if k == "thickness_m" else BLUE for k in order], height=0.6)
        ax.plot(g.permutation_importance_r2.clip(lower=0), yy, "o", color=INK, ms=5)
        r = sk.loc[s]
        ax.set_title(f"{n.replace(' (exploratory)', '*')}\nR² {r.r2_linear_in_sample:.2f}; held-out counties:\n"
                     f"linear {r.r2_linear_oof:.2f}, boosting {r.r2_boosting_oof:.2f}".replace("-", "−"), fontsize=10)
        ax.set_xlabel("R² contribution")
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(np.arange(len(order)), [lab[k] for k in order], fontsize=10)
    axs[0].invert_yaxis()
    save(f, "fig18_factor_contributions.png", "* exploratory. Dots: drop in held-out R² when shuffled (negative as "
         "0). Sensitivity: within-cell slope of ET on deficit. Source: replication/factor_importance")


def main():
    os.makedirs(OUT, exist_ok=True)
    for g in (f03_kriging, f04_base, f05_version, f06_power, f07_forest, f08_spec, f09_loo, f11_secondary, f12_monthly,
              f14_option_a, f16_wimas):
        g()
    D = designs()
    for g in (f01_map, f02_hist, f10_binned, f13_gap):
        g(D)


if __name__ == "__main__":
    main()
