"""Kansas pumping check (analysis_plan.md section 10, row of 2026-11-25): does the thickness effect seen in ET also
appear in reported pumping? EXPLORATORY (Kansas); reported alone, never pooled. Uncorrected estimates only.

(a) Task 11 of Next stpes.docx: WIMAS clean unit-years 2011-2023 (wimas_panel.py; no flag), unit and county-by-year
    effects, Abar x D, LEMA (D36) alone and x D, county clusters, t(G-1). Contrast beta x (20 - 70) x 200 mm in the
    outcome's units. Outcomes: acres share, withdrawal (acre-feet), applied depth (mm). All units; corn units.
(b) The same model on clear-link units in cohort cells, 2016-2023, with applied depth and with July-August ET
    (ensemble, baseline-irrigated pixels) on the identical unit-years.
(c) After Ott et al. (2024): applied depth against Net ET = June-August ET minus June-August county precipitation on
    the units of (b); pooled OLS and with unit and year effects.
(d) Dry-minus-normal change in applied depth beside the change in July-August ET, by thickness class (units of (b)).
D = May-September gridMET grass reference ET minus rain (D01); dry = D20 over the 2011-2023 county-years.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.phase3.wimas_models
"""
import os

import numpy as np

from .stage2_primary import A_HI, A_LO, LEMAS, PER_MM
from .wimas_panel import OUT as WIMAS, YEARS

OUT = f"{WIMAS}/models"
K = (A_LO - A_HI) * PER_MM
CORRECT = os.environ.get("REP_CORRECT") == "1"     # plan section 10, 2026-11-25: corrected rows, *_corrected files
CLASSES = [(0, 30, "< 30 m"), (30, 50, "30-50 m"), (50, np.inf, ">= 50 m")]


def contrast(d, y, label, draws=None, cellcode=None, **meta):
    """Task 11 model on d (columns y, Abar, D, lema, unit, county, year); one result row."""
    from ..common import stats
    d = d[np.isfinite(d[y].to_numpy(float))].reset_index(drop=True)
    D_ = d.D.to_numpy(float)
    X = np.column_stack([d.Abar.to_numpy(float) * D_, d.lema.to_numpy(float), d.lema.to_numpy(float) * D_])
    fe = [d.unit.to_numpy(), (d.county.astype(str) + "_" + d.year.astype(str)).to_numpy()]
    f = stats.fe_ols(d[y].to_numpy(float), X, fe=fe, cluster=d.county.to_numpy())
    base = dict(test=label, outcome=y, outcome_mean=float(d[y].mean()), n=int(f["n"]), units=int(d.unit.nunique()),
                counties=int(f["n_clusters"]), years=f"{d.year.min()}-{d.year.max()}",
                dry_county_years=int(d.loc[d.dry, ["county", "year"]].drop_duplicates().shape[0]),
                lema_unit_years=int(d.lema.sum()), **meta)
    out = [("uncorrected", f["beta"], f["cov"], {})]
    if draws is not None:                                     # errors-in-variables, as stage2_primary.estimate
        from .stage1 import gram
        Xw = stats.within(X, fe)
        S = Xw.T @ Xw
        for ver, dr in draws.items():                         # every error version (Next stpes.docx item 5)
            G = gram(D_[:, None], fe, dr[:, d.cell_id.map(cellcode).to_numpy()], X.shape[1] - 1)
            lam = float(np.linalg.eigvalsh((S - G + (S - G).T) / 2).min())
            diag = dict(min_eig_S_minus_G=lam, diagG_over_S=float(G[0, 0] / S[0, 0]))
            if lam > 0:
                Li = np.linalg.pinv(np.linalg.pinv(S) @ (S - G))
                out.append((ver, Li @ f["beta"], Li @ f["cov"] @ Li.T, diag))
            else:
                out.append((ver, None, None, dict(diag, note="S - G not positive definite")))
    rows = []
    for ver, b, V, extra in out:
        if b is None:
            rows.append(dict(base, version=ver, **extra))
            continue
        se_c = float(np.sqrt(max(V[0, 0], 0))) * abs(K)
        se = se_c * float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1)))                       # fixest headline, current beside (2026-11-26)
        lo, hi = stats.ci95(float(b[0] * K), se, f["n_clusters"])
        lc, hc = stats.ci95(float(b[0] * K), se_c, f["n_clusters"])
        rows.append(dict(base, version=ver, contrast=float(b[0] * K), se=se, lo=float(lo), hi=float(hi),
                         se_current=se_c, lo_current=float(lc), hi_current=float(hc), **extra))
    return rows if draws is not None else rows[0]


