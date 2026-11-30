"""Nov27 plan (06_Aquifer Thickness and Evapotranspiration_Nov27.docx), Task 3 tables and figures, and the full
results record RESULTS.md. Every number in the tables comes from the Task 1 / Task 2 CSVs, never typed by hand.
Inputs:  pilot/results/nov27_plan/task1/*.csv (models_ad.py), task2/*.csv (recovery.py summary)
Writes:  pilot/results/nov27_plan/tables/{table1,table2,table2_pool,table3,table3_brackets}.csv
         pilot/results/nov27_plan/figures/{fig2_thickness,fig3_contrasts,fig4_recovery}.png
         pilot/results/nov27_plan/RESULTS.md
Run:     python -m report_builders.nov27_report     (REPORT_FIG_DPI=300 for print copies)
Not yet: Figure 1 (coverage map, after the extension screening), Figures S1-S3, Tables S1, S2, S4.
"""
import os

import numpy as np
import pandas as pd

from .report_figures import BLUE, GREY, INK, INK2, ORANGE, fig, save, sig, whisker

ROOT = os.path.join(os.path.dirname(__file__), "..", "pilot", "results", "nov27_plan")
T1, T2 = f"{ROOT}/task1", f"{ROOT}/task2"
TAB, FIG = f"{ROOT}/tables", os.path.abspath(f"{ROOT}/figures")
NM = {"kansas_2011_2015": "Kansas 2011–2015", "sw_nebraska": "SW Nebraska", "texas_high_plains": "Texas High Plains",
      "kansas_2016_2024": "Kansas 2016–2024*"}
ET = {"kansas_2011_2015": "OpenET v2.0", "sw_nebraska": "OpenET v2.1", "texas_high_plains": "OpenET v2.1",
      "kansas_2016_2024": "OpenET v2.1"}
YRS = {"kansas_2011_2015": "2011–2015", "sw_nebraska": "2016–2024", "texas_high_plains": "2016–2024",
       "kansas_2016_2024": "2016–2024"}


def md(df, digits=2):
    """DataFrame -> Markdown table (tabulate is not installed)."""
    f = lambda v: (f"{v:.{digits}f}" if isinstance(v, (float, np.floating)) and np.isfinite(v)
                   else "" if isinstance(v, float) else str(v))
    rows = [" | ".join(map(str, df.columns)), " | ".join("---" for _ in df.columns)]
    rows += [" | ".join(f(v) for v in r) for r in df.itertuples(index=False)]
    return "\n".join(f"| {r} |" for r in rows)


def load():
    return dict(models=pd.read_csv(f"{T1}/models.csv"), pool=pd.read_csv(f"{T1}/pool.csv"),
                info=pd.read_csv(f"{T1}/model_info.csv"), support=pd.read_csv(f"{T1}/support.csv"),
                ledger=pd.read_csv(f"{T1}/ledger.csv"), wva=pd.read_csv(f"{T1}/w_vs_a.csv"),
                perf=pd.read_csv(f"{T2}/performance.csv"), br=pd.read_csv(f"{T2}/brackets.csv"))


def table1(D):
    s, led = D["support"], D["ledger"]
    rows = []
    for k in NM:
        g = s[s["sample"] == k].set_index("group")
        lk = led[led["sample"] == k]
        drop = lambda grp: int(lk[lk.group == grp].dropped.sum())
        rows.append(dict(sample=NM[k], et=ET[k], years=YRS[k], cohort_cells=int(g.loc["cohort", "cells"]),
                         rainfed_cells=int(g.loc["rainfed", "cells"]), cell_years=int(g.cell_years.sum()),
                         dry_county_years=int(g.loc["cohort", "dry_county_years"]),
                         excluded_cohort_cell_years=drop("cohort"), excluded_rainfed_cell_years=drop("rainfed"),
                         cohort_thk_p10_p50_p90=f"{g.loc['cohort', 'thk_p10']:.0f} / {g.loc['cohort', 'thk_p50']:.0f} / "
                                                f"{g.loc['cohort', 'thk_p90']:.0f}",
                         cohort_below30_above50=f"{int(g.loc['cohort', 'below_30m'])} / {int(g.loc['cohort', 'above_50m'])}",
                         rainfed_below30_above50=f"{int(g.loc['rainfed', 'below_30m'])} / {int(g.loc['rainfed', 'above_50m'])}",
                         thk_se_p50_m_cohort_rainfed=f"{g.loc['cohort', 'se_p50']:.1f} / {g.loc['rainfed', 'se_p50']:.1f}"))
    return pd.DataFrame(rows)


