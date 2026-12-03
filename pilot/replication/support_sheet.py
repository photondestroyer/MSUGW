"""Support sheet per replication region (analysis_plan.md section 7). NO TEXAS OR NEBRASKA ET IS READ.

For SW Nebraska and Texas High Plains, from cells (rep_cells), thickness (rep_thickness) and weather only:
  1  cells, counties and dry county-years (May-September deficit, D01; dry seasons within the region, D20)
  2  each county's thickness range, cells under 30 m and over 50 m, and the thickness validation
  3  projected reliability of the thickness terms, diag(G)/diag(S) (Kansas round 2: 0.82): G from per-cell
     thickness errors drawn with the region's OWN correlograms (held-out water-table errors; base - second
     surface), as Stage 1, passed through the 70 m cap (R10: error = min(A, 70) - min(A - u, 70)); S the swept
     Gram of the design. Above 0.9 -> report the uncorrected test only.
  4  projected half-width of the primary contrast (Option B: beta[Abar x D x Irr] x (20 - 70) x 200) and of Option
     A (beta[Abar x D] x (20 - 70) x 200), by simulation as Check 2.6: noise with the Kansas variance components of
     non-dry July-August ET (irrigated pixels for cohort rows, whole cell for rainfed rows; Kansas ET was already
     seen), plus a county-level term (a county-specific slope on Abar x D) whose SD is set so that the same
     simulation on the Kansas primary design gives the observed Kansas SE (2.55 mm). County clusters, t with G-1.
Pumping-limit terms are not in the projection (Texas / Nebraska limits are not yet mapped).
Writes pilot/results/complete_round_2026_11/replication/<region>/support_sheet.{md,csv} and kansas_calibration.csv.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.support_sheet
"""
import os

import numpy as np

A_LO, A_HI, PER_MM, CAP = 20.0, 70.0, 200.0, 70.0
K = (A_LO - A_HI) * PER_MM
REGIONS = ["sw_nebraska", "texas_high_plains"]


def county_deficit(region):
    """May-September deficit (gridMET D01 variable minus precipitation, county-area weighted), 2016-2024, and dry
    seasons within the region (the rep_screen code)."""
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import io
    from ..phase1.t1_1_weather import county_weights
    from .rep_cells import counties_of
    big = f"{C.LOCAL_OUT}/_main/replication/{region}/weather_county_year.parquet"
    if os.path.exists(big):
        return pd.read_parquet(big)
    cty = counties_of(region)
    var = D.value("D01")["variable"]
    ds = io.gridmet()
    lat, lon, dates = io.gridmet_axes(ds)
    W = county_weights(cty.to_crs(4326), lat, lon)
    rows = []
    for y in C.PANEL_YEARS:
        sel = np.where((dates.year == y) & dates.month.isin(C.SEASON_MONTHS))[0]
        for c, (R, Cc, w) in W.items():
            r0, r1, c0, c1 = R.min(), R.max() + 1, Cc.min(), Cc.max() + 1
            e = io.gridmet_read(ds, var, sel[0], sel[-1] + 1, r0, r1, c0, c1)[:, R - r0, Cc - c0] @ w
            p = io.gridmet_read(ds, "pr", sel[0], sel[-1] + 1, r0, r1, c0, c1)[:, R - r0, Cc - c0] @ w
            rows.append(dict(county=str(c), year=y, deficit_season_mm=float(np.sum(e - p))))
    ds.close()
    w = pd.DataFrame(rows)
    w["dry_season"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    w.to_parquet(big, index=False)
    return w


def region_design(region):
    """Cohort and rainfed cell-years 2016-2024 with a usable thickness (D25 / R09), Abar capped at 70 m."""
    import pandas as pd
    from .. import config as C
    big = f"{C.LOCAL_OUT}/_main/replication/{region}"
    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "county", "role", "rzws_mm", "corn_years",
                                                             "x5070", "y5070"])
    th = pd.read_parquet(f"{big}/thickness_cell_year.parquet")
    th = th[th.year.isin(C.PANEL_YEARS) & ~th.A_poor.astype(bool)]
    cq = th.groupby("cell_id").agg(A_raw=("A_m", "mean"), wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                   bse=("base_se_m", "first"), years=("year", "size")).reset_index()
    cq["Abar"] = cq.A_raw.clip(upper=CAP)
    w = county_deficit(region)
    cells["county"] = cells.county.astype(str)
    d = th[["cell_id", "year"]].merge(cells, on="cell_id").merge(cq, on="cell_id").merge(w, on=["county", "year"])
    d = d[d.role.isin(["cohort", "rainfed"]) & np.isfinite(d[["Abar", "rzws_mm", "corn_years"]].to_numpy(float)).all(1)]
    d["irr"] = (d.role == "cohort").astype(float)
    return d.reset_index(drop=True), w