def net_et_fit(m):
    """Applied depth on Net ET: pooled OLS and with unit + year effects; county clusters; R2 within the effects."""
    from ..common import stats
    x, y = m.net_et_mm.to_numpy(float), m.depth_mm.to_numpy(float)
    out = []
    for label, fe in (("pooled OLS", []), ("unit and year effects", [m.unit.to_numpy(), m.year.to_numpy()])):
        f = stats.fe_ols(y, x, fe=fe, cluster=m.county.to_numpy())
        b, se = float(f["beta"][0]), float(f["se"][0])
        lo, hi = stats.ci95(b, se, f["n_clusters"])
        yw = stats.within(y, fe) if fe else y - y.mean()
        r2 = 1 - float(np.sum(f["resid"] ** 2) / np.sum(yw ** 2))
        out.append(dict(fit=label, slope_mm_per_mm=b, lo=float(lo), hi=float(hi),
                        intercept_mm=float(y.mean() - b * x.mean()) if not fe else np.nan,
                        r2=r2, n=int(f["n"]), units=int(m.unit.nunique()), counties=int(f["n_clusters"])))
    return out


def dry_minus_normal(m):
    """Per unit: mean over dry years minus mean over normal years (depth and July-August ET), then by class;
    interval = mean +/- 1.96 SE across units (units not independent within counties: descriptive only)."""
    g = m.groupby(["unit", "dry"])[["depth_mm", "et_julaug_mm"]].mean().unstack("dry").dropna()
    ch = g.xs(True, axis=1, level="dry") - g.xs(False, axis=1, level="dry")
    ch = ch.join(m.groupby("unit").Abar.first())
    rows = []
    for a, b, lab in CLASSES:
        s = ch[(ch.Abar >= a) & (ch.Abar < b)]
        for v in ("depth_mm", "et_julaug_mm"):
            x = s[v].to_numpy(float)
            se = float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else np.nan
            rows.append(dict(thickness_class=lab, measure=v, dry_minus_normal_mm=float(x.mean()),
                             lo=float(x.mean() - 1.96 * se), hi=float(x.mean() + 1.96 * se), units=len(x)))
    return rows