def table2(D):
    m = D["models"]
    m = m[(m.se_type == "fixest") & m.version.isin(["uncorrected", "corrected (share 0.5)"]) & m.contrast_mm.notna()]
    t = m[["sample", "model", "effect", "version", "contrast_mm", "se_mm", "lo_mm", "hi_mm", "counties", "n"]].copy()
    t["sample"] = t["sample"].map(NM)
    t["n"] = t.n.astype(int)
    t["counties"] = t.counties.astype(int)
    p = D["pool"]
    return t.reset_index(drop=True), p[p.model.isin(["c", "d"])].reset_index(drop=True)


def table3(D):
    p = D["perf"]
    p = p[(p.P == 0) & p.C.isin([0, -10, -20]) & p.case.isin(["none", "share 0.5"]) & p.model.isin(["a", "c", "d"])]
    t = p[["sample", "model", "version", "case", "C", "target", "valid", "failed", "bias", "rmse", "coverage",
           "detect_all", "reject_any"]].copy()
    t["sample"] = t["sample"].map(NM)
    br = D["br"].copy()
    br["sample"] = br["sample"].map(NM)
    return t.reset_index(drop=True), br


def fig2(D):
    s = D["support"]
    f, axs = fig("Figure 2. Thickness and its uncertainty by sample and group",
                 "Cell-mean saturated thickness (uncapped), 10th-50th-90th percentile; right: standard error of "
                 "thickness (water table and base combined)", ncols=2)
    for ax, (lo, mid, hi), lab in ((axs[0], ("thk_p10", "thk_p50", "thk_p90"), "thickness (m)"),
                                   (axs[1], ("se_p10", "se_p50", "se_p90"), "standard error (m)")):
        for i, k in enumerate(NM):
            for j, (g, c) in enumerate((("cohort", BLUE), ("rainfed", ORANGE))):
                r = s[(s["sample"] == k) & (s.group == g)].iloc[0]
                y = i + (0.18 if j == 0 else -0.18)
                whisker(ax, y, r[mid], r[lo], r[hi], c)
                if ax is axs[0]:
                    ax.text(r[hi] + 3, y, f"<30 m: {int(r.below_30m)}  >50 m: {int(r.above_50m)}", va="center",
                            fontsize=8.5, color=INK2)
        ax.set_yticks(range(len(NM)), list(NM.values()))
        ax.set_xlabel(lab)
        ax.invert_yaxis()
    axs[0].axvline(20, color=GREY, lw=0.8, ls=":")
    axs[0].axvline(70, color=GREY, lw=0.8, ls=":")
    axs[0].plot([], [], "o", color=BLUE, label="cohort (irrigated)")
    axs[0].plot([], [], "o", color=ORANGE, label="rainfed")
    axs[0].legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    save(f, f"{FIG}/fig2_thickness.png", "Dotted lines: 20 m and 70 m, the contrast ends. Counts are cells. "
         "*Kansas 2016–2024 exploratory. Source: task1/support.csv")


