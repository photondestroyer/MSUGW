"""Replication thickness for SW Nebraska and Texas High Plains (analysis_plan.md section 3). NO ET IS READ.

Check 2.4 (c2_4_thickness.py) with each region's inputs (decisions_rep.yaml R06-R08); D22-D26 values read from
the Kansas log, unchanged (R07):
  wells    NWIS January-April "Static" records (D22) of every state, within D23 max_km of the region's counties;
           Texas adds TWDB GWDB levels (when on disk). Aquifer code 11*/12*, or blank inside the HPA polygon
           (hp_bound2010 stands in for the Kansas-only KGS extent layer). Land surface from GLO30 (D22).
  water    R12 (method A): external-drift kriging, wte = S + regression kriging on land surface of (wte - S), S =
  table    TWDB HPAS 2020 head (Texas) / Haacker 2016 water table (Nebraska); 10-fold hold-out by well (folds fixed
           per well); ONE SE scale (95% coverage, D23) from held-out wells first measured after S's year and more
           than 1 km from older wells; whole-year hold-out (y from y-1 and y+1).
  base     Nebraska: USGS bottom (11HGHPLN), second surface Haacker AqBase. Texas: TWDB HPAS v2 GAM (Ogallala head
           minus saturated thickness, 2020), second surface USGS (R08). SE: 1.4826 x MAD of (base - second) by
           county x sqrt(D24 share).
  A        water table - base; thirds on the cohort's 2016-2024 mean A (D26); poor cell-years (D25).
Cells: cohort and rainfed cells of rep_cells.py.
Writes  H:/MSU_GWB/pilot_out/_main/replication/<region>/thickness_cell_year.parquet and, to
        pilot/results/complete_round_2026_11/replication/<region>/thickness/, validation, targets, county ranges.
Run:    PILOT_RUN_MODE=main python -m pilot.replication.rep_thickness sw_nebraska|texas_high_plains
"""
import json
import os
import sys

import numpy as np

FT = 0.3048


def nwis_wells(C, d22, counties, max_km):
    """NWIS January-April static levels, one median per well-year, within max_km of the counties (EPSG:5070)."""
    import geopandas as gpd
    import netCDF4 as nc
    import pandas as pd
    from ..common import io
    ds = nc.Dataset(io.path("wells_ts"))
    sidx = np.asarray(ds["station_index"][:])
    year, month, ok = io.well_dates(np.ma.filled(ds["time"][:].astype(float), np.nan))
    stext = [str(x) for x in ds["status_text"][:]]
    status = np.asarray(ds["status"][:])
    dtw = np.ma.filled(ds["depth_to_water"][:].astype(float), np.nan)
    st = dict(usgs_site=np.array([str(x) for x in ds["usgs_site_no"][:]]), lon=np.asarray(ds["lon"][:], float),
              lat=np.asarray(ds["lat"][:], float), aquifer=np.array([str(x) for x in ds["aquifer"][:]]))
    ds.close()
    m = ok & np.isin(month, d22["usgs_months"]) & np.isfinite(dtw) & np.isin(year, C.WELL_YEARS)
    df = pd.DataFrame(dict(si=sidx[m], year=year[m], month=month[m], dtw_ft=dtw[m],
                           status=[stext[k] if 0 <= k < len(stext) else "" for k in status[m]]))
    df = df[df.status.str.split(";").str[0].str.strip().isin(d22["usgs_status"])]
    for k, v in st.items():
        df[k] = v[df.si.to_numpy()]
    g = gpd.GeoSeries(gpd.points_from_xy(df.lon, df.lat), crs=4269).to_crs(5070)
    near = g.within(counties.union_all().buffer(max_km * 1000)).to_numpy()
    df = df[near].assign(x5070=g.x.to_numpy()[near], y5070=g.y.to_numpy()[near])
    out = (df.groupby(["usgs_site", "year"]).agg(dtw_ft=("dtw_ft", "median"), x5070=("x5070", "first"),
                                                 y5070=("y5070", "first"), aquifer=("aquifer", "first"))
           .reset_index())
    out["well_id"] = "USGS:" + out.usgs_site
    out["source"] = "NWIS Jan-Apr static"
    return out


