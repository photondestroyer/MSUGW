"""ET extraction for the Texas and Nebraska samples (Next stpes.docx; GW_ET_High_Plains_pilot.docx; analysis_plan
section 3). The first read of confirmatory ET (after commit f8017c2, decisions R00-R13 fixed).

Per cohort / rainfed cell and month (June-August 2016-2024; OpenET v2.1 monthly), for the ensemble and each of the
six models, over two pixel sets:
  irr   the cell's pixels irrigated in >= 4 of 2011-2015 (LANID pixel nearest each OpenET pixel centre; pixel_et)
        -> outcome A, "July-August ET averaged over the pixels of each cell irrigated in the baseline years"
  all   every pixel of the cell -> outcome W (the Option B primary, identical for irrigated and rainfed cells)
A value is kept when >= 80% of the set's pixels are valid (D34 / D21 share; models: count > 0, valid_pixels).
D21 support is recorded: number of models valid in the cell-month (>= 4 of 6 = supported).
July + August only when both months are kept. Peak month (June-August, weather only) is chosen at analysis time.
kansas_2011_2015: OpenET v2.0, Kansas tiles, 2011-2015; baseline pixels irrigated in >= 4 of 2006-2010 (R11); the
Task 0.2 cell geometry.
Tiles: the region's new tiles from its own export, shared tiles from the Kansas export (check_inputs.openet_path);
the frame is read from each file. Workers read tile-years in parallel (PILOT_WORKERS); parts are resumable.
Prints validity shares only - no ET value is printed or plotted here.
Writes H:/MSU_GWB/pilot_out/_main/replication/<region>/et_cell_year.parquet (+ et_parts/).
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB PILOT_WORKERS=6
      python -m pilot.replication.rep_et texas_high_plains|sw_nebraska
      (REP_ET_AGGREGATE_ONLY=1 rebuilds et_cell_year.parquet from the existing parts without reading tiles)
"""
import json
import os
import sys

import numpy as np

MONTHS = [int(m) for m in os.environ.get("REP_ET_MONTHS", "6,7,8").split(",")]   # 5,9 for the monthly models
MIN_SHARE = 0.8


def open_tile(p):
    """io.open_tile, but the replication exports hold May-September only (processing_status 'partial', months
    '5 6 7 8 9'): accept 'partial' when the file's months include June-August."""
    import netCDF4 as nc
    from ..core.errors import SourceError
    ds = nc.Dataset(p, "r")
    ds.set_auto_maskandscale(False)
    st = str(getattr(ds, "processing_status", "complete"))
    held = {int(x) for x in str(getattr(ds, "months", " ".join(map(str, range(1, 13))))).split()}
    if st not in ("complete", "partial") or not set(MONTHS) <= held:
        ds.close()
        raise SourceError(f"{p}: processing_status {st!r}, months {sorted(held)} - June-August not complete")
    return ds


def open_job(job):
    """et_cells.open_job with this module's open_tile (same window, frame check and month lookup)."""
    from ..common import io
    r0, r1, c0, c1 = job["window"]
    ids = np.load(job["ids_path"])["ids"][r0:r1, c0:c1]
    ids = np.where(np.isin(ids, job["keep"]), ids, -1)
    ds = open_tile(job["path"])
    io.tile_frame_of(ds, {job["tile"]: job["frame"]}, job["tile"])
    yy, mm = io.openet_months(ds)
    ts = [(mo, int(k[0])) for mo in job["months"] for k in [np.where((yy == job["year"]) & (mm == mo))[0]] if len(k)]
    return ids, ds, ts


def et_part(job):
    """Worker: per cell and month of one tile-year, sums and valid counts over all pixels and over irr pixels."""
    import pandas as pd
    from .. import config as C
    from ..common import zonal
    from ..phase1 import et_cells as ET
    ids, ds, ts = open_job(job)
    r0, r1, c0, c1 = job["window"]
    H, W = job["frame"]["h"], job["frame"]["w"]
    irr = np.unpackbits(np.load(job["mask_path"])["m"])[:H * W].astype(bool).reshape(H, W)[r0:r1, c0:c1]
    n = job["n"]
    present = np.unique(ids[ids >= 0])
    if not len(present):
        ds.close()
        return None
    ids_irr = np.where(irr, ids, -1)
    _, n_all = zonal.total(ids, np.ones(ids.shape), n)
    _, n_irr = zonal.total(ids_irr, np.ones(ids.shape), n)
    out = []
    for mo, k in ts:
        t = (k, *job["window"])
        rec = dict(cell=job["cell_id"][present], year=job["year"], month=mo, npx_all=n_all[present],
                   npx_irr=n_irr[present])
        vals = {}
        ens = ET.read_at(ds, C.ET_ENSEMBLE, t).astype("float64")
        ens[ens == ET.FILL] = np.nan
        vals[C.ET_ENSEMBLE] = ens
        for m in C.ET_MODELS:
            raw = ET.read_at(ds, f"et_{m}", t)
            v = raw.astype("float64")
            v[~ET.valid_pixels(ds, m, t, et=raw)] = np.nan
            vals[f"et_{m}"] = v
        for var, v in vals.items():
            for dom, idd in (("all", ids), ("irr", ids_irr)):
                s, c = zonal.total(idd, v, n)
                rec[f"{var}_{dom}_sum"], rec[f"{var}_{dom}_n"] = s[present], c[present]
        out.append(pd.DataFrame(rec))
    ds.close()
    return pd.concat(out, ignore_index=True) if out else None