def fig3(D):
    m = D["models"]
    m = m[(m.se_type == "fixest") & (m.version == "uncorrected")]
    rows = [("a", "cohort slope"), ("b", "rainfed slope"), ("c", "between groups (cohort minus rainfed)"),
            ("d", "between groups (cohort minus rainfed)")]
    f, axs = fig("Figure 3. Thickness contrasts of models a–d by region",
                 "July–August ET, 20 m minus 70 m, per 200 mm more deficit (mm); 95% interval (fixest SE, t(G−1)); "
                 "hollow: includes zero", ncols=2, gridspec_kw=dict(width_ratios=[3, 1]))
    ax, labels, y = axs[0], [], 0
    for k in NM:
        for mod, eff in rows:
            r = m[(m["sample"] == k) & (m.model == mod) & (m.effect == eff)].iloc[0]
            c = ORANGE if k == "kansas_2016_2024" else (BLUE if mod in ("c", "d") else INK2)
            whisker(ax, y, r.contrast_mm, r.lo_mm, r.hi_mm, c, filled=sig(r.lo_mm, r.hi_mm))
            labels.append(f"{NM[k]} · {mod} {'(group-specific)' if mod in 'ab' else '(between groups)'}")
            y += 1
        y += 0.6
    ax.set_yticks([i + 0.6 * (i // 4) for i in range(len(labels))], labels, fontsize=8.5)
    ax.axvline(0, color=GREY, lw=1)
    ax.invert_yaxis()
    ax.set_xlabel("mm")
    p = D["pool"]
    p = p[(p.left_out == "none") & p.effect.str.startswith("between")]
    for i, r in enumerate(p.itertuples()):
        whisker(axs[1], i, r.contrast_mm, r.lo_mm, r.hi_mm, BLUE, filled=sig(r.lo_mm, r.hi_mm), ms=10)
    axs[1].set_yticks(range(len(p)), [f"pool, model {x}" for x in p.model])
    axs[1].set_ylim(-1, len(p))
    axs[1].axvline(0, color=GREY, lw=1)
    axs[1].invert_yaxis()
    axs[1].set_title("Pooled (descriptive)", fontsize=11, color=INK2)
    save(f, f"{FIG}/fig3_contrasts.png", "Pools: inverse variance over the three confirmatory samples. *Kansas "
         "2016–2024 exploratory, not pooled. Source: task1/models.csv, pool.csv")


def fig4(D):
    p = D["perf"]
    p = p[(p.P == 0) & (p.C == -10) & p.model.isin(["a", "c", "d"])]
    f, axs = fig("Figure 4. Recovery of a planted −10 mm effect (P = 0)",
                 "Bias (mm), 95% coverage and all-draw detection; grey: no thickness error, blue: base share 0.5; "
                 "circle uncorrected, diamond corrected", ncols=3)
    for ax, col, lab in zip(axs, ("bias", "coverage", "detect_all"), ("bias (mm)", "coverage", "detection")):
        y, ticks = 0, []
        for k in NM:
            for mod in "acd":
                for case, c, dc in (("none", INK2, 0.0), ("share 0.5", BLUE, 0.3)):
                    for ver, mk, dy in (("uncorrected", "o", -0.12), ("corrected", "D", 0.12)):
                        r = p[(p["sample"] == k) & (p.model == mod) & (p.case == case) & (p.version == ver)]
                        if len(r) and np.isfinite(r[col].iloc[0]):
                            v = float(np.clip(r[col].iloc[0], -15, 15)) if col == "bias" else r[col].iloc[0]
                            ax.plot(v, y + dy + dc, mk, color=c, ms=5)
                ticks.append((y + 0.15, f"{NM[k]} · {mod}"))
                y += 1
            y += 0.5
        ax.axvline({"bias": 0, "coverage": 0.95, "detect_all": 0.8}[col], color=GREY, lw=1, ls="--")
        ax.set_xlabel(lab)
        ax.invert_yaxis()
        ax.set_yticks([t for t, _ in ticks], [l for _, l in ticks] if ax is axs[0] else [], fontsize=7.5)
    save(f, f"{FIG}/fig4_recovery.png", "Bias clipped at ±15 mm (Texas corrected fits are unstable). Dashed: "
         "0 mm, 95% coverage, 80% detection. Full grid: task2/performance.csv (Table S3)")


TEXT_TOP = """# Nov27 plan: results and inferences (living record)

Built by `report_builders/nov27_report.py` from the result CSVs (tables are generated, numbers are never typed
by hand); rebuild after any rerun. Plan: `06_Aquifer Thickness and Evapotranspiration_Nov27.docx`. Status of the
work: Task 1 core and Task 2 complete; Task 3 started (Tables 1-3, Figures 2-4); Task 1 extension and Task 2
supporting-evidence audit not done yet. All of this is exploratory follow-up, recorded in
`pilot/analysis_plan.md` section 10 (rows of 2026-11-29).

## 0. The headline in plain words

1. **Model c's between-group contrast is not trustworthy in this design.** The recovery simulation (Task 2), whose
   baseline keeps the data's own group-specific county-by-year differences, shows model c reporting an effect when
   none was planted: bias -1.6 mm (Kansas 2011-15), -1.0 (Kansas 2016-24), -4.9 (SW Nebraska), -2.7 (Texas). The
   observed Nebraska c contrast (-4.79 mm) is the same size as that bias. Null rejection of c reaches 28% in
   Nebraska.
2. **Model d, which gives each group its own county-by-year effects, behaves well** (bias within 0.2 mm without
   thickness error, coverage 0.90-0.94) and finds no between-group thickness effect: pooled d -0.88 mm
   [-4.34, 2.57] against pooled c -3.03 mm [-5.64, -0.41].
3. **Thickness error weakens uncorrected estimates by about 35% in Kansas and about 90% in Texas** (share 0.5);
   the correction restores them in Kansas and Nebraska and is unstable in Texas.
4. **Power (model d, corrected, strict calibration rule):** Kansas 2011-15 detects 5-10 mm (pass in every error
   case); Kansas 2016-24 5-10 mm without error, 10-20 mm with error (pass); Nebraska 10-20 mm (pass at shares
   0.25 and 0.5 only); Texas cannot detect even 30 mm (fail everywhere). So the Kansas null for model d is an
   informative null: an effect of 10 mm or more would very likely have been seen.
5. **Group-specific slopes are negative in every sample** (cohort slope a: -2.34, -6.00, -7.62, -5.75 mm;
   rainfed slope b: -0.74, -6.27, -16.89, -3.96), and are similar between the groups. Thinner aquifer goes with
   lower drought ET in both irrigated and rainfed cells, so most of it is not specific to irrigation.
"""

TEXT_T1 = """
## 1. Task 1: panels, support and models a-d

### 1.1 Samples and support (Table 1)

Panel: cell-years with valid whole-cell July-August ensemble ET (W), usable thickness (D25), May-September deficit
and all controls; groups fixed from the baseline years, so cohort cells that later stopped irrigating are kept.
Thickness is capped at 70 m for the models; counts below 30 m and above 50 m are of uncapped cell means.

**Inference.** Texas is limited by thickness quality, not by ET: the usable-thickness rule (D25) removes 113,225 of
124,443 cohort cell-years (91%) and 60,518 of 75,879 rainfed cell-years (80%), leaving 11,206 and 15,304. Texas
cells are also thin (cohort median 17 m; 3,125 of 3,522 cohort cells below 30 m) with the largest thickness errors
(median standard error 14.0 m), so the 20-70 m contrast rests on few cells above 50 m (229 cohort, 81 rainfed).
Nebraska is the opposite: thick cohort cells (median 86 m; 5,625 above 50 m) but few below 30 m (341).
"""

TEXT_T1_MODELS = """
### 1.2 Models a-d (Table 2)

Contrast: July-August ET of a 20 m cell minus a 70 m cell, per 200 mm more seasonal deficit (mm); negative = thin
aquifer loses more ET in drought. Fixest-type standard errors, county clusters, t(G - 1).
Model c reproduces the earlier completed Option B (Kansas 2011-15 -2.32, Nebraska -4.79, Texas +2.59). In model d
the group-specific slopes equal models a and b exactly (each group gets its own county-by-year effects), and the
between-group contrast shrinks towards zero (Kansas 2011-15 -1.59, Nebraska +0.27, Texas +9.26, Kansas 2016-24
-1.79; all intervals include zero). Absorbed terms: D x Irr in model d (all samples), limit and limit x Irr in
Nebraska (constant within cells), limit in a and b for Nebraska and in a for Texas, limit x Irr in Texas d.

**Inference.** Most of model c's between-group difference comes from irrigated and rainfed cells in the same
county responding differently in the same year, not from thickness. Once that is absorbed (model d), there is no
evidence that thickness matters more for irrigated than for rainfed cells.

Corrected estimates (share 0.5) move away from zero as expected (Kansas 2011-15 a -5.47, c -2.64; Nebraska a -7.60,
c -5.27); Texas has no corrected rows (S - G not positive definite, and the plan's section 7 rule). In Kansas
2016-24 the corrected d between-group contrast is unstable (+451.71 mm, interval -287 to 1191): S - G is close to
singular there; do not interpret it.
"""

TEXT_WVA = """
### 1.3 Whole cell (W) against baseline-irrigated pixels (A), model a, identical cohort rows

The two outcomes agree in sign everywhere; A is larger in Texas (-13.00 against -7.62) and smaller in Nebraska
(-4.81 against -5.95), with wider intervals.
"""

TEXT_T2 = """
## 2. Task 2: recovery simulation

Design (`pilot/recovery_plan.md`, committed 3322973 before any draw; seed amendment 8ef96d6): 500 paired draws per
sample and error case; baseline = model d without its thickness terms, fitted values plus residuals times one
Rademacher sign per county; planted (C x I + P) x (70 - Tc)/50 x D/200, C in {0, -5, -10, -20, -30}, P in {0, -5};
targets a = C + P, b = P, c = d = C; thickness error before capping at base shares 0.25, 0.5, 1.0 with the sample's
correlograms; corrected fits recompute S - G from the simulated measurements. Checks passed: exact recovery with no
baseline, noise or error (1e-6 mm), combined-scenario fits equal to direct fits on the first 5 draws of every case.

### 2.1 Bias, coverage and detection (Table 3: C = 0, -10, -20; P = 0; no error and share 0.5)
"""

TEXT_T2_INF = """
**Inferences.**

- *Model c is biased under this baseline* (see section 0). Its null rejection: Kansas 2011-15 3.8%, Kansas 2016-24
  1.0%, Nebraska 28.4%, Texas 0.4% (no error). Low rejection in Kansas 2016-24 and Texas means its intervals are
  also too wide there; c is not calibrated in 14 of its 16 corrected runs.
- *Model d is unbiased* without error (|bias| <= 0.2 mm) with coverage 0.90-0.94.
- *Uncorrected estimates are attenuated by thickness error*: at share 0.5 and C = -10 the bias is about +3.5 mm in
  Kansas (a, d), +1.5 to +1.8 mm in Nebraska and about +9 mm in Texas, and coverage drops to 0.13-0.56 in Kansas
  and Texas.
- *The correction restores Kansas and Nebraska* (bias within about 0.5 mm, coverage about 0.93-0.95) but not
  Texas (RMSE 50-200 mm; 10-45 of 500 corrected fits fail at shares 0.5-1.0).
- *Nebraska's 13 county clusters are too few* for honest intervals in the single-group models: null rejection
  13% (a) and 17% (b), coverage 0.87 and 0.83.
- *Kansas thickness errors are large relative to thickness*: 1,100-1,700 cells get negative measured thickness at
  shares 0.25-1.0 (kept as drawn).
- *Condition:* the baseline is model d's fit, so d's structure is the assumed truth; c's bias is what c gives if
  the group-specific county-by-year differences are real, not proof that they are.

### 2.2 Detection brackets, every run, strict calibration rule

Rule (chosen 2026-11-29, before any draw): pass when null any-sign rejection lies inside its 95% Monte Carlo band
around 5% (about 3.1-6.9% with 500 valid draws) and coverage is at least 92.5% at every tested C. Failed brackets
stay in the table and are not quoted as detection limits.
"""

TEXT_AUDIT = """
### 2.3 Supporting evidence audit (Table S4; `replication/support_audit.py`, `task2_support/`)

Checked against the Nov27 rules. **Findings:**

- **Zeros.** The KGS points-of-diversion table holds no blanks: every point-year has a number, and about 62% of
  point-years are 0 acre-feet on 0 acres. A reported zero therefore cannot be told from a missing report in this
  table. The 2026-11-25 WIMAS models dropped every zero-use unit-year (50,072); the Nov27 rule keeps reported zeros
  in the withdrawal and acreage models. Refitted with zeros kept (assuming each 0 is a reported zero; Kansas
  requires annual reports), the withdrawal contrast strengthens from -4.92 to -8.27 acre-feet per unit (20 m minus
  70 m, per 200 mm deficit; both intervals below zero), because thin-aquifer units more often report no use in
  drought. Applied depth is unchanged (-2.64 against -2.71 mm; includes zero), as it is defined only on positive
  acres. Corn units: no thickness effect under either rule.
- **Applied depth formula** is as required: withdrawal / that year's positive reported acres x 304.8 mm, undefined
  at zero acres (`wimas_panel.py`); 272 unit-years above 1,000 mm are screened from the depth model only.
- **Linkage.** 21,205 units (points joined by shared rights); 14,138 with all points in one quarter section;
  5,615 linked points are absent from the use table. Of 11,728 active one-cell units, 3,331 (28%) report more
  acres than their quarter section holds (856 more than twice): a diversion point's cell is not its place of use.
  In the 50-unit hand check, 35 were consistent with mapped irrigation, 9 had acres differing from the map and 6
  were not on mapped irrigation.
- **Populations and denominators** of the retention/prevalence results are listed below; every share is a share
  of selected cells or units, not a cropland-area fraction.
- **Pumping-ET associations** (WIMAS (b)-(d)) remain exploratory: annual pumping and July-August ET do not
  identify irrigation efficiency.
"""

TEXT_EXT = """
## 3. Whole-High-Plains extension: screening (steps 4.1-4.2; Figure 1; `extension/screen.csv`)

No ET-thickness result of any new county has been examined. Every county overlapping the aquifer was screened on
ET coverage, wells for thickness validation (>= 2 readings 2016-2024), LANID-irrigated area below 30 m and above
50 m (Haacker 2015 thickness), and irrigation-source records. Thresholds are PROPOSED, not decided (>= 10 wells,
>= 10 km2 thin and thick irrigated). **43 non-study counties pass the proposed screen:** Nebraska 13 with ET on
disk and 23 after the extension export; Colorado 3 and Oklahoma 4 with ET on disk. Kansas's 19 non-study counties
fail only because the merged well file holds USGS wells alone there (median 0 wells); KGS water levels would change
that. New Mexico, Wyoming and South Dakota counties fail on wells or thickness contrast.
"""

TEXT_END = """
## 4. Earlier exploratory analyses of this period (28-29 November; numbers from their own outputs)

- **Drought timing** (`replication/drought_timing.py`; results `replication/drought_timing/`): irrigated ET in
  Kansas 2011-15 rose in June-July of dry seasons (+16, +18 mm) and fell below normal by September (-20 mm); in
  Texas irrigated ET fell with rainfed ET from July (extra ET about 0 after June); no decline of extra ET per
  100 mm deficit from the first to later dry seasons (Kansas 2011-15 20.8 vs 23.4; Nebraska 18.2 vs 27.8).
- **Rainfed cropland, shallow vs deep water table**: no groundwater signal (gaps within about +-5 mm).
- **Natural vegetation near wells** (`replication/natural_spell.py`; `results/natural_vegetation_buffer/`): SW
  Nebraska shows a buffer that rises and plateaus through a dry spell (+1, +9, +12, +15 mm at 0, 1, 2, 3+ months;
  2022 +6, +14, +15, +15); shallow-site ET falls about 13 mm and holds while deep sites keep falling; Texas none;
  Kansas not testable (too few deep wells in the merged well file).
- **GDE thickness** (`replication/gde_thickness.py`; `results/gde_thickness/`): no consistent effect of aquifer
  thickness on ET of groundwater-dependent vegetation at fixed depth (ECOSTRESS +0.03 mm/day per 100 m at 0-2 m
  only; SSEBop mostly negative, thin-aquifer GDEs being high-ET edge valleys; OpenET 30 m not significant).

## 5. Still to do (from the Nov27 plan)

- Extension step 4.3 (needs the analyst's yes per item): run the OpenET export (19 tiles, May-Sep 2016-2024, about
  31 GB; `Colab notebooks/OpenET_v2_1_HP_extension.ipynb`); fix the screening thresholds; download for the
  qualifying regions: Nebraska irrigation-source and pumping-limit (NRD) records, Colorado CDSS and well levels,
  Oklahoma OWRB levels and permits, KGS water levels for Kansas, PLSS sections outside KS/NE/TX
  (`pilot/extension_downloads.md`). Step 4.4: cells, thickness (kriging test), then the frozen models a-d.
- Task 3: Figures S1-S3, Tables S1, S2, captions and the editable docx.
"""


def main():
    os.makedirs(TAB, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)
    D = load()
    t1 = table1(D)
    t2, t2p = table2(D)
    t3, br = table3(D)
    for name, t in (("table1", t1), ("table2", t2), ("table2_pool", t2p), ("table3", t3), ("table3_brackets", br)):
        t.to_csv(f"{TAB}/{name}.csv", index=False)
    fig2(D)
    fig3(D)
    fig4(D)
    wva = D["wva"]
    wva = wva[wva.se_type == "fixest"][["sample", "outcome", "contrast_mm", "lo_mm", "hi_mm", "n"]]
    info = D["info"][["sample", "model", "n", "cells", "counties", "absorbed_dropped"]]
    pool = t2p[["model", "effect", "left_out", "contrast_mm", "lo_mm", "hi_mm", "weight_kansas_2011_2015",
                "weight_sw_nebraska", "weight_texas_high_plains"]]
    brk = br[["sample", "model", "version", "case", "bracket_80pct", "calibrated", "null_reject_any", "min_coverage",
              "detect_all_C5", "detect_all_C10", "detect_all_C20", "detect_all_C30"]]
    led = D["ledger"][["sample", "group", "step", "filter", "cell_years", "dropped"]]
    parts = [TEXT_TOP, TEXT_T1, "Table 1.\n\n" + md(t1, 0), "\nExclusion ledger (cell-years kept at each filter):\n\n"
             + md(led, 0), TEXT_T1_MODELS, "Table 2 (uncorrected and corrected share 0.5; fixest SE).\n\n" + md(t2),
             "\nModel rows and absorbed terms:\n\n" + md(info, 0),
             "\nPooled c and d (three confirmatory samples; weights; leave one region out):\n\n" + md(pool),
             TEXT_WVA, md(wva), TEXT_T2, md(t3, 3), TEXT_T2_INF, md(brk, 3)]
    sup = f"{ROOT}/task2_support"
    if os.path.exists(f"{sup}/wimas_zero_rule.csv"):
        z = pd.read_csv(f"{sup}/wimas_zero_rule.csv")[["zero_rule", "sample", "outcome", "outcome_mean", "contrast",
                                                         "lo", "hi", "n", "units", "counties", "zero_unit_years"]]
        z.to_csv(f"{TAB}/tableS4_wimas.csv", index=False)
        parts += [TEXT_AUDIT, "WIMAS task 11 under the two zero rules (uncorrected; outcome units):\n\n" + md(z, 3),
                  "\nLinkage counts:\n\n" + md(pd.read_csv(f"{sup}/linkage.csv"), 0),
                  "\nPopulations, endpoints and denominators:\n\n" + md(pd.read_csv(f"{sup}/populations.csv"), 0)]
    scr = f"{ROOT}/extension/screen.csv"
    if os.path.exists(scr):
        s = pd.read_csv(scr, dtype={"GEOID": str, "STATEFP": str})
        g = s[s.study.isna()].groupby(["STATEFP", "et_status"]).agg(
            counties=("GEOID", "size"), aquifer_km2=("aquifer_km2", "sum"), wells=("wells", "sum"),
            irr_below30_km2=("irr_below30_km2", "sum"), irr_above50_km2=("irr_above50_km2", "sum"),
            pass_proposed=("proposed_screen", "sum")).reset_index()
        parts += [TEXT_EXT, md(g, 0)]
    parts.append(TEXT_END)
    with open(f"{ROOT}/RESULTS.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts) + "\n")
    print("wrote RESULTS.md and tables")


if __name__ == "__main__":
    main()
