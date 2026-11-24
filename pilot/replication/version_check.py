"""OpenET version check for Kansas 2011-2015 (analysis_plan.md section 8). Reads ONLY 2016 and 2022.

v2.0 and v2.1 July + August ensemble ET (et_ensemble_mad, mm) over the Kansas cohort and rainfed cells, whole cell
(outcome W of the primary test), same extraction for both versions: per cell and month the mean over its valid
pixels, kept when >= 80% of the cell's pixels are valid (the D21 share); July + August when both months are kept.
Agreement (section 8): the v2.1 - v2.0 difference has no trend with thickness (95% interval of the slope on Abar,
county clusters, year effects, includes zero) AND its mean is within 10% of the v2.0 mean. Decided on the cohort;
rainfed reported. Kansas 2011-2015 joins the pool only if both hold. v2.0 and v2.1 are never in one model.
Kansas 2011-2015 ET is confirmatory and is NOT read here (YEARS is asserted).
Writes pilot/results/complete_round_2026_11/replication/version_check/{version_check.csv,cell_year.parquet,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.version_check
"""
import os

import numpy as np

YEARS = [2016, 2022]
ROOT = os.environ.get("PILOT_LOCAL_DRIVE", "H:/MSU_GWB/drive_local/MSUGWB")
PATHS = {"v2.0": ROOT + "/OPENET_v2_0_monthly_30m_tiles/{y}/{t}/OPENET_v2_0_monthly_30m_tiles_{t}_{y}_Ogallala.nc",
         "v2.1": ROOT + "/OPENET_v2_1_monthly_30m_tiles_KS_pilot/{y}/{t}/OPENET_v2_1_monthly_30m_tiles_{t}_{y}_Ogallala.nc"}
MIN_VALID = 0.8


def _month_index(ds):
    """Calendar month of each time step (both versions hold 12 monthly steps)."""
    import netCDF4 as nc
    t = ds["time"]
    if hasattr(t, "units"):
        return [d.month for d in nc.num2date(t[:], t.units, getattr(t, "calendar", "standard"))]
    return list(range(1, 13))