def necsd_wells(C, d22, counties, max_km, nwis=None):
    """UNL-CSD (NECSD slice of the merged well file; WLDB.zip, downloaded 2026-10-07): January-April levels
    (D22 months), not flagged as a repeat of an earlier source, season not 'Fall'; one median per well-year within
    max_km of the counties. A well-year within 50 m of an NWIS well of the same year is dropped (NWIS kept). The
    database has no aquifer field, so usable() keeps these wells by position (inside the HPA polygon), as for blank
    NWIS codes. Added 2026-11-25 AFTER the results (REP_NECSD=1; plan section 10)."""
    import geopandas as gpd
    import netCDF4 as nc
    import pandas as pd
    from scipy.spatial import cKDTree
    from ..common import io
    ds = nc.Dataset(io.path("wells_ts"))
    k = [str(x) for x in ds["source_name"][:]].index("NECSD")
    o0, on = int(ds["source_first_obs"][k]), int(ds["source_obs_count"][k])
    sidx = np.asarray(ds["station_index"][o0:o0 + on])
    year, month, ok = io.well_dates(np.ma.filled(ds["time"][o0:o0 + on].astype(float), np.nan))
    dtw = np.ma.filled(ds["depth_to_water"][o0:o0 + on].astype(float), np.nan)
    dup = np.ma.filled(ds["duplicate_of_other_source"][o0:o0 + on], 0).astype(bool)
    stext = [str(x) for x in ds["status_text"][:]]
    season = np.array([stext[s] if 0 <= s < len(stext) else "" for s in np.asarray(ds["status"][o0:o0 + on])])
    wid = np.array([str(x) for x in ds["well_id"][:]])
    lon, lat = np.asarray(ds["lon"][:], float), np.asarray(ds["lat"][:], float)
    ds.close()
    m = (ok & np.isin(month, d22["usgs_months"]) & np.isfinite(dtw) & np.isin(year, C.WELL_YEARS) & ~dup
         & (season != "Fall"))
    df = pd.DataFrame(dict(well_id=wid[sidx[m]], year=year[m], dtw_ft=dtw[m], lon=lon[sidx[m]], lat=lat[sidx[m]]))
    g = gpd.GeoSeries(gpd.points_from_xy(df.lon, df.lat), crs=4269).to_crs(5070)
    near = g.within(counties.union_all().buffer(max_km * 1000)).to_numpy()
    df = df[near].assign(x5070=g.x.to_numpy()[near], y5070=g.y.to_numpy()[near])
    out = (df.groupby(["well_id", "year"]).agg(dtw_ft=("dtw_ft", "median"), x5070=("x5070", "first"),
                                               y5070=("y5070", "first")).reset_index())
    out["aquifer"] = ""
    out["source"] = "UNL-CSD Jan-Apr"
    n0 = len(out)
    if nwis is not None and len(nwis):
        keep = np.ones(len(out), bool)
        for y, idx in out.groupby("year").groups.items():
            nw = nwis[nwis.year == y]
            if len(nw):
                dist, _ = cKDTree(np.c_[nw.x5070, nw.y5070]).query(np.c_[out.loc[idx, "x5070"], out.loc[idx, "y5070"]])
                keep[out.index.get_indexer(idx)] = dist > 50.0
        out = out[keep]
    print(f"UNL-CSD: {int(m.sum())} measurements kept; {n0} well-years near the counties, {n0 - len(out)} dropped as "
          f"NWIS duplicates", flush=True)
    return out.reset_index(drop=True)


TWDB_CSV = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-23/twdb_gwdb/WaterLevelsDownloads.csv"
# The file's aquifer description holds unquoted commas, so rows are parsed by anchors: lat/lon, STATUS, then the
# fixed fields after it (month, day, year, date, time, depth to water, ...). Unparsed lines are counted.
_RX = (r'^(?P<swn>[^,]*),[^,]*,(?P<county>[^,]*),.*?,(?P<lat>-?\d+\.\d+),(?P<lon>-\d+\.\d+),'
       r'.*?,(?P<status>Publishable|Not Publishable|No Measurement|Questionable),'
       r'(?P<m>\d*),(?P<d>\d*),(?P<y>\d*),[^,]*,[^,]*,(?P<wl>[^,]*),(?P<rest>.*)$')


