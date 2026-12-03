"""Water-table method test for the replication (validation only; NO ET IS READ).

Compares, on held-out wells, three ways to map the pre-season water table, then rebuilds thickness with each to count
usable cohort cells (D25, 15 m; thirds D26 re-cut per method):
  D23  regression kriging on land surface (the current method)
  A    external drift: krige (water table - S) on land surface, S = an earlier physically based surface
       (Texas: TWDB HPAS v2 2020 Ogallala head; Nebraska: Haacker 2016 water table). S was fitted to these wells, so
       held-out errors at those wells are not honest even after S's years (S holds each well's own earlier level).
       A is judged, and its SE calibrated, only on wells FIRST measured after S (Texas 2020, Nebraska 2016) and
       more than 1 km from every older well (a new well at an old site still carries the leak).
  B    change kriging: krige (water table in y - previous-year D23 surface) on land surface, add back the
       previous-year surface; SE = sqrt(SE_prev^2 + SE_change^2). A held-out well is left out of BOTH years.
Folds: 10, fixed per well across years. SE calibration as D23 (95% of held-out |error| / SE).
Writes pilot/results/complete_round_2026_11/replication/<region>/kriging_test/{validation,cells}.csv, README.md.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.kriging_test
"""
import os
import zlib

import numpy as np

REGIONS = ["texas_high_plains", "sw_nebraska"]
HONEST_FROM = {"texas_high_plains": 2021, "sw_nebraska": 2017}
# S contains the earlier levels of every well used to build it (spatial leakage). Only wells FIRST measured after S's
# year are independent of S; A is judged, and its SE calibrated, on those wells alone.
S_YEAR = {"texas_high_plains": 2020, "sw_nebraska": 2016,
          "colorado_ext": 2016, "oklahoma_ext": 2016, "nebraska_ext": 2016}       # extension: Haacker 2016 water table, as Nebraska


def surface(region, x, y):
    """S for method A at EPSG:5070 points (m)."""
    from ..common import io
    from .rep_thickness import FT
    if region == "texas_high_plains":
        r = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-23/twdb_hpas_gam/rasters/hd2020_og.tif"
        return io.sample_raster(r, x, y, "EPSG:5070") * FT
    return io.sample_raster(f"{io.path('haacker_dir')}/WTelev_Clip_2016.tif", x, y, "EPSG:5070") * FT


def fit_predict(method, w, wp, xy_t, land_t, S_w, S_t, d23):
    """Fit on wells w (and previous-year wells wp for B); predict at targets. Returns (pred, se)."""
    from ..common import stats
    k, mk = d23["neighbours"], d23["max_km"]
    xy = np.c_[w.x5070, w.y5070]
    if method == "D23":
        m = stats.RegressionKriging(xy, w.wte_m.to_numpy(), w.land_m.to_numpy(), k=k, max_km=mk)
        return m.predict(xy_t, land_t)
    if method == "A":
        ok = np.isfinite(S_w)
        m = stats.RegressionKriging(xy[ok], (w.wte_m.to_numpy() - S_w)[ok], w.land_m.to_numpy()[ok], k=k, max_km=mk)
        p, se = m.predict(xy_t, land_t)
        return p + S_t, se
    prev = stats.RegressionKriging(np.c_[wp.x5070, wp.y5070], wp.wte_m.to_numpy(), wp.land_m.to_numpy(), k=k,
                                   max_km=mk)
    pw, _ = prev.predict(xy, w.land_m.to_numpy())
    ok = np.isfinite(pw)
    m = stats.RegressionKriging(xy[ok], (w.wte_m.to_numpy() - pw)[ok], w.land_m.to_numpy()[ok], k=k, max_km=mk)
    pt, st = prev.predict(xy_t, land_t)
    dt, sd = m.predict(xy_t, land_t)
    return pt + dt, np.sqrt(st ** 2 + sd ** 2)


