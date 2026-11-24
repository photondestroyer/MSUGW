"""Kansas 2011-2015 sample (analysis_plan.md section 2; admitted by the version check). NO 2011-2015 ET IS READ.

Cells: the Kansas quarter sections of Task 0.2 (D03; surface-water flag D09 and regularity as there).
Labels from 2006-2010 (decisions_rep.yaml R11), the Kansas rules shifted five years:
  cohort   LANID irrigated (D04) in >= 4 of 2006-2010, LANID known in all five, LANID and AIM-HPA agreeing (D06),
           corn (D05) in >= 2 of 2008-2010, regular, not served by surface water
  rainfed  cropland in every baseline year with CDL (2008-2010; CDL begins 2008), irrigated <= 2% in every year of
           2006-2010 in both maps (D07)
  controls root-zone storage (gSSURGO), corn years 2008-2010
Thickness: the frozen Kansas Check 2.4 cell-years 2011-2015 (KGS base, D24 SE); thirds re-cut on this cohort's
2011-2015 mean (D26) and poor cell-years re-flagged with those cuts (D25, 15 m).
Deficit: May-September D01, county-area weighted, 2011-2015; dry seasons within these years.
Support sheet as support_sheet.py (Kansas noise and county term; Kansas Stage 1 correlograms, error through the cap).
Writes H:/MSU_GWB/pilot_out/_main/replication/kansas_2011_2015/ and
       pilot/results/complete_round_2026_11/replication/kansas_2011_2015/.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.ks_2011_2015
"""
import os

import numpy as np

LABEL = list(range(2006, 2011))
CORN = [2008, 2009, 2010]
CDL_Y = [2008, 2009, 2010]
PANEL = list(range(2011, 2016))


def cdl_shares(ctx, geo, years):
    """Per cell and year: CDL class shares (corn, cropland), as Task 0.2 step 0.2-5, on the Kansas tiles."""
    import pandas as pd
    from .. import config as C
    from ..common import cells as CL, io
    classes = list(C.CDL_CLASSES) + ["fallow", "noncrop"]
    lut = np.full(256, classes.index("noncrop"), "int64")
    for k, codes in C.CDL_CLASSES.items():
        lut[codes] = classes.index(k)
    lut[61] = classes.index("fallow")
    K, n = len(classes), len(geo)
    counts = {y: np.zeros((n, K)) for y in years}
    frames = io.tile_frames("cdl")
    sig = CL.cells_signature(geo)
    for tile in C.KS_TILES:
        F = frames.get(tile)
        if F is None:
            continue
        ids = CL.tile_ids(geo, F, f"{C.shared_root()}/cellids", sig)
        m = ids >= 0
        if not m.any():
            continue
        idv = ids[m].astype("int64")
        for y in years:
            ds = io.open_tile(io.cdl_file(tile, y))
            io.tile_frame_of(ds, frames, tile)
            c = np.asarray(ds["cropland"][:])[m]
            ds.close()
            ok = c != 255
            counts[y] += np.bincount(idv[ok] * K + lut[c[ok]], minlength=n * K).reshape(n, K)
        print("  CDL", tile, flush=True)
    out = pd.DataFrame(dict(cell_id=geo.cell_id.to_numpy()))
    for y in years:
        tot = counts[y].sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = counts[y] / tot[:, None]
        for k, name in enumerate(classes):
            out[f"cdl_{name}_{y}"] = np.where(tot > 0, sh[:, k], np.nan)
        out[f"cdl_cropland_{y}"] = np.where(tot > 0, 1.0 - sh[:, classes.index("noncrop")], np.nan)
    return out