def jobs_for(region, cells, geo, parts):
    """One job per tile-year of the region that holds a cohort / rainfed cell and has no part yet."""
    from .. import config as C
    from ..common import cells as CL, grids, io
    from ..phase3 import pixel_et as PX
    from . import regions as RG
    from .check_inputs import openet_path
    root = os.environ.get("PILOT_LOCAL_DRIVE", "H:/MSU_GWB/drive_local/MSUGWB")
    sig = CL.cells_signature(cells)
    cache = f"{C.shared_root()}/cellids"
    mdir = f"{C.shared_root()}/irrmask"
    os.makedirs(mdir, exist_ok=True)
    done = set(os.listdir(parts))
    if region == "kansas_2011_2015":      # OpenET v2.0, Kansas tiles, cohort labelled from 2006-2010 (R11)
        tiles, years, label = C.KS_TILES, list(range(2011, 2016)), list(range(2006, 2011))
        v20 = root + "/OPENET_v2_0_monthly_30m_tiles/{y}/{t}/OPENET_v2_0_monthly_30m_tiles_{t}_{y}_Ogallala.nc"
        path_of = lambda t, y: v20.format(t=t, y=y)            # noqa: E731
    elif region == "kansas_2016_2024":    # the pilot years (exploratory): OpenET v2.1 Kansas tiles, labels 2011-2015
        tiles, years, label = C.KS_TILES, list(range(2016, 2025)), None
        v21 = root + "/OPENET_v2_1_monthly_30m_tiles_KS_pilot/{y}/{t}/OPENET_v2_1_monthly_30m_tiles_{t}_{y}_Ogallala.nc"
        path_of = lambda t, y: v21.format(t=t, y=y)            # noqa: E731
    else:
        r = RG.REGIONS[region]
        tiles, years, label = r["new_tiles"] + r["shared_tiles"], RG.YEARS, None
        path_of = lambda t, y: openet_path(root, region, t, y)  # noqa: E731
    jobs = []
    for tile in tiles:
        paths = {y: path_of(tile, y) for y in years}
        first = next((p for p in paths.values() if os.path.exists(p)), None)
        if first is None:
            print(f"  {tile}: no file", flush=True)
            continue
        ds = open_tile(first)
        F = json.loads(ds.getncattr("frame"))
        ds.close()
        ids = CL.tile_ids(geo, F, cache, sig)
        m = ids >= 0
        if not m.any():
            continue
        mp = f"{mdir}/irrmask_{grids.frame_key(F)}{'_2006-2010' if label else ''}.npz"
        if not os.path.exists(mp):
            np.savez_compressed(mp, m=np.packbits(PX.irr_mask(F, label_years=label).ravel()))
            print(f"  mask {tile} built", flush=True)
        rr, cc = np.where(m)
        window = (int(rr.min()), int(rr.max()) + 1, int(cc.min()), int(cc.max()) + 1)
        for y, p in paths.items():
            if f"{tile}_{y}.parquet" in done:
                continue
            if not os.path.exists(p):
                print(f"  MISSING {tile} {y}", flush=True)
                continue
            jobs.append(dict(tile=tile, year=y, path=p, frame=F, window=window, keep=np.arange(len(cells)),
                             months=MONTHS, ids_path=os.path.join(cache, f"ids_{sig}_{grids.frame_key(F)}.npz"),
                             mask_path=mp, n=len(cells), cell_id=cells.cell_id.to_numpy()))
    return jobs