def run_region(region):
    import pandas as pd
    from scipy.stats import norm
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import stats
    from .rep_cells import RES, counties_of
    from . import rep_thickness as RT
    d22, d23 = D.value("D22"), D.value("D23")
    out = f"{RES}/{region}/kriging_test"
    os.makedirs(out, exist_ok=True)
    big = f"{C.LOCAL_OUT}/_main/replication/{region}"
    counties = counties_of(region)
    wy = RT.nwis_wells(C, d22, counties, d23["max_km"])
    if region == "texas_high_plains":
        wy = pd.concat([wy, RT.twdb_wells(C, counties, d23["max_km"], wy)], ignore_index=True)
    wy = RT.usable(wy, d22)
    wy = wy[wy.use].reset_index(drop=True)
    wy["fold"] = [zlib.crc32(s.encode()) % 10 for s in wy.well_id]
    wy["S"] = surface(region, wy.x5070.to_numpy(), wy.y5070.to_numpy())
    th = pd.read_parquet(f"{big}/thickness_cell_year.parquet")
    base = th.drop_duplicates("cell_id").set_index("cell_id")[["county", "role", "base_m", "base_se_m"]]
    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "x5070", "y5070", "land_m"])
    cells = cells[cells.cell_id.isin(base.index)].reset_index(drop=True)
    cxy, cland = np.c_[cells.x5070, cells.y5070], cells.land_m.to_numpy()
    cS = surface(region, cells.x5070.to_numpy(), cells.y5070.to_numpy())
    years = [y for y in C.WELL_YEARS if (wy.year == y).sum() >= 30]
    cv, preds = [], []
    for method in ("D23", "A", "B"):
        for y in years:
            if method == "B" and y - 1 not in years:
                continue
            w, wp = wy[wy.year == y], wy[wy.year == y - 1]
            for k in range(10):
                tr, te = w[w.fold != k], w[w.fold == k]
                if len(te) == 0 or len(tr) < 30:
                    continue
                p, se = fit_predict(method, tr, wp[wp.fold != k], np.c_[te.x5070, te.y5070], te.land_m.to_numpy(),
                                    tr.S.to_numpy(), te.S.to_numpy(), d23)
                cv.append(pd.DataFrame(dict(method=method, year=y, well_id=te.well_id.to_numpy(),
                                            obs=te.wte_m.to_numpy(), pred=p, se=se)))
            if y in C.PANEL_YEARS:
                p, se = fit_predict(method, w, wp, cxy, cland, w.S.to_numpy(), cS, d23)
                preds.append(pd.DataFrame(dict(method=method, cell_id=cells.cell_id, year=y, wte_m=p, wte_se_m=se,
                                               well_km=stats.nearest_km(cxy, np.c_[w.x5070, w.y5070]))))
        print(region, method, "done", flush=True)
    cv = pd.concat(cv, ignore_index=True)
    cv["err"] = cv.pred - cv.obs
    cv = cv[np.isfinite(cv.err) & np.isfinite(cv.se)]
    q = norm.ppf(0.5 + d23["se_coverage"] / 2)
    scale = (cv.err / cv.se).abs().groupby([cv.method, cv.year]).quantile(d23["se_coverage"]) / q
    honest = HONEST_FROM[region]
    first = wy.groupby("well_id").year.min()
    cv["new_well"] = cv.well_id.map(first).to_numpy() > S_YEAR[region]       # not in the data behind S
    # a new well beside an old one (a replacement or recorder at the same site) still carries the leak:
    # the strict set is new wells more than 1 km from every older well
    from scipy.spatial import cKDTree
    loc = wy.drop_duplicates("well_id").set_index("well_id")[["x5070", "y5070"]]
    old = loc[first.reindex(loc.index).to_numpy() <= S_YEAR[region]]
    dist, _ = cKDTree(old.to_numpy()).query(loc.to_numpy())
    cv["km_to_older"] = cv.well_id.map(pd.Series(dist / 1000.0, index=loc.index)).to_numpy()
    cv["strict_new"] = cv.new_well & (cv.km_to_older > 1.0)
    cv.to_parquet(f"{out}/cv.parquet", index=False)
    newA = cv[(cv.method == "A") & cv.strict_new]
    a_scale = float((newA.err / newA.se).abs().quantile(d23["se_coverage"]) / q) if len(newA) >= 100 else np.nan
    print(f"{region}: held-out rows on wells first measured after {S_YEAR[region]}: {int(cv.new_well.sum())}; "
          f"A SE scale on them {a_scale:.2f}", flush=True)

    # validation table (A: honest years only), then all methods on the common honest years
    val = []
    for method, g in cv.groupby("method"):
        g = g[g.year >= honest] if method == "A" else g
        sc = a_scale if method == "A" else g.year.map(scale.loc[method])
        val.append(dict(method=method, years=f"{g.year.min()}-{g.year.max()}", n=len(g),
                        rmse_m=float(np.sqrt((g.err ** 2).mean())), median_abs_m=float(g.err.abs().median()),
                        share_abs_gt_30m=float((g.err.abs() > 30).mean()),
                        median_calibrated_se_m=float((g.se * sc).median())))
    for method, g in cv[cv.year >= honest].groupby("method"):
        val.append(dict(method=f"{method} (years >= {honest})", years=f"{honest}-{g.year.max()}", n=len(g),
                        rmse_m=float(np.sqrt((g.err ** 2).mean())), median_abs_m=float(g.err.abs().median()),
                        share_abs_gt_30m=float((g.err.abs() > 30).mean())))
    for method, g in cv[cv.new_well].groupby("method"):
        sc = a_scale if method == "A" else g.year.map(scale.loc[method])
        val.append(dict(method=f"{method} (wells first measured after {S_YEAR[region]})",
                        years=f"{g.year.min()}-{g.year.max()}", n=len(g), wells=int(g.well_id.nunique()),
                        rmse_m=float(np.sqrt((g.err ** 2).mean())), median_abs_m=float(g.err.abs().median()),
                        share_abs_gt_30m=float((g.err.abs() > 30).mean()),
                        median_calibrated_se_m=float((g.se * sc).median())))
    for method, g in cv[cv.strict_new].groupby("method"):         # THE honest comparison for A (and its SE scale)
        sc = a_scale if method == "A" else g.year.map(scale.loc[method])
        val.append(dict(method=f"{method} (new wells > 1 km from older wells)",
                        years=f"{g.year.min()}-{g.year.max()}", n=len(g), wells=int(g.well_id.nunique()),
                        rmse_m=float(np.sqrt((g.err ** 2).mean())), median_abs_m=float(g.err.abs().median()),
                        share_abs_gt_30m=float((g.err.abs() > 30).mean()),
                        median_calibrated_se_m=float((g.se * sc).median())))
    val = pd.DataFrame(val)

    # thickness and usable cohort cells per method (D25 15 m, thirds re-cut per method)
    pr = pd.concat(preds, ignore_index=True)
    cnt = []
    for method, g in pr.groupby("method"):
        sc = a_scale if method == "A" else g.year.map(scale.loc[method]).to_numpy()
        g = g.assign(wte_se_m=g.wte_se_m * sc).join(base, on="cell_id")
        g["A_m"], g["A_se_m"] = DEF.thickness(g.wte_m, g.wte_se_m, g.base_m, g.base_se_m)
        cm = g[g.role == "cohort"].groupby("cell_id").A_m.mean()
        cuts = DEF.thickness_thirds(cm.to_numpy())
        g["A_third"] = g.cell_id.map(pd.Series(DEF.assign_third(cm.to_numpy(), cuts), index=cm.index)).fillna("")
        g["A_poor"] = DEF.thickness_poor(g.A_m, g.A_se_m, g.well_km, g.A_third, cuts)
        co = g[g.role == "cohort"]
        cmn = co[~co.A_poor.astype(bool)].groupby("cell_id").A_m.mean()
        cnt.append(dict(method=method, cohort_cell_years_poor=float(co.A_poor.mean()),
                        usable_cohort_cells=int(cmn.size), usable_under_30m=int((cmn < 30).sum()),
                        usable_over_50m=int((cmn > 50).sum()), thirds_m=f"{cuts[0]:.1f}/{cuts[1]:.1f}",
                        median_wte_se_m=float(co.wte_se_m.median()), median_A_se_m=float(co.A_se_m.median()),
                        usable_rainfed_cells=int(g[(g.role == "rainfed") & ~g.A_poor.astype(bool)].cell_id.nunique())))
    cnt = pd.DataFrame(cnt)
    val.to_csv(f"{out}/validation.csv", index=False)
    cnt.to_csv(f"{out}/cells.csv", index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join([f"# Water-table method test, {region} (validation only, no ET)", "", __doc__, "",
                            val.round(2).to_string(index=False), "", cnt.round(2).to_string(index=False), "",
                            f"A's SE scale (from years >= {honest}): {a_scale:.2f}"]) + "\n")
    print(val.round(2).to_string(index=False))
    print(cnt.round(2).to_string(index=False), flush=True)


def main():
    from .. import config as C
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    for region in REGIONS:
        run_region(region)


if __name__ == "__main__":
    main()