def twdb_wells(C, counties, max_km, nwis=None):
    """TWDB GWDB levels (R06): January-April, STATUS Publishable, no remark of pumping, depth to water >= 0; one
    median per well-year within max_km of the counties. A TWDB well-year within 50 m of an NWIS well of the same
    year is dropped (the NWIS record is kept). None when the file is not on disk."""
    import re
    import geopandas as gpd
    import pandas as pd
    from scipy.spatial import cKDTree
    if not os.path.exists(TWDB_CSV):
        return None
    rx, code_rx = re.compile(_RX), re.compile(r",(\d{3}[A-Z0-9]+) - ")
    rows, unparsed = [], 0
    months = {str(m) for m in range(1, 5)}
    with open(TWDB_CSV, encoding="utf-8", errors="replace") as fh:
        next(fh)
        for line in fh:
            m = rx.match(line.rstrip("\n"))
            if not m:
                unparsed += 1
                continue
            if m["status"] != "Publishable" or m["m"] not in months or not m["y"] or "pump" in m["rest"].lower():
                continue
            y = int(m["y"])
            if y not in C.WELL_YEARS or not m["wl"]:
                continue
            c = code_rx.search(line)
            rows.append((m["swn"], y, float(m["wl"]), float(m["lat"]), float(m["lon"]), c.group(1) if c else ""))
    df = pd.DataFrame(rows, columns=["swn", "year", "dtw_ft", "lat", "lon", "aquifer"])
    g = gpd.GeoSeries(gpd.points_from_xy(df.lon, df.lat), crs=4269).to_crs(5070)
    near = g.within(counties.union_all().buffer(max_km * 1000)).to_numpy()
    df = df[near].assign(x5070=g.x.to_numpy()[near], y5070=g.y.to_numpy()[near])
    out = (df.groupby(["swn", "year"]).agg(dtw_ft=("dtw_ft", "median"), x5070=("x5070", "first"),
                                           y5070=("y5070", "first"), aquifer=("aquifer", "first")).reset_index())
    out["well_id"] = "TWDB:" + out.swn
    out["source"] = "TWDB GWDB Jan-Apr publishable"
    n0 = len(out)
    if nwis is not None and len(nwis):
        keep = np.ones(len(out), bool)
        for y, idx in out.groupby("year").groups.items():
            nw = nwis[nwis.year == y]
            if len(nw):
                dist, _ = cKDTree(np.c_[nw.x5070, nw.y5070]).query(np.c_[out.loc[idx, "x5070"], out.loc[idx, "y5070"]])
                keep[out.index.get_indexer(idx)] = dist > 50.0
        out = out[keep]
    print(f"TWDB: {len(rows)} measurements kept of the file ({unparsed} lines unparsed); {n0} well-years near the "
          f"counties, {n0 - len(out)} dropped as NWIS duplicates", flush=True)
    return out.drop(columns="swn").reset_index(drop=True)


CO_DWR_JSON = ("H:/MSU_GWB/datasets/merged_datasets/extension_downloads_2026-11-30/raw/co_dwr_measurements.json")


def co_dwr_wells(C, counties, max_km, nwis=None):
    """Colorado DWR levels (extension, analyst 2026-11-30): January-April (D22), depth >= 0, one median per well-year
    within max_km of the counties; Ogallala or untagged wells kept as blank code (D22's HPA-polygon rule); a well-year
    within 50 m of an NWIS well of the same year is dropped (the NWIS record is kept), as twdb_wells."""
    import json
    import geopandas as gpd
    import pandas as pd
    from scipy.spatial import cKDTree
    if not os.path.exists(CO_DWR_JSON):
        return None
    rows = []
    for wid, w in json.load(open(CO_DWR_JSON)).items():
        aq = str(w.get("aquifers") or "").upper()
        code = "" if (not aq or "OGALLALA" in aq) else aq
        for d, dtw in w["m"]:
            if not d or dtw is None or int(d[5:7]) not in range(1, 5) or int(d[:4]) not in C.WELL_YEARS:
                continue
            rows.append((wid, int(d[:4]), float(dtw), w["latitude"], w["longitude"], code))
    df = pd.DataFrame(rows, columns=["wid", "year", "dtw_ft", "lat", "lon", "aquifer"]).dropna(subset=["lat", "lon"])
    g = gpd.GeoSeries(gpd.points_from_xy(df.lon, df.lat), crs=4326).to_crs(5070)
    near = g.within(counties.union_all().buffer(max_km * 1000)).to_numpy()
    df = df[near].assign(x5070=g.x.to_numpy()[near], y5070=g.y.to_numpy()[near])
    out = (df.groupby(["wid", "year"]).agg(dtw_ft=("dtw_ft", "median"), x5070=("x5070", "first"),
                                           y5070=("y5070", "first"), aquifer=("aquifer", "first")).reset_index())
    out["well_id"] = "CODWR:" + out.wid
    out["source"] = "Colorado DWR Jan-Apr"
    n0 = len(out)
    if nwis is not None and len(nwis):
        keep = np.ones(len(out), bool)
        for y, idx in out.groupby("year").groups.items():
            nw = nwis[nwis.year == y]
            if len(nw):
                dist, _ = cKDTree(np.c_[nw.x5070, nw.y5070]).query(np.c_[out.loc[idx, "x5070"], out.loc[idx, "y5070"]])
                keep[out.index.get_indexer(idx)] = dist > 50.0
        out = out[keep]
    print(f"Colorado DWR: {n0} well-years near the counties, {n0 - len(out)} dropped as NWIS duplicates", flush=True)
    return out.drop(columns="wid").reset_index(drop=True)


