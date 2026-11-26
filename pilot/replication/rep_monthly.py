"""The pilot's monthly models C1, P1, J1, T1 for SW Nebraska and Texas High Plains (GW_ET_High_Plains_pilot.docx,
Section 8; Kansas: phase3/main_models). EXPLORATORY for these regions: the committed round-2 plan names Option B as
the primary test (primary_b); these are reported as the pilot's tests carried to the new regions.

The Kansas tasks, ported with each region's inputs and the Kansas decision values (D01-D21, D25, D28-D31):
  weather   (Task 1.1) May-September monthly deficit (gridMET D01 variable minus rain, county-area weighted),
            season deficit, peak month (June-August, largest deficit), peak-month deficit, dry seasons (D20)
  footprints(Task 1.2) 36 km EASE reference footprints within 100 km (150 km fallback, D13) of each county,
            irrigation-free by AIM-HPA 2011-2015 (D12), similar rainfall normal and root-zone storage (D14), equal
            weights (D15); SMAP file: the TX/NE L3E extraction (SPL3SMP_E_TX_NE_rep_20261119.nc)
  S         (Task 1.3) daily footprint values (overpass D16, quality D17, >= 8 of 16 nested 9 km cells D11),
            supported months, climatology anomalies (D18), county S over supported footprints (D19)
  masks     (Task 1.7) definitions.sample_masks: ET supported (>= 4 of 6 models, D21; whole cell), S valid, a well
            within 8 km (D25), the peak month
  models    main_models.estimate / timing unchanged: C1 (A x S), P1 (A x peak deficit), J1 (both), T1 (monthly);
            thickness A per cell-year (R12), its error corrected (E[U'U]); contrasts D31; base-error groups
            ('district' version): the pumping-limit district of R13
Writes pilot_out/_main/replication/<region>/monthly/ and
       pilot/results/complete_round_2026_11/replication/<region>/monthly_models/.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.rep_monthly
"""
import logging
import os
import sys

import numpy as np

SMAP_FILE = "H:/MSU_GWB/drive_local/MSUGWB/SMAP_L3E_TX_NE_rep/SPL3SMP_E_TX_NE_rep_20261119.nc"
REGIONS = ["sw_nebraska", "texas_high_plains"]
NO_SMAP = {"kansas_2011_2015": list(range(2011, 2016))}   # plan section 10, 2026-11-25: P1 and T1 only, its own years


def years_of(region):
    from .. import config as C
    return NO_SMAP.get(region, C.PANEL_YEARS)


class _Ctx:
    """The hooks the Kansas footprint helpers call."""
    log = logging.getLogger("rep_monthly")

    @staticmethod
    def check_budget():
        return None