def X_of(d, option, extra=()):
    """Option A: [Abar D, rzws D, corn D]; Option B: [Abar D Irr, Abar D, rzws D, rzws D Irr, corn D, corn D Irr].
    The target column is 0. T: the factor(s) multiplying Abar, in column order (for the error Gram)."""
    D_ = d.deficit_season_mm.to_numpy(float)
    A, rz, cn = (d[c].to_numpy(float) for c in ("Abar", "rzws_mm", "corn_years"))
    if option == "A":
        X, T = np.column_stack([A * D_, rz * D_, cn * D_] + list(extra)), D_[:, None]
    else:
        I = d.irr.to_numpy(float)
        X = np.column_stack([A * D_ * I, A * D_, rz * D_, rz * D_ * I, cn * D_, cn * D_ * I] + list(extra))
        T = np.column_stack([D_ * I, D_])
    return X, T


def variance_components(y, cell, county, year, x, yy):
    """Residual SD components (mm) after cell and county-year effects: 10 km block-year, cell, rest (Check 2.6)."""
    import pandas as pd
    from ..common import stats
    from ..phase2.c2_6_precision import _variance_components
    cell, county, year = np.asarray(cell), np.asarray(county).astype(str), np.asarray(year).astype(str)   # no index
    r = stats.within(np.asarray(y, float), [cell, (pd.Series(county) + "_" + pd.Series(year)).to_numpy()])
    blk = (pd.Series((np.asarray(x) // 10000).astype(int)).astype(str) + "_" +
           pd.Series((np.asarray(yy) // 10000).astype(int)).astype(str) + "_" + pd.Series(year))
    return _variance_components(r, np.asarray(cell), blk.to_numpy())


def simulate_se(d, X, vc_irr, vc_rf, sd_v, n_sim, rs):
    """SE of the contrast (mm) over n_sim draws of noise: per group (irrigated / rainfed) its Kansas components, plus
    a county-specific slope on Abar x D (sd_v, independent per county and group). Returns the array of SEs."""
    import pandas as pd
    from ..common import stats
    cy = (d.county.astype(str) + "_" + d.year.astype(str)).to_numpy()
    fe = [d.cell_id.to_numpy(), cy]
    blk = pd.factorize(pd.Series((d.x5070 // 10000).astype(int).astype(str)) + "_" +
                       pd.Series((d.y5070 // 10000).astype(int).astype(str)) + "_" + d.year.astype(str))[0]
    cellc = pd.factorize(d.cell_id)[0]
    ctyc = pd.factorize(d.county.astype(str))[0]
    irr = d.irr.to_numpy() > 0
    ad = d.Abar.to_numpy(float) * d.deficit_season_mm.to_numpy(float)
    out = []
    for _ in range(n_sim):
        e = np.zeros(len(d))
        for grp, vc in ((irr, vc_irr), (~irr, vc_rf)):
            if vc is None or not grp.any():
                continue
            e += grp * (vc["sd_block_year"] * rs.normal(size=blk.max() + 1)[blk] +
                        vc["sd_cell"] * rs.normal(size=cellc.max() + 1)[cellc] + vc["sd_rest"] * rs.normal(size=len(d)))
            e += grp * sd_v * rs.normal(size=ctyc.max() + 1)[ctyc] * ad
        f = stats.fe_ols(e, X, fe=fe, cluster=d.county.to_numpy())
        out.append(float(f["se"][0]) * abs(K))
    return np.array(out)


def kansas_calibration(n_sim, rs):
    """Kansas noise components (irrigated pixels, whole rainfed cells; non-dry county-years) and the county-slope SD
    that makes the simulated Kansas primary SE equal the observed one."""
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    from ..common import report
    from ..phase0 import t0_2_cells as T02
    from ..phase3 import pixel_et as PX
    from ..phase3 import stage2_primary as P
    from ..phase3.explore_t1_by_month import _Ctx
    ctx = _Ctx()
    E = C.ET_ENSEMBLE
    obs = pd.read_csv(f"{P.OUT}/primary_kansas.csv")
    obs_se = float(obs[(obs["sample"] == "all cohort cells") & (obs.version == "uncorrected") &
                       (obs.se_type == "current")].se_mm.iloc[0])
    cells = T02.load(ctx.dep("t0_2"), columns=["cell_id", "county", "rzws_mm", "corn_years", "x5070", "y5070", "role"])
    cells["county"] = cells.county.astype(str)
    w = report.read(ctx.dep("t1_1"), "weather_county_year")[["county", "year", "deficit_season_mm"]]
    w["county"] = w.county.astype(str)
    w["dry_season"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(C.PANEL_YEARS) & ~th.A_poor.astype(bool)]
    cq = th.groupby("cell_id").A_m.mean().clip(upper=CAP).rename("Abar").reset_index()
    # noise components, non-dry county-years only
    px = pd.read_parquet(f"{PX.OUT}/pixel_et_cell_year.parquet")[["cell_id", "year", f"{E}_julaug"]]
    ci = px.merge(cells[cells.role == "cohort"], on="cell_id").merge(w, on=["county", "year"])
    ci = ci[~ci.dry_season & np.isfinite(ci[f"{E}_julaug"])]
    vc_irr = variance_components(ci[f"{E}_julaug"], ci.cell_id, ci.county, ci.year, ci.x5070, ci.y5070)
    et = report.read(ctx.dep("et_cells"), "et_cell_month").rename(columns={"cell": "cell_id"})
    wc = et[et.month.isin([7, 8])].groupby(["cell_id", "year"])[E].agg(lambda s: s.sum(min_count=2)).rename("y")
    cr = wc.reset_index().merge(cells[cells.role == "rainfed"], on="cell_id").merge(w, on=["county", "year"])
    cr = cr[~cr.dry_season & np.isfinite(cr.y)]
    vc_rf = variance_components(cr.y, cr.cell_id, cr.county, cr.year, cr.x5070, cr.y5070)
    del et, wc
    # the Kansas primary design (Option A, cohort, with the LEMA terms as in stage2_primary)
    d = (px.dropna().merge(cells[cells.role == "cohort"], on="cell_id").merge(cq, on="cell_id")
           .merge(w, on=["county", "year"]))
    d = d[np.isfinite(d[["Abar", "rzws_mm", "corn_years", "deficit_season_mm"]].to_numpy(float)).all(1)]
    d = d.reset_index(drop=True)
    d["irr"] = 1.0
    pts = gpd.GeoSeries(gpd.points_from_xy(d.x5070, d.y5070), crs=5070)
    polys = P.lema_polygons(C)
    lema = np.zeros(len(d), bool)
    for name, y0, y1 in P.LEMAS:
        lema |= pts.within(polys[name]).to_numpy() & (d.year >= y0).to_numpy() & (d.year <= y1).to_numpy()
    Dd = d.deficit_season_mm.to_numpy(float)
    X, _ = X_of(d, "A", extra=(lema.astype(float), lema * Dd))
    # bisection on the county-slope SD (in mm per m per mm)
    se0 = float(np.median(simulate_se(d, X, vc_irr, None, 0.0, max(n_sim // 4, 20), rs)))
    lo, hi, sd_v = 0.0, 1e-3, 0.0
    if se0 < obs_se:
        while float(np.median(simulate_se(d, X, vc_irr, None, hi, 20, rs))) < obs_se:
            hi *= 2
        for _ in range(12):
            mid = (lo + hi) / 2
            if float(np.median(simulate_se(d, X, vc_irr, None, mid, 20, rs))) < obs_se:
                lo = mid
            else:
                hi = mid
        sd_v = (lo + hi) / 2
    se_cal = float(np.median(simulate_se(d, X, vc_irr, None, sd_v, max(n_sim // 4, 20), rs)))
    return dict(observed_se_mm=obs_se, simulated_se_without_county_term_mm=se0, county_slope_sd=sd_v,
                simulated_se_calibrated_mm=se_cal, **{f"irr_{k}": v for k, v in vc_irr.items()},
                **{f"rainfed_{k}": v for k, v in vc_rf.items()})


def reliability(region, d, option, rs):
    """diag(G)/diag(S) of the target column and the smallest eigenvalue of S - G (the region's own error model)."""
    import pandas as pd
    from .. import config as C
    from ..common import stats
    from ..phase3.stage1 import correlated_draws, correlogram, fit_rho, gram
    from .rep_cells import RES
    from .rep_thickness import FT, second_base_m
    res = f"{RES}/{region}/thickness"
    v = pd.read_csv(f"{res}/validation_location.csv")
    wy = pd.read_csv(f"{res}/well_year.csv", usecols=["well_id", "year", "x5070", "y5070"]).drop_duplicates(
        ["well_id", "year"])
    v = v.merge(wy, on=["well_id", "year"])
    cg_w = correlogram(v[["x5070", "y5070"]].to_numpy(), v.err.to_numpy(), groups=v.year.to_numpy())
    cells = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{region}/cells.parquet")
    cells = cells[cells.cell_id.isin(d.cell_id.unique())].reset_index(drop=True)
    usgs, other = cells.usgs_bottom_ft.to_numpy(float) * FT, second_base_m(region, cells)
    cg_b = correlogram(cells[["x5070", "y5070"]].to_numpy(), usgs - other)
    rho_w, rho_b = fit_rho(cg_w), fit_rho(cg_b)
    cu = d.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070", "wse", "bse", "A_raw"]]
    cu = cu.reset_index(drop=True)
    u = correlated_draws(cu, cu.wse.to_numpy(), cu.bse.to_numpy(), rho_w, rho_b, 50, rs)
    a = cu.A_raw.to_numpy()
    draws = np.minimum(a, CAP)[None, :] - np.minimum(a[None, :] - u, CAP)     # R10: the error of the CAPPED Abar
    code = d.cell_id.map({c: i for i, c in enumerate(cu.cell_id)}).to_numpy()
    X, T = X_of(d, option)
    fe = [d.cell_id.to_numpy(), (d.county.astype(str) + "_" + d.year.astype(str)).to_numpy()]
    Xw = stats.within(X, fe)
    S = Xw.T @ Xw
    G = gram(T, fe, draws[:, code], X.shape[1] - T.shape[1])
    M = S - G
    cg = pd.DataFrame([dict(r, field="water table (held-out wells)") for r in cg_w] +
                      [dict(r, field="aquifer base (base - second surface)") for r in cg_b])
    return dict(diagG_over_S=float(G[0, 0] / S[0, 0]), min_eig_S_minus_G=float(np.linalg.eigvalsh((M + M.T) / 2).min()),
                rho_water=rho_w, rho_base=rho_b), cg


def main(regions=REGIONS):
    import json
    import pandas as pd
    from scipy import stats as st
    from .. import config as C
    from .. import decisions as D
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen Kansas outputs: run with PILOT_RUN_MODE=main")
    d28 = D.value("D28")
    rs = np.random.default_rng(d28["seed"])

    # ══════ STEP SS-1  Kansas calibration (Kansas ET already seen; variances and SEs only) ══════
    cal = kansas_calibration(d28["n_sim"], rs)
    pd.DataFrame([cal]).to_csv(f"{RES}/kansas_calibration.csv", index=False)
    print("Kansas calibration:", {k: round(v, 6) if isinstance(v, float) else v for k, v in cal.items()}, flush=True)
    vc_irr = {k[4:]: v for k, v in cal.items() if k.startswith("irr_")}
    vc_rf = {k[8:]: v for k, v in cal.items() if k.startswith("rainfed_")}

    for region in regions:
        # ══════ STEP SS-2  design, cells, counties, dry county-years ══════
        d, w = region_design(region)
        out = f"{RES}/{region}"
        co = d[d.irr > 0].reset_index(drop=True)
        dry = w[w.dry_season]
        cty_co = set(co.county)
        cu = co.drop_duplicates("cell_id")
        rows = [dict(item="cohort cells with usable thickness", value=co.cell_id.nunique()),
                dict(item="rainfed cells with usable thickness", value=d[d.irr == 0].cell_id.nunique()),
                dict(item="cell-years in the Option B design", value=len(d)),
                dict(item="counties (clusters) with cohort cells", value=len(cty_co)),
                dict(item="dry county-years, all counties 2016-2024", value=len(dry)),
                dict(item="dry county-years in counties with cohort cells", value=int(dry.county.isin(cty_co).sum())),
                dict(item="cohort cells with mean A < 30 m", value=int((cu.A_raw < 30).sum())),
                dict(item="cohort cells with mean A > 50 m", value=int((cu.A_raw > 50).sum()))]
        # ══════ STEP SS-3  reliability (region's own error model) ══════
        rel = {}
        for opt, dd in (("B", d), ("A", co)):
            rel[opt], cg = reliability(region, dd, opt, rs)
            if opt == "B":
                cg.to_csv(f"{out}/correlograms.csv", index=False)
            rows.append(dict(item=f"projected reliability diag(G)/diag(S), Option {opt}", value=rel[opt]["diagG_over_S"]))
            rows.append(dict(item=f"smallest eigenvalue of S - G, Option {opt}", value=rel[opt]["min_eig_S_minus_G"]))
        # ══════ STEP SS-4  projected half-width (uncorrected), Option B primary and Option A ══════
        for opt, dd in (("B", d), ("A", co)):
            X, _ = X_of(dd, opt)
            se = simulate_se(dd, X, vc_irr, vc_rf if opt == "B" else None, cal["county_slope_sd"], d28["n_sim"], rs)
            G = dd.county.nunique()
            q = st.t.ppf(0.975, G - 1) if G < 50 else 1.959964
            rows += [dict(item=f"projected 95% half-width, Option {opt} (median, mm)", value=float(q * np.median(se))),
                     dict(item=f"projected 95% half-width, Option {opt} (10th-90th pct, mm)",
                          value=f"{q * np.percentile(se, 10):.2f}-{q * np.percentile(se, 90):.2f}")]
            print(f"{region} option {opt}: half-width {q * np.median(se):.2f} mm", flush=True)
        sheet = pd.DataFrame(rows)
        sheet.to_csv(f"{out}/support_sheet.csv", index=False)
        ranges = pd.read_csv(f"{out}/thickness/county_A_range.csv")
        vstats = pd.read_csv(f"{out}/thickness/validation_stats.csv")
        flag = rel["B"]["diagG_over_S"] > 0.9
        md = [f"# Support sheet, {region} (no ET of this region read)", "", __doc__, "",
              sheet.to_string(index=False), "",
              f"Error model: water table rho {json.dumps(rel['B']['rho_water'])}, base rho "
              f"{json.dumps(rel['B']['rho_base'])}.",
              f"Kansas calibration: observed SE {cal['observed_se_mm']:.2f} mm; simulated without county term "
              f"{cal['simulated_se_without_county_term_mm']:.2f} mm; with it {cal['simulated_se_calibrated_mm']:.2f} mm.",
              "", ("**Projected reliability above 0.9: this sample is reported with the uncorrected test only "
                   "(analysis_plan section 7).**" if flag else "Projected reliability at or below 0.9."), "",
              "## Thickness by county (cohort, usable cells)", "", ranges.round(1).to_string(index=False), "",
              "## Thickness validation (held-out)", "", vstats.round(2).to_string(index=False)]
        with open(f"{out}/support_sheet.md", "w", encoding="utf-8") as fh:
            fh.write("\n".join(md) + "\n")
        print(sheet.to_string(index=False), flush=True)


if __name__ == "__main__":
    import sys
    main(sys.argv[1:] or REGIONS)          # extension regions by name, e.g. colorado_ext