def usable(wy, d22):
    """D22 aquifer-code rule (blank kept inside the HPA polygon), land surface from GLO30, water-table elevation."""
    import geopandas as gpd
    from ..common import io
    hpa = io.vector("aquifer_shp").to_crs(5070).union_all()
    inside = gpd.GeoSeries(gpd.points_from_xy(wy.x5070, wy.y5070), crs=5070).within(hpa).to_numpy()
    code = wy.aquifer.fillna("").astype(str).str.strip()
    blank = code.isin(["", "nan", "None"])
    wy["code_ok"] = code.str.startswith(tuple(d22["keep_code_prefixes"])) | (blank & inside)
    sites = wy.drop_duplicates("well_id")[["well_id", "x5070", "y5070"]].copy()
    sites["land_m"] = io.sample_raster("dem", sites.x5070, sites.y5070, "EPSG:5070")
    wy = wy.merge(sites[["well_id", "land_m"]], on="well_id", how="left")
    wy["wte_m"] = wy.land_m - wy.dtw_ft * FT
    # water table below sea level is impossible here (lowest base at a well 354 m); drops one NWIS typo (s10, 2026-12-02)
    wy["use"] = wy.code_ok & (wy.dtw_ft >= 0) & np.isfinite(wy.land_m) & (wy.wte_m >= 0)
    return wy


def second_base_m(region, cells):
    """The second base surface at the cell centres (m). Nebraska: Haacker AqBase. Texas: TWDB HPAS v2 GAM, Ogallala
    layer: 2020 head minus 2020 saturated thickness (ft, half-mile model cells); NaN where the layer is dry."""
    from ..common import io
    if region != "texas_high_plains":                 # Nebraska and the extension regions (aquifer-wide layers)
        return cells.haacker_base_m.to_numpy(float)
    r = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-23/twdb_hpas_gam/rasters"
    hd = io.sample_raster(f"{r}/hd2020_og.tif", cells.x5070, cells.y5070, "EPSG:5070")
    sat = io.sample_raster(f"{r}/sat2020_og.tif", cells.x5070, cells.y5070, "EPSG:5070")
    return np.where(sat > 0, (hd - sat) * FT, np.nan)