def labels(ctx, big):
    """Cells with 2006-2010 labels (cached in big/cells.parquet)."""
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    from ..phase0 import t0_2_cells as T02
    from ..phase3.extensive_margin_2011_2020 import aim_shares, lanid_shares
    p = f"{big}/cells.parquet"
    if os.path.exists(p):
        return pd.read_parquet(p)
    cells = T02.load(ctx.dep("t0_2"), columns=["cell_id", "county", "regular", "in_aquifer", "surface_water",
                                               "rzws_mm", "x5070", "y5070", "gmd"])
    geo = T02.load_geometry(ctx.dep("t0_2"))
    geo = geo.merge(cells[["cell_id", "x5070", "y5070"]], on="cell_id")
    print("LANID 2006-2010 ...", flush=True)
    ln = lanid_shares(ctx, LABEL)
    print("AIM-HPA 2006-2010 ...", flush=True)
    am = aim_shares(ctx, LABEL)
    print("CDL 2008-2010 ...", flush=True)
    cd = cdl_shares(ctx, geo, CDL_Y)
    c = cells.merge(ln, on="cell_id").merge(am, on="cell_id").merge(cd, on="cell_id")
    prim = c[[f"lanid_{y}" for y in LABEL]].to_numpy()
    chk = c[[f"aim_{y}" for y in LABEL]].to_numpy()
    corn = c[[f"cdl_corn_{y}" for y in CORN]].to_numpy()
    crop = c[[f"cdl_cropland_{y}" for y in CDL_Y]].to_numpy()
    c["irr_years"] = DEF.is_irrigated_year(prim).sum(axis=1)
    c["corn_years"] = DEF.is_corn_year(corn).sum(axis=1)
    cohort, why_c = DEF.is_cohort(prim, chk, corn, c.surface_water.to_numpy(), c.regular.to_numpy())
    rainfed, why_r = DEF.is_rainfed(prim, chk, crop, c.regular.to_numpy())
    names = list(C.CDL_CLASSES)
    shares = np.stack([c[[f"cdl_{k}_{y}" for k in names]].to_numpy() for y in CORN], axis=1)
    c["crop_class"] = DEF.crop_class(DEF.dominant_class(shares, names))
    role = np.where(cohort, "cohort", np.where(rainfed, "rainfed", "excluded")).astype(object)
    ex = role == "excluded"
    irr_any = DEF.is_irrigated_year(prim).any(axis=1)
    reason = np.full(len(c), "", object)
    reason[ex & irr_any] = "irrigated, not cohort: " + why_c[ex & irr_any]
    reason[ex & ~irr_any] = "not rainfed: " + why_r[ex & ~irr_any]
    reason[~c.in_aquifer.to_numpy() & ex] = "outside the aquifer polygon"
    c["role"], c["reason"] = role, reason
    c["rainfed_matched"], c["cohort_n_rainfed_matches"] = DEF.match_rainfed(c.county, c.crop_class, c.rzws_mm,
                                                                            cohort, rainfed)
    c["county"] = c.county.astype(str)
    c.to_parquet(p, index=False)
    return c