def main():
    import glob
    import logging
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    from ..common import report
    from ..core.errors import PipelineStop
    from .explore_t1_by_month import _Ctx
    from .extensive_margin_2011_2020 import season_deficit
    from .pixel_et import OUT as PXO
    from .stage2_primary import lema_polygons
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")

    class Ctx(_Ctx):
        log = logging.getLogger("pilot.wimas_models")
        check_budget = staticmethod(lambda: None)
    ctx = Ctx()
    os.makedirs(OUT, exist_ok=True)
    counts = []

    # ══════ STEP M-1  unit-years: clean, thickness, deficit, LEMA ══════
    u = pd.read_parquet(f"{WIMAS}/wimas_unit_year.parquet")
    flags = [c for c in u if c.startswith("flag_")]
    counts.append(dict(step="unit-years in the panel", n=len(u)))
    u = u[~u[flags].any(axis=1) & u.A_cap70_m.notna()].copy()
    counts.append(dict(step="clean (no flag), with thickness", n=len(u)))
    cells = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"), key=os.path.getmtime)[-1],
                            columns=["cell_id", "role", "x5070", "y5070"])
    u = u.merge(cells, on="cell_id", how="inner")
    counts.append(dict(step="... whose cell is in the pilot cell table (LEMA location known)", n=len(u)))
    w = season_deficit(ctx, YEARS)
    w["county"] = w.county.astype(str)
    w["dry"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    u["county"] = u.county.astype(str).str.replace(r"\.0$", "", regex=True)
    u = u.merge(w[["county", "year", "deficit_season_mm", "dry"]], on=["county", "year"]).rename(
        columns={"deficit_season_mm": "D", "A_cap70_m": "Abar"})
    counts.append(dict(step="... with the county deficit", n=len(u)))
    polys = lema_polygons(C)
    pts = gpd.GeoSeries(gpd.points_from_xy(u.x5070, u.y5070), crs=5070)
    u["lema"] = False
    for name, y0, y1 in LEMAS:
        u["lema"] |= pts.within(polys[name]).to_numpy() & (u.year >= y0).to_numpy() & (u.year <= y1).to_numpy()
    u = u.reset_index(drop=True)

    # ══════ STEP M-1b  thickness-error draws per cell (REP_CORRECT=1; as stage2_primary P-2) ══════
    DR = CC = None
    if CORRECT:
        from .. import decisions as D
        from .stage1 import correlated_draws, fit_rho
        th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
        th = th[th.year.isin(YEARS) & ~th.A_poor.astype(bool)]
        se = th.groupby("cell_id").agg(wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                       bse=("base_se_m", "first"))
        cu = u.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070"]].join(se, on="cell_id")
        cu = cu.reset_index(drop=True)
        cg = pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(WIMAS)), "stage1", "correlograms.csv"))
        rho_w = fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
        rho_b = fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
        rs = np.random.default_rng(D.value("D28")["seed"])
        sw, DR = cu.wse.to_numpy(), {}
        # share 0.5 spatial first, so the 2026-11-25 corrected rows reproduce exactly (same draws)
        for share, indep in ((0.5, False), (0.25, False), (1.0, False), (0.5, True)):
            sb = cu.bse.to_numpy() * np.sqrt(share / 0.5)
            DR[f"corrected ({'independent' if indep else 'spatial'}, share {share})"] = (
                rs.normal(size=(50, len(cu))) * np.sqrt(sw ** 2 + sb ** 2) if indep
                else correlated_draws(cu, sw, sb, rho_w, rho_b, 50, rs))
        CC = {c: i for i, c in enumerate(cu.cell_id)}

    def add(rows, r):
        rows += r if isinstance(r, list) else [r]

    # ══════ STEP M-2  (a) task 11 models ══════
    rows = []
    for samp, s in (("all units", u), ("corn units", u[u.corn_unit])):
        for y in ("acres_share", "af", "depth_mm"):
            add(rows, contrast(s, y, "(a) task 11", draws=DR, cellcode=CC, sample=samp))

    # ══════ STEP M-3  (b) same units, depth and ET; (c) Net ET; (d) dry minus normal ══════
    px = pd.read_parquet(f"{PXO}/pixel_et_cell_year.parquet")
    E = C.ET_ENSEMBLE
    px["et_julaug_mm"] = px[f"{E}_julaug"]
    px["et_jja_mm"] = px[[f"{E}_m6", f"{E}_m7", f"{E}_m8"]].sum(axis=1, min_count=3)
    wm = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t1_1/*/weather_county_month.parquet"),
                                key=os.path.getmtime)[-1])
    wm["county"] = wm.county.astype(str)
    pj = wm[wm.month.isin([6, 7, 8])].groupby(["county", "year"]).p_mm.sum(min_count=3).rename("p_jja_mm")
    m = (u[u.clear_link & (u.role == "cohort")]
         .merge(px[["cell_id", "year", "et_julaug_mm", "et_jja_mm"]], on=["cell_id", "year"])
         .merge(pj.reset_index(), on=["county", "year"]))
    m = m[np.isfinite(m[["depth_mm", "et_julaug_mm", "et_jja_mm", "p_jja_mm"]].to_numpy(float)).all(axis=1)]
    m["net_et_mm"] = m.et_jja_mm - m.p_jja_mm
    m = m.reset_index(drop=True)
    counts.append(dict(step="(b)-(d) clear-link units in cohort cells with ET, 2016-2023 unit-years", n=len(m)))
    for y in ("depth_mm", "et_julaug_mm"):
        add(rows, contrast(m, y, "(b) same unit-years", draws=DR, cellcode=CC, sample="clear-link cohort units"))
    res = pd.DataFrame(rows)
    if CORRECT:                                  # corrected run: its own files only; the uncorrected outputs stay
        res.to_csv(f"{OUT}/contrasts_corrected.csv", index=False)
        cols = ["test", "sample", "outcome", "version", "contrast", "lo", "hi", "diagG_over_S", "min_eig_S_minus_G", "n",
                "units"]
        txt = res[[c for c in cols if c in res]].round(3).to_string(index=False)
        with open(f"{OUT}/README_corrected.md", "w", encoding="utf-8") as fh:
            fh.write("# WIMAS task 11 models corrected for thickness error (plan section 10, 2026-11-25)\n\n"
                     "Per-cell errors from the Stage 1 Kansas correlograms (KGS share 0.5, D28 seed, 50 draws), as "
                     "stage2_primary; corrected only when S - G is positive definite.\n\n" + txt + "\n")
        print(txt)
        return
    nfit = pd.DataFrame(net_et_fit(m))
    dmn = pd.DataFrame(dry_minus_normal(m))
    ct = pd.DataFrame(counts)
    res.to_csv(f"{OUT}/contrasts.csv", index=False)
    nfit.to_csv(f"{OUT}/net_et_fit.csv", index=False)
    dmn.to_csv(f"{OUT}/dry_minus_normal.csv", index=False)
    ct.to_csv(f"{OUT}/counts.csv", index=False)
    u[["unit", "county", "year", "Abar", "D", "dry", "lema", "corn_unit", "acres_share", "af", "depth_mm"]].to_parquet(
        f"{OUT}/panel_unit_year.parquet", index=False)
    m[["unit", "cell_id", "county", "year", "Abar", "D", "dry", "lema", "depth_mm", "et_julaug_mm", "et_jja_mm",
       "p_jja_mm", "net_et_mm"]].to_parquet(f"{OUT}/matched_unit_year.parquet", index=False)

    lines = ["# Kansas pumping check (EXPLORATORY; uncorrected)", "", __doc__, "", "## Counts", "", report.md(ct), "",
             "## Contrasts: 20 m minus 70 m per 200 mm more seasonal deficit (outcome units)", "",
             report.md(res[["test", "sample", "outcome", "contrast", "lo", "hi", "outcome_mean", "n", "units",
                            "counties", "years", "dry_county_years", "lema_unit_years"]].round(3)), "",
             "Outcome units: acres_share = fraction of the unit's largest reported acres; af = acre-feet per unit-year;"
             " depth_mm and et_julaug_mm = mm.", "",
             "## (c) Applied depth against Net ET (June-August ET minus June-August precipitation)", "",
             report.md(nfit.round(3)), "",
             "## (d) Dry minus normal years, by thickness class (units of (b))", "", report.md(dmn.round(1)), "",
             "Pumping is the annual reported total; ET and precipitation are June-August (or July-August) only, so the "
             "Net ET slope is not an irrigation efficiency. The 50-unit hand check of task 11 is not done."]
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