def main():
    import netCDF4 as nc
    import pandas as pd
    from .. import config as C
    from ..common import cells as CL, io, report, stats
    from ..core.errors import PipelineStop
    from ..phase0 import t0_2_cells as T02
    from ..phase3.explore_t1_by_month import _Ctx
    from .rep_cells import RES
    assert set(YEARS) == {2016, 2022}, "the version check reads 2016 and 2022 only"
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen Kansas outputs: run with PILOT_RUN_MODE=main")
    ctx = _Ctx()
    out = f"{RES}/version_check"
    os.makedirs(out, exist_ok=True)

    # ══════ STEP V-1  Kansas cohort and rainfed cells, their mean thickness ══════
    geo = T02.load_geometry(ctx.dep("t0_2"))
    geo = geo[geo.role.isin(["cohort", "rainfed"])].reset_index(drop=True)
    cen = geo.geometry.centroid                        # cells_signature (cell-id cache key) needs the centroids
    geo["x5070"], geo["y5070"] = cen.x.to_numpy(), cen.y.to_numpy()
    tab = T02.load(ctx.dep("t0_2"), columns=["cell_id", "county"])
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(C.PANEL_YEARS) & ~th.A_poor.astype(bool)]
    abar = th.groupby("cell_id").A_m.mean().clip(upper=70.0).rename("Abar")

    # ══════ STEP V-2  per tile and year: July and August cell sums and counts, both versions ══════
    frames = io.tile_frames("openet")
    sig = CL.cells_signature(geo)
    n = len(geo)
    acc = {(v, y, m): np.zeros((2, n)) for v in PATHS for y in YEARS for m in (7, 8)}
    npx = np.zeros(n)
    for t in C.KS_TILES:
        F = frames.get(t)
        if F is None:
            continue
        ids = CL.tile_ids(geo, F, f"{C.shared_root()}/cellids", sig)
        m = ids >= 0
        if not m.any():
            continue
        idv = ids[m].astype(np.int64)
        npx += np.bincount(idv, minlength=n)
        for y in YEARS:
            for v, pat in PATHS.items():
                p = pat.format(y=y, t=t)
                if not os.path.exists(p):
                    raise PipelineStop(f"missing {p}")
                with nc.Dataset(p) as ds:
                    months = _month_index(ds)
                    for mo in (7, 8):
                        vals = np.ma.filled(ds["et_ensemble_mad"][months.index(mo)].astype("float64"), np.nan)[m]
                        ok = np.isfinite(vals)
                        acc[(v, y, mo)][0] += np.bincount(idv[ok], weights=vals[ok], minlength=n)
                        acc[(v, y, mo)][1] += np.bincount(idv[ok], minlength=n)
        print("tile", t, flush=True)

    # ══════ STEP V-3  cell-year table: July + August per version (>= 80% valid each month) ══════
    rows = []
    for y in YEARS:
        rec = dict(cell_id=geo.cell_id.to_numpy(), role=geo.role.to_numpy(), year=y, n_px=npx)
        for v in PATHS:
            jj = []
            for mo in (7, 8):
                s, c = acc[(v, y, mo)]
                jj.append(np.where((npx > 0) & (c >= MIN_VALID * npx), s / np.maximum(c, 1), np.nan))
            rec[v] = jj[0] + jj[1]
        rows.append(pd.DataFrame(rec))
    d = pd.concat(rows, ignore_index=True).merge(tab, on="cell_id").merge(abar.reset_index(), on="cell_id", how="left")
    d["diff"] = d["v2.1"] - d["v2.0"]
    d.to_parquet(f"{out}/cell_year.parquet", index=False)

    # ══════ STEP V-4  agreement: slope of the difference on Abar, and mean difference within 10% ══════
    res = []
    for role in ("cohort", "rainfed"):
        s = d[(d.role == role) & np.isfinite(d[["diff", "Abar"]].to_numpy(float)).all(1)].reset_index(drop=True)
        f = stats.fe_ols(s["diff"].to_numpy(), s.Abar.to_numpy()[:, None], fe=[s.year.astype(str).to_numpy()],
                         cluster=s.county.astype(str).to_numpy())
        G = int(f["n_clusters"])
        lo, hi = stats.ci95(float(f["beta"][0]), float(f["se"][0]), G)
        rel = float(s["diff"].mean() / s["v2.0"].mean())
        r = dict(role=role, cell_years=len(s), cells=int(s.cell_id.nunique()), counties=G,
                 v20_mean_mm=float(s["v2.0"].mean()), v21_mean_mm=float(s["v2.1"].mean()),
                 diff_mean_mm=float(s["diff"].mean()), diff_relative=rel,
                 slope_mm_per_m=float(f["beta"][0]), slope_lo=float(lo), slope_hi=float(hi),
                 slope_ci_includes_zero=bool(lo <= 0 <= hi), mean_within_10pct=bool(abs(rel) <= 0.10),
                 corr_v20_v21=float(np.corrcoef(s["v2.0"], s["v2.1"])[0, 1]),
                 **{f"diff_mean_{y}_mm": float(s.loc[s.year == y, "diff"].mean()) for y in YEARS})
        r["agree"] = r["slope_ci_includes_zero"] and r["mean_within_10pct"]
        res.append(r)
    res = pd.DataFrame(res)
    res.to_csv(f"{out}/version_check.csv", index=False)
    co = res[res.role == "cohort"].iloc[0]
    verdict = ("PASSES: Kansas 2011-2015 (v2.0) may join the pool" if co.agree else
               "FAILS: Kansas 2011-2015 does not join the pool")
    lines = ["# OpenET version check, Kansas (2016 and 2022 only)", "", __doc__, "",
             res.round(4).T.to_string(), "", f"**Cohort: {verdict}.**"]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