def main():
    import json
    import pandas as pd
    from scipy import stats as st
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import report, stats
    from ..core.errors import PipelineStop
    from ..phase3.explore_t1_by_month import _Ctx
    from ..phase3.extensive_margin_2011_2020 import season_deficit
    from ..phase3.stage1 import correlated_draws, fit_rho, gram
    from . import support_sheet as SS
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    import logging

    class Ctx(_Ctx):                                   # the hooks t0_2's accumulator calls (as in pixel_et)
        log = logging.getLogger("pilot.ks_2011_2015")
        check_budget = staticmethod(lambda: None)
    ctx = Ctx()
    big = f"{C.LOCAL_OUT}/_main/replication/kansas_2011_2015"
    out = f"{RES}/kansas_2011_2015"
    os.makedirs(big, exist_ok=True)
    os.makedirs(out, exist_ok=True)

    # ══════ STEP K-1  cells and 2006-2010 labels ══════
    c = labels(ctx, big)
    print("roles", c.role.value_counts().to_dict(), flush=True)

    # ══════ STEP K-2  thickness 2011-2015: thirds re-cut on this cohort, poor re-flagged (D25, D26) ══════
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(PANEL)].drop(columns=["role", "A_third", "A_poor"], errors="ignore")
    th = th.merge(c[["cell_id", "role"]], on="cell_id")
    cm = th[th.role == "cohort"].groupby("cell_id").A_m.mean()
    cuts = DEF.thickness_thirds(cm.to_numpy())
    third = pd.Series(DEF.assign_third(cm.to_numpy(), cuts), index=cm.index)
    th["A_third"] = th.cell_id.map(third).fillna("")
    th["A_poor"] = DEF.thickness_poor(th.A_m, th.A_se_m, th.well_km, th.A_third, cuts)
    th.to_parquet(f"{big}/thickness_cell_year.parquet", index=False)

    # ══════ STEP K-3  deficit 2011-2015 ══════
    wp = f"{big}/weather_county_year.parquet"
    if os.path.exists(wp):
        w = pd.read_parquet(wp)
    else:
        w = season_deficit(ctx, PANEL)
        w["dry_season"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
        w.to_parquet(wp, index=False)

    # ══════ STEP K-4  design (cohort and rainfed, usable thickness, Abar capped at 70 m) ══════
    tg = th[~th.A_poor.astype(bool)]
    cq = tg.groupby("cell_id").agg(A_raw=("A_m", "mean"), wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                   bse=("base_se_m", "first")).reset_index()
    cq["Abar"] = cq.A_raw.clip(upper=SS.CAP)
    d = (tg[["cell_id", "year"]].merge(c[["cell_id", "county", "role", "rzws_mm", "corn_years", "x5070", "y5070"]],
                                       on="cell_id").merge(cq, on="cell_id").merge(w, on=["county", "year"]))
    d = d[d.role.isin(["cohort", "rainfed"]) & np.isfinite(d[["Abar", "rzws_mm", "corn_years",
                                                              "deficit_season_mm"]].to_numpy(float)).all(1)]
    d = d.reset_index(drop=True)
    d["irr"] = (d.role == "cohort").astype(float)
    co = d[d.irr > 0].reset_index(drop=True)

    # ══════ STEP K-5  support sheet: reliability (Kansas Stage 1 error model, through the cap), half-widths ══════
    cal = pd.read_csv(f"{RES}/kansas_calibration.csv").iloc[0].to_dict()
    vc_irr = {k[4:]: v for k, v in cal.items() if k.startswith("irr_")}
    vc_rf = {k[8:]: v for k, v in cal.items() if k.startswith("rainfed_")}
    cg = pd.read_csv(os.path.join(os.path.dirname(RES), "stage1", "correlograms.csv"))
    rho_w = fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
    rho_b = fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
    rs = np.random.default_rng(D.value("D28")["seed"])
    rows = [dict(item="cohort cells with usable thickness", value=co.cell_id.nunique()),
            dict(item="rainfed cells with usable thickness", value=d[d.irr == 0].cell_id.nunique()),
            dict(item="cell-years in the Option B design", value=len(d)),
            dict(item="counties (clusters) with cohort cells", value=co.county.nunique()),
            dict(item="dry county-years 2011-2015, all Kansas counties", value=int(w.dry_season.sum())),
            dict(item="dry county-years in counties with cohort cells",
                 value=int(w[w.dry_season & w.county.isin(set(co.county))].shape[0])),
            dict(item="cohort cells with mean A < 30 m", value=int((co.drop_duplicates("cell_id").A_raw < 30).sum())),
            dict(item="cohort cells with mean A > 50 m", value=int((co.drop_duplicates("cell_id").A_raw > 50).sum())),
            dict(item="thirds cut (m)", value=f"{cuts[0]:.1f} / {cuts[1]:.1f}")]
    for opt, dd in (("B", d), ("A", co)):
        cu = dd.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070", "wse", "bse", "A_raw"]]
        cu = cu.reset_index(drop=True)
        u = correlated_draws(cu, cu.wse.to_numpy(), cu.bse.to_numpy(), rho_w, rho_b, 50, rs)
        a = cu.A_raw.to_numpy()
        draws = np.minimum(a, SS.CAP)[None, :] - np.minimum(a[None, :] - u, SS.CAP)       # R10
        code = dd.cell_id.map({k: i for i, k in enumerate(cu.cell_id)}).to_numpy()
        X, T = SS.X_of(dd, opt)
        fe = [dd.cell_id.to_numpy(), (dd.county.astype(str) + "_" + dd.year.astype(str)).to_numpy()]
        Xw = stats.within(X, fe)
        S = Xw.T @ Xw
        G = gram(T, fe, draws[:, code], X.shape[1] - T.shape[1])
        M = S - G
        rows += [dict(item=f"projected reliability diag(G)/diag(S), Option {opt}", value=float(G[0, 0] / S[0, 0])),
                 dict(item=f"smallest eigenvalue of S - G, Option {opt}",
                      value=float(np.linalg.eigvalsh((M + M.T) / 2).min()))]
        se = SS.simulate_se(dd, X, vc_irr, vc_rf if opt == "B" else None, cal["county_slope_sd"],
                            D.value("D28")["n_sim"], rs)
        G_ = dd.county.nunique()
        q = st.t.ppf(0.975, G_ - 1) if G_ < 50 else 1.959964
        rows += [dict(item=f"projected 95% half-width, Option {opt} (median, mm)", value=float(q * np.median(se))),
                 dict(item=f"projected 95% half-width, Option {opt} (10th-90th pct, mm)",
                      value=f"{q * np.percentile(se, 10):.2f}-{q * np.percentile(se, 90):.2f}")]
        print(f"option {opt}: half-width {q * np.median(se):.2f} mm", flush=True)
    sheet = pd.DataFrame(rows)
    sheet.to_csv(f"{out}/support_sheet.csv", index=False)
    summ = c.groupby(["county", "role"]).size().unstack(fill_value=0).reset_index()
    summ.to_csv(f"{out}/role_summary.csv", index=False)
    c.loc[c.role == "excluded", "reason"].value_counts().rename_axis("reason").reset_index(name="cells") \
        .to_csv(f"{out}/exclusion_reasons.csv", index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Kansas 2011-2015 sample (no 2011-2015 ET read)", "", __doc__, "",
                            f"Roles: {c.role.value_counts().to_dict()}; thirds {json.dumps(cuts)}.", "",
                            sheet.to_string(index=False)]) + "\n")
    print(sheet.to_string(index=False))


if __name__ == "__main__":
    main()