def main(region):
    import pandas as pd
    from scipy.stats import norm
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import io, stats
    from ..core.errors import PipelineStop
    from .rep_cells import RES, counties_of
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the real inputs: run with PILOT_RUN_MODE=main")
    d22, d23, d24 = D.value("D22"), D.value("D23"), D.value("D24")
    big = f"{C.LOCAL_OUT}/_main/replication/{region}"
    necsd = os.environ.get("REP_NECSD") == "1" and region == "sw_nebraska"     # after the results; plan section 10
    ts = "_necsd" if necsd else ""
    res = f"{RES}/{region}/thickness{ts}"
    os.makedirs(res, exist_ok=True)

    # ══════ STEP T-1  wells and cells ══════
    counties = counties_of(region)
    wy = nwis_wells(C, d22, counties, d23["max_km"])
    tw = (twdb_wells(C, counties, d23["max_km"], wy) if region == "texas_high_plains"
          else co_dwr_wells(C, counties, d23["max_km"], wy) if region == "colorado_ext" else None)
    if tw is not None:
        wy = pd.concat([wy, tw], ignore_index=True)
    if necsd:
        wy = pd.concat([wy, necsd_wells(C, d22, counties, d23["max_km"], wy)], ignore_index=True)
    w_all = usable(wy, d22)
    wy = w_all[w_all.use]
    cells = pd.read_parquet(f"{big}/cells.parquet")
    cells = cells[cells.role.isin(["cohort", "rainfed"]) & np.isfinite(cells.land_m)].reset_index(drop=True)
    cxy = np.c_[cells.x5070, cells.y5070]
    print(f"{region}: {len(wy)} usable well-years ({wy.well_id.nunique()} wells); {len(cells)} cells", flush=True)

    # ══════ STEP T-2  per year: external-drift kriging (R12, method A), location hold-out ══════
    # wte = S + RK(land surface) of (wte - S); S = earlier physically based surface (kriging_test.surface)
    import zlib
    from scipy.spatial import cKDTree
    from .kriging_test import S_YEAR, surface
    wy = wy[np.isfinite(surface(region, wy.x5070.to_numpy(), wy.y5070.to_numpy()))].copy()
    wy["S"] = surface(region, wy.x5070.to_numpy(), wy.y5070.to_numpy())
    wy["fold"] = [zlib.crc32(s.encode()) % 10 for s in wy.well_id]                  # fixed per well
    cS = surface(region, cells.x5070.to_numpy(), cells.y5070.to_numpy())
    models, pred, loc_cv = {}, [], []
    for y in C.WELL_YEARS:
        w = wy[wy.year == y]
        if len(w) < 30:
            print(f"  {y}: only {len(w)} wells, skipped", flush=True)
            continue
        xy = np.c_[w.x5070, w.y5070]
        rk = stats.RegressionKriging(xy, (w.wte_m - w.S).to_numpy(), w.land_m.to_numpy(), k=d23["neighbours"],
                                     max_km=d23["max_km"])
        models[y] = (rk, w)
        p, se = rk.predict(cxy, cells.land_m.to_numpy())
        pred.append(pd.DataFrame(dict(cell_id=cells.cell_id, year=y, wte_m=p + cS, wte_se_m=se,
                                      well_km=stats.nearest_km(cxy, xy))))
        f = w.fold.to_numpy()
        for k in range(10):
            tr, te = f != k, f == k
            if te.sum() == 0 or tr.sum() < 30:
                continue
            m = stats.RegressionKriging(xy[tr], (w.wte_m - w.S).to_numpy()[tr], w.land_m.to_numpy()[tr],
                                        k=d23["neighbours"], max_km=d23["max_km"])
            pp, ss = m.predict(xy[te], w.land_m.to_numpy()[te])
            loc_cv.append(pd.DataFrame(dict(year=y, well_id=w.well_id.to_numpy()[te], obs=w.wte_m.to_numpy()[te],
                                            pred=pp + w.S.to_numpy()[te], se=ss)))
        print(f"  {y}: {len(w)} wells", flush=True)
    pred = pd.concat(pred, ignore_index=True)
    loc_cv = pd.concat(loc_cv, ignore_index=True)
    loc_cv["err"] = loc_cv.pred - loc_cv.obs
    # R12: one SE scale, calibrated (D23's 95% coverage) on held-out wells independent of S - first measured after
    # S's year and more than 1 km from every older well
    cov = d23["se_coverage"]
    first = wy.groupby("well_id").year.min()
    loc = wy.drop_duplicates("well_id").set_index("well_id")[["x5070", "y5070"]]
    old = loc[first.reindex(loc.index).to_numpy() <= S_YEAR[region]]
    dist, _ = cKDTree(old.to_numpy()).query(loc.to_numpy())
    strict = (loc_cv.well_id.map(first).to_numpy() > S_YEAR[region]) & \
             (loc_cv.well_id.map(pd.Series(dist, index=loc.index)).to_numpy() > 1000.0)
    sc = loc_cv[strict]
    a_scale = float((sc.err / sc.se).abs().quantile(cov) / norm.ppf(0.5 + cov / 2))
    se_scale = pd.Series(a_scale, index=sorted(models))
    pred["wte_se_m"] = pred.wte_se_m * a_scale
    loc_cv["se_cal"] = loc_cv.se * a_scale
    loc_cv["strict_new_well"] = strict
    print(f"  R12 SE scale {a_scale:.2f} from {int(strict.sum())} strict held-out values", flush=True)

    # ══════ STEP T-3  whole-year hold-out ══════
    yr_cv = []
    for y in sorted(models):
        if y - 1 in models and y + 1 in models:
            _, w = models[y]
            xy = np.c_[w.x5070, w.y5070]
            pa, _ = models[y - 1][0].predict(xy, w.land_m.to_numpy())
            pb, _ = models[y + 1][0].predict(xy, w.land_m.to_numpy())
            yr_cv.append(pd.DataFrame(dict(year=y, well_id=w.well_id, obs=w.wte_m,
                                           pred=(pa + pb) / 2 + w.S.to_numpy())))
    yr_cv = pd.concat(yr_cv, ignore_index=True)
    yr_cv["err"] = yr_cv.pred - yr_cv.obs

    # ══════ STEP T-4  base and its SE from the spread between the two surfaces, by county (D24 share; R08) ══════
    usgs = cells.usgs_bottom_ft.to_numpy(float) * FT
    other = second_base_m(region, cells)
    # R08: Texas takes TWDB HPAS as the base (USGS the second surface); Nebraska takes USGS (Haacker the second)
    base, second = (other, usgs) if region == "texas_high_plains" else (usgs, other)
    cells["base_m"] = base
    diff = pd.Series(base - second)
    share = np.sqrt(d24["kgs_variance_share"])

    def robust(s):
        return share * 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s)))
    by_cty = diff.groupby(cells.county.to_numpy()).apply(robust)
    cells["base_se_m"] = cells.county.map(by_cty).fillna(robust(diff)).to_numpy()
    t = pred.merge(cells[["cell_id", "county", "role", "base_m", "base_se_m"]], on="cell_id")
    t["A_m"], t["A_se_m"] = DEF.thickness(t.wte_m, t.wte_se_m, t.base_m, t.base_se_m)

    # ══════ STEP T-5  thirds (D26) and poor cell-years (D25) ══════
    cm = t[t.year.isin(C.PANEL_YEARS) & (t.role == "cohort")].groupby("cell_id").A_m.mean()
    cuts = DEF.thickness_thirds(cm.to_numpy())
    third = pd.Series(DEF.assign_third(cm.to_numpy(), cuts), index=cm.index)
    t["A_third"] = t.cell_id.map(third).fillna("")
    from .rep_cells import REP_LOG
    max_se = float(D.value("R09", REP_LOG)["max_se_m"])        # R09: D25's 15 m, kept in both regions
    t["A_poor"] = DEF.thickness_poor(t.A_m, t.A_se_m, t.well_km, t.A_third, cuts,
                                     d=dict(D.value("D25"), max_se_m=max_se))
    panel = t[t.year.isin(C.PANEL_YEARS)]

    # ══════ STEP T-6  comparison with the Haacker water table (2011-2016) ══════
    comp = []
    for y in [y for y in range(2011, 2017) if y in models]:
        hw = io.sample_raster(f"{io.path('haacker_dir')}/WTelev_Clip_{y}.tif", cells.x5070, cells.y5070, "EPSG:5070")
        if y == 2016:          # this grid is in feet despite its README (as handled in c2_4_thickness)
            hw = hw * FT
        ours = t[t.year == y].set_index("cell_id").wte_m.reindex(cells.cell_id).to_numpy()
        dd = ours - hw
        comp.append(dict(product="Haacker water table", year=y, n=int(np.isfinite(dd).sum()),
                         median_diff_m=float(np.nanmedian(dd)),
                         mad_m=float(np.nanmedian(np.abs(dd - np.nanmedian(dd))))))
    comp = pd.DataFrame(comp)

    # ══════ STEP T-7  targets and support numbers (reported, never enforced) ══════
    co = panel[panel.role == "cohort"]
    share8 = co.groupby("year").well_km.apply(lambda s: float((s <= C.TARGETS["well_km"]).mean()))
    good = co[~co.A_poor.astype(bool)]
    cmean = good.groupby(["county", "cell_id"]).agg(A=("A_m", "mean"), se=("A_se_m", "mean")).reset_index()
    cmean["third"] = cmean.cell_id.map(third)
    per = cmean.groupby("county").third.value_counts().unstack(fill_value=0).reindex(
        columns=["thin", "middle", "thick"], fill_value=0)
    both = per[(per.thin >= C.TARGETS["both_thirds_cells"]) & (per.thick >= C.TARGETS["both_thirds_cells"])]
    thin, thick = cmean[cmean.third == "thin"], cmean[cmean.third == "thick"]
    gap = float(thick.A.median() - thin.A.median()) if len(thin) and len(thick) else np.nan
    se_gap = float(np.sqrt(thin.se.median() ** 2 + thick.se.median() ** 2)) if len(thin) and len(thick) else np.nan
    names = counties.set_index("county").name
    ranges = cmean.groupby("county").agg(cells=("A", "size"), A_min=("A", "min"), A_median=("A", "median"),
                                         A_max=("A", "max"), under_30m=("A", lambda s: int((s < 30).sum())),
                                         over_50m=("A", lambda s: int((s > 50).sum()))).reset_index()
    ranges.insert(1, "name", ranges.county.map(names))
    ranges = ranges.merge(per.reset_index(), on="county", how="left")
    ranges["has_both_thirds"] = ranges.county.isin(both.index)

    def err_stats(df):
        return df.groupby("year").err.agg(n="size", bias_m="mean",
                                          rmse_m=lambda e: float(np.sqrt((e ** 2).mean()))).reset_index()
    vstats = pd.concat([err_stats(loc_cv).assign(holdout="well locations"),
                        err_stats(yr_cv).assign(holdout="whole years")], ignore_index=True)
    tg = pd.DataFrame([
        dict(target="cohort cells within 8 km of a measured well, worst panel year",
             target_value=C.TARGETS["well_share"], observed=float(share8.min()) if len(share8) else np.nan),
        dict(target="counties with >= 50 cells in both thin and thick thirds",
             target_value=C.TARGETS["both_thirds_counties"], observed=int(len(both))),
        dict(target="thin-to-thick difference / its SE", target_value=C.TARGETS["thin_thick_se_ratio"],
             observed=gap / se_gap if se_gap else np.nan),
        dict(target="cohort cell-years with poor thickness (excluded)", target_value=None,
             observed=float(co.A_poor.astype(bool).mean())),
        dict(target="cohort cells with a usable mean A (2016-2024)", target_value=None, observed=int(len(cmean)))])

    # ══════ STEP T-8  write ══════
    t[["cell_id", "county", "role", "year", "wte_m", "wte_se_m", "base_m", "base_se_m", "A_m", "A_se_m", "well_km",
       "A_poor", "A_third"]].to_parquet(f"{big}/thickness_cell_year{ts}.parquet", index=False)
    w_all.to_csv(f"{res}/well_year.csv", index=False)
    loc_cv.to_csv(f"{res}/validation_location.csv", index=False)
    yr_cv.to_csv(f"{res}/validation_year.csv", index=False)
    vstats.to_csv(f"{res}/validation_stats.csv", index=False)
    comp.to_csv(f"{res}/comparison.csv", index=False)
    tg.to_csv(f"{res}/targets.csv", index=False)
    ranges.to_csv(f"{res}/county_A_range.csv", index=False)
    share8.rename("share").reset_index().to_csv(f"{res}/well_support_by_year.csv", index=False)
    by_cty.rename("base_se_m").rename_axis("county").reset_index().to_csv(f"{res}/base_se_by_county.csv", index=False)
    with open(f"{res}/thirds.json", "w") as fh:
        json.dump(dict(cuts_m=cuts, n_cohort_cells=int(len(cm)), years=sorted(int(y) for y in models),
                       se_scale_by_year={str(k): float(v) for k, v in se_scale.items()}), fh, indent=1)
    rmse_l = float(np.sqrt((loc_cv.err ** 2).mean()))
    rmse_y = float(np.sqrt((yr_cv.err ** 2).mean())) if len(yr_cv) else np.nan
    summary = [f"# Thickness, {region} (no ET read)", "", __doc__, "",
               f"Usable well-years {len(wy)} ({wy.well_id.nunique()} wells); years kriged {sorted(models)}.",
               f"Held-out RMSE: well locations {rmse_l:.2f} m, whole years {rmse_y:.2f} m.",
               f"Base SE by county (m): median {by_cty.median():.1f}, range {by_cty.min():.1f}-{by_cty.max():.1f}.",
               f"Thirds cut on {len(cm)} cohort cells: {cuts[0]:.1f} m and {cuts[1]:.1f} m; "
               f"SE limit (R09) {max_se:.1f} m.", "",
               tg.to_string(index=False), "", comp.round(2).to_string(index=False), "",
               ranges.round(1).to_string(index=False)]
    with open(f"{res}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(summary) + "\n")
    print("\n".join(summary[4:]))


if __name__ == "__main__":
    main(sys.argv[1])