def counties(region):
    import glob
    import geopandas as gpd
    from .. import config as C
    g = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/counties/*/counties.gpkg"))[-1]).to_crs(5070)
    g = (g[(g.region == "kansas") & g.study.astype(bool)] if region.startswith("kansas")
         else g[g.region == region]).reset_index(drop=True)
    g["county"] = g.county.astype(str)
    return g


def weather(region, cache):
    """County-month (May-September) and county-year tables, as Task 1.1."""
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import io
    from ..phase1.t1_1_weather import QC_NO_DATA, county_weights
    pm, py = f"{cache}/weather_county_month.parquet", f"{cache}/weather_county_year.parquet"
    if os.path.exists(pm) and os.path.exists(py):
        return pd.read_parquet(pm), pd.read_parquet(py)
    var = D.value("D01")["variable"]
    cty = counties(region).to_crs(4326)
    ds = io.gridmet()
    lat, lon, dates = io.gridmet_axes(ds)
    W = county_weights(cty, lat, lon)
    rr = np.concatenate([w[0] for w in W.values()])
    cc = np.concatenate([w[1] for w in W.values()])
    r0, r1, c0, c1 = rr.min(), rr.max() + 1, cc.min(), cc.max() + 1
    qc = {v: np.asarray(ds[f"{v}_qc"][:]) for v in (var, "pr")}
    rows = []
    for y in years_of(region):
        sel = np.where((dates.year == y) & dates.month.isin(C.SEASON_MONTHS))[0]
        i0, i1 = sel[0], sel[-1] + 1
        a = {v: io.gridmet_read(ds, v, i0, i1, r0, r1, c0, c1) for v in (var, "pr")}
        for v in a:
            a[v][(qc[v][i0:i1] & QC_NO_DATA) > 0] = np.nan
        mo = dates.month[i0:i1].to_numpy()
        for c, (R, Cc, w) in W.items():
            e = (a[var][:, R - r0, Cc - c0] * w).sum(axis=1)
            p = (a["pr"][:, R - r0, Cc - c0] * w).sum(axis=1)
            for m in C.SEASON_MONTHS:
                k = mo == m
                rows.append(dict(county=str(c), year=y, month=m,
                                 eto_mm=e[k].sum() if np.isfinite(e[k]).all() else np.nan,
                                 p_mm=p[k].sum() if np.isfinite(p[k]).all() else np.nan))
    ds.close()
    cm = pd.DataFrame(rows)
    cm["deficit_mm"] = DEF.deficit(cm.eto_mm, cm.p_mm)
    piv = cm.pivot_table(index=["county", "year"], columns="month", values="deficit_mm")
    cy = piv.reset_index()[["county", "year"]].copy()
    cy["deficit_season_mm"] = piv[C.SEASON_MONTHS].sum(axis=1, min_count=len(C.SEASON_MONTHS)).to_numpy()
    cy["peak_month"] = DEF.peak_month(piv[6].to_numpy(), piv[7].to_numpy(), piv[8].to_numpy())
    cy["deficit_peak_mm"] = [piv.loc[(c, y), m] if m else np.nan for c, y, m in zip(cy.county, cy.year, cy.peak_month)]
    cy["dry_season"] = DEF.season_dry(cy.deficit_season_mm.to_numpy())[0]
    cm.to_parquet(pm, index=False)
    cy.to_parquet(py, index=False)
    return cm, cy


def footprints(region, cache):
    """Reference footprints and county weights, as Task 1.2 (rule from AIM-HPA 2011-2015)."""
    import pandas as pd
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import grids, io
    from ..phase1 import t1_2_footprints as F
    p = f"{cache}/county_reference_weights.parquet"
    if os.path.exists(p):
        return pd.read_parquet(p)
    d12, d13, d14 = D.value("D12"), D.value("D13"), D.value("D14")
    cty = counties(region)
    fp = F._footprint_grid(cty, d13["fallback_km"])
    fp["irr_max"], fp["label_cov"] = F._aim_shares(_Ctx, fp, list(range(d12["years"][0], d12["years"][1] + 1)))
    ds = io.smap_open(SMAP_FILE)
    r9, c9 = grids.check_ease_axes(ds["x"][:], ds["y"][:])
    roi = np.asarray(ds["roi_mask"][:]) > 0 if "roi_mask" in ds.variables else np.ones((len(r9), len(c9)), bool)
    ds.close()
    R9, C9 = np.meshgrid(r9, c9, indexing="ij")
    key = pd.Series(1, index=pd.MultiIndex.from_arrays([R9[roi] // 4, C9[roi] // 4])).groupby(level=[0, 1]).size()
    fp["n9_in_file"] = [int(key.get((r, c), 0)) for r, c in zip(fp.r36, fp.c36)]
    fp["smap_ok"] = DEF.footprint_observed(fp["n9_in_file"])
    ny = d14["normal_years"]
    fp["rain_normal_mm"] = F._rain_normal(_Ctx, list(fp.to_crs(4326).geometry), ny)
    fp["rzws_mm"], fp["rzws_cov"] = F._rzws(fp.geometry)
    cty["rain_normal_mm"] = F._rain_normal(_Ctx, list(cty.to_crs(4326).geometry), ny)
    cty["rzws_mm"], cty["rzws_cov"] = F._rzws(cty.geometry)
    rows = []
    for c in cty.itertuples():
        dist = np.hypot(fp.x5070 - c.x5070, fp.y5070 - c.y5070).to_numpy() / 1000
        for radius in (d13["radius_km"], d13["fallback_km"]):
            ok, _ = DEF.is_reference_footprint(fp.irr_max, fp.label_cov, dist, fp.rain_normal_mm / c.rain_normal_mm,
                                               fp.rzws_mm / c.rzws_mm, (fp.rzws_cov >= 0.5) & (c.rzws_cov >= 0.5),
                                               radius)
            sel = dist <= radius
            rows.append(pd.DataFrame(dict(county=c.county, radius_km=radius, fp=fp.fp[sel], dist_km=dist[sel],
                                          reference=ok[sel], smap_ok=fp.smap_ok[sel])))
    cf = pd.concat(rows, ignore_index=True)
    n_at = {r: cf[(cf.radius_km == r) & cf.reference].groupby("county").size().reindex(cty.county, fill_value=0)
            .to_numpy() for r in (d13["radius_km"], d13["fallback_km"])}
    radius, share100 = DEF.footprint_radius(n_at)
    ref = cf[(cf.radius_km == radius) & cf.reference].copy()
    ref["weight"] = 1.0 / ref.groupby("county").fp.transform("size")
    print(f"{region}: footprint radius {radius} km ({share100:.0%} of counties have >= {d13['min_footprints']} at "
          f"{d13['radius_km']} km); {ref.fp.nunique()} reference footprints", flush=True)
    ref.to_parquet(p, index=False)
    return ref


def soil_moisture(region, cache, w):
    """County-month S, as Task 1.3."""
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import grids, io
    from ..phase1.t1_3_smap_dates import _valid
    p = f"{cache}/county_month_S.parquet"
    if os.path.exists(p):
        return pd.read_parquet(p)
    d16, d17, d18 = D.value("D16"), D.value("D17"), D.value("D18")
    fps = sorted(w.fp.unique())
    ds = io.smap_open(SMAP_FILE)
    r9, c9 = grids.check_ease_axes(ds["x"][:], ds["y"][:])
    rowpos, colpos = {r: i for i, r in enumerate(r9)}, {c: j for j, c in enumerate(c9)}
    nest = {}
    for f in fps:
        r36, c36 = int(f[1:f.index("C")]), int(f[f.index("C") + 1:])
        cl = [(rowpos[r], colpos[c]) for r in range(4 * r36, 4 * r36 + 4) for c in range(4 * c36, 4 * c36 + 4)
              if r in rowpos and c in colpos]
        nest[f] = (np.array([a for a, _ in cl], int), np.array([b for _, b in cl], int))
    dates = io.smap_dates(ds)
    keep = np.where((dates.year >= d18["years"][0]) & (dates.year <= d18["years"][1])
                    & dates.month.isin(C.SEASON_MONTHS))[0]
    passes = {"am": ["am"], "pm": ["pm"], "both": ["am", "pm"]}[d16["overpass"]]
    vals = {f: np.full(len(keep), np.nan) for f in fps}
    for i0 in range(0, len(keep), 256):
        idx = keep[i0:i0 + 256]
        per_pass = []
        for ps in passes:
            sm = np.ma.filled(ds[f"soil_moisture_{ps}"][idx].astype("float64"), np.nan)
            sm[~_valid(sm, ds[f"retrieval_qual_flag_{ps}"][idx], d17)] = np.nan
            per_pass.append(sm)
        for f, (rr, cc) in nest.items():
            if len(rr):
                fv = [DEF.footprint_value(a[:, rr, cc]) for a in per_pass]
                vals[f][i0:i0 + len(idx)] = fv[0] if len(fv) == 1 else np.nanmean(np.vstack(fv), axis=0)
    ds.close()
    day = dates[keep]
    rows = []
    for f in fps:
        v = vals[f]
        ok = np.isfinite(v)
        for (y, m), k in pd.Series(np.arange(len(day))).groupby([day.year, day.month]):
            k = k.to_numpy()
            good = k[ok[k]]
            sup, _, _ = DEF.is_supported_month(day[good].day.to_numpy(), grids.days_in_month(y, m))
            rows.append(dict(fp=f, year=int(y), month=int(m), supported=sup,
                             sm_mean=float(np.mean(v[good])) if len(good) else np.nan))
    fm = pd.DataFrame(rows)
    clim = fm[fm.supported].groupby(["fp", "month"]).sm_mean.agg(["mean", "std", "count"]).reset_index()
    clim.loc[clim["count"] < d18["min_years"], ["mean", "std"]] = np.nan
    fm = fm.merge(clim.rename(columns={"mean": "clim_mean", "std": "clim_sd"}), on=["fp", "month"], how="left")
    fm["anomaly"] = np.where(fm.supported, DEF.anomaly(fm.sm_mean, fm.clim_mean, fm.clim_sd), np.nan)
    out = []
    j = w.merge(fm[fm.year.isin(C.PANEL_YEARS)], on="fp", how="left")
    for (c, y, m), g in j.groupby(["county", "year", "month"]):
        S, n = DEF.soil_moisture_state(g.anomaly.to_numpy(), g.supported.fillna(False).to_numpy())
        out.append(dict(county=str(c), year=int(y), month=int(m), S=S, n_footprints=n, S_valid=bool(np.isfinite(S))))
    cm = pd.DataFrame(out)
    cm.to_parquet(p, index=False)
    return cm


def assemble(region, cm_w, cy_w, S):
    """Cohort cell-months with ET (whole cell), A, deficits, S, masks and controls (main_models.assemble's form)."""
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    big = f"{C.LOCAL_OUT}/_main/replication/{region}"
    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "county", "role", "x5070", "y5070",
                                                             "rzws_mm", "corn_years"])
    cells = cells[cells.role.isin(["cohort", "rainfed"])].copy()
    cells["county"] = cells.county.astype(str)
    lim = pd.read_parquet(f"{big}/limits_cell_year.parquet", columns=["cell_id", "district"]).drop_duplicates("cell_id")
    ets = [C.ET_ENSEMBLE] + [f"et_{m}" for m in C.ET_MODELS]
    et = pd.read_parquet(f"{big}/et_cell_month.parquet")
    et = et.rename(columns={f"{v}_all": v for v in ets})[["cell_id", "year", "month", *ets, "models_ok_all"]]
    th = pd.read_parquet(f"{big}/thickness_cell_year.parquet")[["cell_id", "year", "A_m", "wte_se_m", "base_se_m",
                                                                 "A_poor", "A_third", "well_km"]]
    cy = cells.merge(pd.DataFrame(dict(year=years_of(region))), how="cross").merge(cy_w, on=["county", "year"])
    d = (cy.merge(pd.DataFrame(dict(month=C.SEASON_MONTHS)), how="cross")
           .merge(cm_w[["county", "year", "month", "deficit_mm", "eto_mm"]], on=["county", "year", "month"], how="left")
           .merge(S[["county", "year", "month", "S", "S_valid"]], on=["county", "year", "month"], how="left")
           .merge(et, on=["cell_id", "year", "month"], how="left").merge(th, on=["cell_id", "year"], how="left")
           .merge(lim, on="cell_id", how="left"))
    d["is_peak"] = d.month == d.peak_month
    d["S_valid"] = d.S_valid.astype("boolean").fillna(False).astype(bool)
    d["et_supported"] = d.models_ok_all.fillna(0) >= 4                                # D21 (min_models)
    d["a_support"] = pd.Series(DEF.well_support(d.well_km)).astype("boolean").fillna(False).astype(bool).to_numpy()
    for k, v in DEF.sample_masks(d.role, d.et_supported, d.S_valid, d.a_support, d.is_peak).items():
        d[k] = v
    d["gmd"] = d.district.fillna("none")                     # base-error group of the 'district' version (R13)
    d = d[(d.role == "cohort") & ~d.A_poor.astype("boolean").fillna(True).astype(bool) & np.isfinite(d.A_m)]
    return d.reset_index(drop=True), ets


def timing_abar(dm, outcome, draws, code, mats):
    """T1 with each cell's mean thickness (Next stpes.docx item 2): monthly ET May-September on cell x month and
    county x month x year effects; Abar x (monthly exposure, peak indicator, exposure x peak), controls x exposure
    (Abar alone is absorbed by the cell x month effects). Uncorrected and corrected (spatial, share 0.5), the latter
    only when S - G is positive; both SE types; dry county-years."""
    import pandas as pd
    from ..common import stats
    from ..phase3 import stage1 as S1
    from ..phase3.main_models import CONTROLS
    need = ["Abar", "deficit_mm", outcome, *CONTROLS]
    d = dm[np.isfinite(dm[need].to_numpy(float)).all(axis=1)].reset_index(drop=True)
    if len(d) < 50:
        return pd.DataFrame()
    pk, ex = d.is_peak.astype(float).to_numpy(), d.deficit_mm.to_numpy(float)
    T = np.column_stack([ex, pk, ex * pk])
    Z = d[list(CONTROLS)].to_numpy(float)
    X = np.column_stack([d.Abar.to_numpy(float)[:, None] * T, Z * ex[:, None]])
    names = ["A:exposure", "A:peak", "A:exposure:peak", "rzws:exposure", "corn_years:exposure"]
    m = d.month.astype(str)
    fe = [(d.cell_id + "_" + m).to_numpy(), (d.county.astype(str) + "_" + m + "_" + d.year.astype(str)).to_numpy()]
    f = stats.fe_ols(d[outcome].to_numpy(float), X, fe=fe, cluster=d.county.to_numpy())
    fx = f["df_resid"] / max(f["n"] - X.shape[1], 1)
    Xw = stats.within(X, fe)
    S = Xw.T @ Xw
    G = S1.gram(T, fe, draws[:, d.cell_id.map(code).to_numpy()], Z.shape[1])
    mats.append(dict(model="T1", version="spatial (share 0.5)", S=S, G=G))
    lam = float(np.linalg.eigvalsh((S - G + (S - G).T) / 2).min())
    vers = [("uncorrected", f["beta"], f["cov"])]
    if lam > 0:
        Li = np.linalg.pinv(np.linalg.pinv(S) @ (S - G))
        vers.append(("corrected (spatial, share 0.5)", Li @ f["beta"], Li @ f["cov"] @ Li.T))
    dry = int(d.loc[d.dry_season.astype(bool), ["county", "year"]].drop_duplicates().shape[0])
    rows = []
    for ver, b, V in vers:
        for j, t in enumerate(names[:3]):
            for se_t, sc in (("fixest", fx), ("current", 1.0)):
                se = float(np.sqrt(max(V[j, j] * sc, 0)))
                lo, hi = stats.ci95(float(b[j]), se, f["n_clusters"])
                rows.append(dict(model="T1", term=t, version=ver, se_type=se_t, beta=float(b[j]), se=se, lo=float(lo),
                                 hi=float(hi), min_eig_S_minus_G=lam, diagG_over_S=float(G[j, j] / S[j, j]),
                                 n=int(f["n"]), cells=int(d.cell_id.nunique()), counties=int(f["n_clusters"]),
                                 dry_county_years=dry))
    if lam <= 0:
        rows.append(dict(model="T1", version="corrected (spatial, share 0.5)", min_eig_S_minus_G=lam,
                         note="S - G not positive definite: corrected estimate not reported"))
    return pd.DataFrame(rows)


def main(regions):
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from ..core.errors import PipelineStop
    from ..phase3 import main_models as MM
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    rs = np.random.default_rng(D.value("D28")["seed"])
    for region in regions:
        cache = f"{C.LOCAL_OUT}/_main/replication/{region}/monthly"
        out = f"{RES}/{region}/monthly_models"
        os.makedirs(cache, exist_ok=True)
        os.makedirs(out, exist_ok=True)
        cm_w, cy_w = weather(region, cache)
        if region in NO_SMAP:                              # no SMAP: S masks empty, so only P1 and T1 run
            S = pd.DataFrame(dict(county=pd.Series(dtype=str), year=pd.Series(dtype=int),
                                  month=pd.Series(dtype=int), S=pd.Series(dtype=float), S_valid=pd.Series(dtype=bool)))
        else:
            S = soil_moisture(region, cache, footprints(region, cache))
        d, ets = assemble(region, cm_w, cy_w, S)
        pk = d[d.is_peak]
        masks = pd.DataFrame([dict(mask=k, cell_months=int(d[k].sum()), cells=int(d.loc[d[k], "cell_id"].nunique()),
                                   counties=int(d.loc[d[k], "county"].nunique()))
                              for k in ["mask_sm", "mask_peak", "mask_common", "mask_timing"]])
        print(f"{region}: {len(pk)} peak-month cohort cell-years\n{masks.to_string(index=False)}", flush=True)
        # plan section 10, 2026-11-26: Next stpes.docx items 2-6 (Stage 1's fit): each cell's mean thickness, no
        # thickness main effect; independent and spatial errors (shares 0.25/0.5/1.0); eigenvalue check; both SEs.
        # The earlier outputs (main_contrasts.csv, main_estimates.csv: pilot code, cell-year A) stay, superseded.
        from ..phase3 import stage1 as S1
        rms = lambda s: float(np.sqrt(np.mean(s ** 2)))
        cellq = d.groupby("cell_id").agg(Abar=("A_m", "mean"), wse=("wte_se_m", rms), bse=("base_se_m", "first"),
                                         county=("county", "first"), x5070=("x5070", "first"),
                                         y5070=("y5070", "first")).reset_index()
        d = d.merge(cellq[["cell_id", "Abar"]], on="cell_id")
        pk = d[d.is_peak]
        cg = pd.read_csv(f"{RES}/{region}/correlograms.csv" if not region.startswith("kansas") else
                         os.path.join(os.path.dirname(RES), "stage1", "correlograms.csv"))
        rho_w = S1.fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
        rho_b = S1.fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
        sw, sb = cellq.wse.to_numpy(), cellq.bse.to_numpy()
        draws = {"independent (share 0.5)": rs.normal(size=(S1.R_DRAWS, len(cellq))) * np.sqrt(sw ** 2 + sb ** 2)}
        for share in (0.5, 0.25, 1.0):
            draws[f"spatial (share {share})"] = S1.correlated_draws(cellq, sw, sb * np.sqrt(share / 0.5), rho_w,
                                                                    rho_b, S1.R_DRAWS, rs)
        code = {c: i for i, c in enumerate(cellq.cell_id)}
        rows, mats = [], []
        for model, msk, drought in (("C1", "mask_sm", ["S"]), ("P1", "mask_peak", ["deficit_peak_mm"]),
                                    ("J1", "mask_common", ["S", "deficit_peak_mm"])):
            if region in NO_SMAP and "S" in drought:
                continue
            s = pk[pk[msk].astype(bool)]
            for outcome in ets:
                need = ["Abar", "deficit_season_mm", outcome, "rzws_mm", "corn_years", *drought]
                ss = s[np.isfinite(s[need].to_numpy(float)).all(axis=1)].reset_index(drop=True)
                if len(ss) < 50 or ss.county.nunique() < 2:
                    continue
                mm = [] if outcome == C.ET_ENSEMBLE else None
                rows += [dict(model=model, sample=msk, **r) for r in
                         S1.fit(ss, outcome, drought, draws, ss.cell_id.map(code).to_numpy(), mats=mm)]
                mats += [dict(m, model=model) for m in (mm or [])]
            print(f"  {model} on {msk} done", flush=True)
        con = pd.DataFrame(rows)
        if region == "texas_high_plains" and len(con):              # plan section 7: Texas reported uncorrected only
            cor = con.version != "uncorrected"
            con.loc[cor, ["contrast_mm", "se_mm", "lo_mm", "hi_mm"]] = np.nan
            con.loc[cor, "note"] = "not reported: projected error share above 0.9 (plan section 7)"
        tim = timing_abar(d[d.mask_timing.astype(bool)], C.ET_ENSEMBLE, draws["spatial (share 0.5)"], code, mats)
        sup = pd.DataFrame(MM.support(pk[pk.mask_peak.astype(bool)], ["deficit_peak_mm"]) +
                           ([] if region in NO_SMAP else MM.support(pk[pk.mask_sm.astype(bool)], ["S"])))
        con.to_csv(f"{out}/contrasts.csv", index=False)
        tim.to_csv(f"{out}/timing.csv", index=False)
        sup.to_csv(f"{out}/main_support.csv", index=False)
        masks.to_csv(f"{out}/masks.csv", index=False)
        np.savez_compressed(f"{out}/correction_matrices.npz", **{
            f"{m['model']}__{m['version']}__{k}": m[k] for m in mats for k in ("S", "G")})
        sel = con[(con.outcome == C.ET_ENSEMBLE) & con.se_type.eq("fixest")] if len(con) else con
        show = sel[["model", "term", "version", "contrast_mm", "lo_mm", "hi_mm", "min_eig_S_minus_G", "n", "cells",
                    "dry_county_years"]].round(2) if len(sel) else sel
        lines = [f"# Monthly models C1, P1, J1, T1 - {region} (EXPLORATORY; re-run 2026-11-26)", "", __doc__, "",
                 "Re-run with each cell's mean thickness and Stage 1's fit (Next stpes.docx items 2-6): every error "
                 "version, the eigenvalue check and both SE types (fixest shown). main_contrasts.csv and "
                 "main_estimates.csv are the superseded first run.", "", "## Masks", "", masks.to_string(index=False), "",
                 "## Contrasts (ensemble, fixest SE)", "", show.to_string(index=False), "", "## T1 timing model", "",
                 tim.round(3).to_string(index=False), "", "## Support of the evaluation points", "",
                 sup.round(2).to_string(index=False)]
        with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        print("\n".join(lines[8:]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or REGIONS)