def aggregate(parts_dirs):
    """Parts (every et_parts* folder) -> (one row per cell-year: per variable and pixel set, monthly means (>= 80%
    valid) and July + August; one row per cell-month, the same values in long form); D21 model counts."""
    import pandas as pd
    from .. import config as C
    allp = pd.concat([pd.read_parquet(f"{p}/{f}").assign(zone=f[:3]) for p in parts_dirs
                      for f in sorted(os.listdir(p))], ignore_index=True)
    # adjacent tiles of one UTM zone are added up (a cell crossing a tile edge); where zone-13 and zone-14 tiles
    # overlap, the same ground is in both, so the cell takes the zone that holds its data (R01) - never both
    allp = allp.groupby(["cell", "year", "month", "zone"], as_index=False).sum()
    E = f"{C.ET_ENSEMBLE}_all_n"
    best = allp.groupby(["cell", "year", "month"])[E].idxmax()
    allp = allp.loc[best.to_numpy()].drop(columns="zone").reset_index(drop=True)
    vars_ = [C.ET_ENSEMBLE] + [f"et_{m}" for m in C.ET_MODELS]
    cols = {}
    for dom in ("all", "irr"):
        npx = allp[f"npx_{dom}"].to_numpy()
        nmod = np.zeros(len(allp), int)
        for v in vars_:
            nv = allp[f"{v}_{dom}_n"].to_numpy()
            ok = (npx > 0) & (nv >= MIN_SHARE * npx)
            cols[f"{v}_{dom}"] = np.where(ok, allp[f"{v}_{dom}_sum"] / np.maximum(nv, 1), np.nan)
            if v != C.ET_ENSEMBLE:
                nmod += ok
        cols[f"models_ok_{dom}"] = nmod
    long = pd.concat([allp[["cell", "year", "month", "npx_all", "npx_irr"]], pd.DataFrame(cols)], axis=1)
    wide = long.pivot_table(index=["cell", "year"], columns="month",
                            values=[c for c in long.columns if c not in ("cell", "year", "month")])
    wide.columns = [f"{v}_m{m}" for v, m in wide.columns]
    wide = wide.reset_index().rename(columns={"cell": "cell_id"})
    for v in vars_:
        for dom in ("all", "irr"):
            if f"{v}_{dom}_m7" in wide and f"{v}_{dom}_m8" in wide:
                wide[f"{v}_{dom}_julaug"] = wide[f"{v}_{dom}_m7"] + wide[f"{v}_{dom}_m8"]   # NaN unless both
    return wide, long.rename(columns={"cell": "cell_id"})


def main(region):
    import logging
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    from ..phase1 import et_cells as ET
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    big = f"{C.LOCAL_OUT}/_main/replication/{region}"
    parts = f"{big}/et_parts" + ("" if MONTHS == [6, 7, 8] else "_m" + "".join(map(str, MONTHS)))
    os.makedirs(parts, exist_ok=True)

    class Ctx:
        log = logging.getLogger("rep_et")
        check_budget = staticmethod(lambda: None)

    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "role", "x5070", "y5070"])
    cells = cells[cells.role.isin(["cohort", "rainfed"])].reset_index(drop=True)
    import glob
    gp = f"{big}/cells.gpkg" if os.path.exists(f"{big}/cells.gpkg") else \
        sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.gpkg"))[-1]          # Kansas 2011-15: Task 0.2 cells
    geo = gpd.read_file(gp, layer="cells")[["cell_id", "geometry"]]
    geo = geo.set_index("cell_id").loc[cells.cell_id].reset_index()
    geo["x5070"], geo["y5070"] = cells.x5070.to_numpy(), cells.y5070.to_numpy()
    jobs = [] if os.environ.get("REP_ET_AGGREGATE_ONLY") else jobs_for(region, cells, geo, parts)
    print(f"{region}: {len(cells)} cohort/rainfed cells; {len(jobs)} tile-years to read", flush=True)
    for key, df in ET.run_jobs(Ctx(), et_part, jobs):
        if df is not None:
            df.to_parquet(f"{parts}/{key}.parquet", index=False)
        print("  part", key, flush=True)

    wide, long = aggregate(sorted(glob.glob(f"{big}/et_parts*")))
    wide.to_parquet(f"{big}/et_cell_year.parquet", index=False)
    long.to_parquet(f"{big}/et_cell_month.parquet", index=False)
    # validity only (no ET value is reported here)
    w = wide.merge(cells[["cell_id", "role"]], on="cell_id")
    E = C.ET_ENSEMBLE
    rows = []
    for role, g in w.groupby("role"):
        rows.append(dict(role=role, cell_years=len(g), cells=g.cell_id.nunique(),
                         julaug_valid_all=float(g[f"{E}_all_julaug"].notna().mean()),
                         julaug_valid_irr=float(g[f"{E}_irr_julaug"].notna().mean()),
                         median_irr_pixels=float(g.npx_irr_m7.median()),
                         d21_supported_jul_all=float((g.models_ok_all_m7 >= 4).mean())))
    v = pd.DataFrame(rows)
    os.makedirs(f"{RES}/{region}", exist_ok=True)
    v.to_csv(f"{RES}/{region}/et_validity.csv", index=False)
    print(v.round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
