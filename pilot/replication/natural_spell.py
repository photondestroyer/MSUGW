"""Natural vegetation near shallow wells through a dry spell: does the groundwater subsidy fade? EXPLORATORY
(analysis_plan.md section 10, row of 2026-11-28, third request).

Units: wells of the merged well file (no duplicates, in the aquifer polygon) in the study counties of each sample;
median depth to water over the sample years (>= 2 years measured): shallow <= 5 m, deep >= 20 m; counties without a
shallow well are dropped.
Natural pixels: CDL forest, shrub, grass/pasture and wetland classes (NATURAL) in every sample year with a CDL tile,
within 500 m of the well. Per well and month (May-September): mean OpenET ensemble ET over its natural pixels
(>= MIN_PX pixels, >= 80% of them valid).
Extra ET G = county-month mean of shallow wells minus deep wells; dry spells and the model as drought_timing part (C)
(months since spell onset 0, 1, 2, 3+; county-by-calendar-month effects; county clusters; fixest-type SE), for G and
for the shallow and deep parts alone.
Writes pilot_out/_main/replication/<sample>/natural_well_month.parquet and
       pilot/results/complete_round_2026_11/replication/drought_timing/natural_spell.csv.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.natural_spell
"""
import json
import os

import numpy as np

from . import drought_timing as DT

SAMPLES = ["kansas_2011_2015", "kansas_2016_2024", "sw_nebraska", "texas_high_plains"]
# CDL: 63 forest, 64 shrubland, 87 wetlands, 141-143 deciduous/evergreen/mixed forest, 152 shrubland,
# 176 grassland/pasture, 190 woody wetlands, 195 herbaceous wetlands
NATURAL = [63, 64, 87, 141, 142, 143, 152, 176, 190, 195]
R_M, SHALLOW, DEEP, MIN_PX = 500.0, 5.0, 20.0, 10


def tiles_years(sample):
    """Tiles, years and OpenET path of a sample (as rep_et.jobs_for; shortcut: copied, keep the two in step)."""
    from .. import config as C
    from . import regions as RG
    from .check_inputs import openet_path
    root = os.environ.get("PILOT_LOCAL_DRIVE", "H:/MSU_GWB/drive_local/MSUGWB")
    if sample == "kansas_2011_2015":
        f = root + "/OPENET_v2_0_monthly_30m_tiles/{y}/{t}/OPENET_v2_0_monthly_30m_tiles_{t}_{y}_Ogallala.nc"
        return C.KS_TILES, list(range(2011, 2016)), lambda t, y: f.format(t=t, y=y)
    if sample == "kansas_2016_2024":
        f = root + "/OPENET_v2_1_monthly_30m_tiles_KS_pilot/{y}/{t}/OPENET_v2_1_monthly_30m_tiles_{t}_{y}_Ogallala.nc"
        return C.KS_TILES, list(range(2016, 2025)), lambda t, y: f.format(t=t, y=y)
    r = RG.REGIONS[sample]
    return r["new_tiles"] + r["shared_tiles"], RG.YEARS, lambda t, y: openet_path(root, sample, t, y)


def wells(sample, years):
    """Shallow and deep wells in the sample's study counties: st, lon, lat, county, median depth (m), band."""
    import geopandas as gpd
    import netCDF4 as nc
    import pandas as pd
    from ..common import io
    from .rep_monthly import counties
    w = nc.Dataset(io.path("wells_ts"))
    st, yr = w["station_index"][:], w["year"][:]
    dtw = np.ma.filled(w["depth_to_water"][:], np.nan) * 0.3048
    dup, inpoly = w["duplicate_of_other_source"][:], w["in_polygon"][:] == 1
    lat, lon = np.ma.filled(w["lat"][:], np.nan), np.ma.filled(w["lon"][:], np.nan)
    w.close()
    ok = np.isfinite(dtw) & (dtw >= 0) & (dtw < 300) & (dup == 0) & inpoly[st] & np.isin(yr, years)
    d = pd.DataFrame(dict(st=st[ok], dtw=dtw[ok])).groupby("st").dtw.agg(["median", "size"])
    d = d[d["size"] >= 2]
    d["band"] = np.where(d["median"] <= SHALLOW, "shallow", np.where(d["median"] >= DEEP, "deep", ""))
    d = d[d.band != ""].reset_index()
    g = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(lon[d.st], lat[d.st]), crs=4326)
    g["lon"], g["lat"] = lon[d.st], lat[d.st]
    g = gpd.sjoin(g.to_crs(5070), counties(sample)[["county", "geometry"]], predicate="within")
    keep = g.groupby("county").band.transform(lambda b: (b == "shallow").any()).astype(bool)
    return g[keep].drop(columns=["geometry", "index_right"]).reset_index(drop=True)


def well_months(sample):
    """Per well, year and month: mean ensemble ET over natural pixels within R_M of the well."""
    import pandas as pd
    from pyproj import Transformer
    from .. import config as C
    from ..common import io
    from ..phase1 import et_cells as ET
    from .rep_et import open_tile
    tiles, years, path_of = tiles_years(sample)
    W = wells(sample, years)
    print(f"{sample}: {int((W.band == 'shallow').sum())} shallow, {int((W.band == 'deep').sum())} deep wells "
          f"in {W.county.nunique()} counties", flush=True)
    cdl_frames = io.tile_frames("cdl")
    rad = int(np.ceil(R_M / C.PIXEL_M))
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    disk = (yy ** 2 + xx ** 2) * C.PIXEL_M ** 2 <= R_M ** 2
    out = []
    for tile in tiles:
        first = next((path_of(tile, y) for y in years if os.path.exists(path_of(tile, y))), None)
        if first is None or tile not in cdl_frames:
            continue
        ds = open_tile(first)
        F = json.loads(ds.getncattr("frame"))
        ds.close()
        Fc = cdl_frames[tile]
        if (Fc["x0"], Fc["y0"], Fc["w"], Fc["h"]) != (F["x0"], F["y0"], F["w"], F["h"]):
            print(f"  {tile}: CDL and OpenET frames differ, skipped", flush=True)
            continue
        x, y = Transformer.from_crs(4326, F["crs"], always_xy=True).transform(W.lon.to_numpy(), W.lat.to_numpy())
        r = np.floor((F["y0"] - y) / C.PIXEL_M).astype(int)
        c = np.floor((x - F["x0"]) / C.PIXEL_M).astype(int)
        inn = np.where((r >= rad) & (r < F["h"] - rad) & (c >= rad) & (c < F["w"] - rad))[0]
        if not len(inn):
            continue
        nat = None                                               # natural in every sample year with a CDL file
        for yv in years:
            p = io.cdl_file(tile, yv)
            if not os.path.exists(p):
                continue
            cd = io.open_tile(p)
            m = np.isin(np.asarray(cd["cropland"][:]), NATURAL)
            cd.close()
            nat = m if nat is None else nat & m
        if nat is None:
            continue
        win = {i: (nat[r[i] - rad:r[i] + rad + 1, c[i] - rad:c[i] + rad + 1] & disk) for i in inn}
        win = {i: m for i, m in win.items() if m.sum() >= MIN_PX}
        if not win:
            continue
        for yv in years:
            p = path_of(tile, yv)
            if not os.path.exists(p):
                continue
            ds = open_tile(p)
            ty, tm = io.openet_months(ds)
            for mo in DT.MONTHS:
                k = np.where((ty == yv) & (tm == mo))[0]
                if not len(k):
                    continue
                e = ET.read_at(ds, C.ET_ENSEMBLE, (int(k[0]), 0, F["h"], 0, F["w"])).astype("float64")
                e[e == ET.FILL] = np.nan
                for i, m in win.items():
                    v = e[r[i] - rad:r[i] + rad + 1, c[i] - rad:c[i] + rad + 1][m]
                    if np.isfinite(v).mean() >= 0.8:
                        out.append((int(W.st[i]), W.county[i], W.band[i], yv, mo, float(np.nanmean(v)), int(m.sum())))
            ds.close()
        print(f"  {tile}: {len(win)} wells with natural pixels", flush=True)
    return pd.DataFrame(out, columns=["st", "county", "band", "year", "month", "et", "n_px"])


OUT_NV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                      "natural_vegetation_buffer")


def county_panel(sample):
    """County-year-month shallow, deep and G with the spell index k; None when no county holds both bands."""
    import pandas as pd
    from .. import config as C
    p = f"{C.LOCAL_OUT}/_main/replication/{sample}/natural_well_month.parquet"
    if os.path.exists(p):
        wm = pd.read_parquet(p)
    else:
        wm = well_months(sample)
        wm.to_parquet(p, index=False)
    wm = wm.drop_duplicates(["st", "year", "month"])                  # a well on two tiles' overlap counts once
    t = wm.groupby(["county", "year", "month", "band"]).et.mean().unstack("band")
    if not {"shallow", "deep"} <= set(t.columns):
        return None, wm
    t = t.dropna()
    t["G"] = t.shallow - t.deep
    return t.reset_index().merge(DT.monthly_weather(sample), on=["county", "year", "month"]), wm


def by_year(t, sample):
    """Anomalies from each county's calendar-month normal (months outside spells), per year and months since onset:
    mean over counties, t(G - 1) interval over county means. Plus one row per county-year spell (events)."""
    from scipy import stats as st
    v3 = ["G", "shallow", "deep"]
    normal = t[t.k < 0].groupby(["county", "month"])[v3].mean()
    a = t.join(normal, on=["county", "month"], rsuffix="_normal")
    for v in v3:
        a[f"{v}_anom"] = a[v] - a[f"{v}_normal"]
    a["since_onset"] = a.k.clip(upper=3).map({-1: "not_dry", 0: "0", 1: "1", 2: "2", 3: "3+"})
    rows = []
    for (y, s), g in a.groupby(["year", "since_onset"]):
        cm = g.groupby("county")[[f"{v}_anom" for v in v3]].mean()
        r = dict(sample=sample, year=y, months_since_onset=s, counties=len(cm), county_months=len(g),
                 mean_deficit_mm=g.deficit_mm.mean())
        for v in v3:
            x = cm[f"{v}_anom"].to_numpy()
            h = st.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
            r.update({f"{v}_anom_mm": x.mean(), f"{v}_lo": x.mean() - h, f"{v}_hi": x.mean() + h})
        rows.append(r)
    ev = []
    for (c, y), g in a[a.k >= 0].groupby(["county", "year"]):
        g = g.sort_values("month")
        start = g.month.to_numpy()[g.k.to_numpy() == 0]
        for m0 in start:                                            # one event per spell onset
            s = g[(g.month >= m0) & (g.month - m0 == g.k)]
            ev.append(dict(sample=sample, county=c, year=y, onset_month=int(m0), months=len(s),
                           **{f"G_anom_k{int(k)}": v for k, v in zip(s.k, s.G_anom)},
                           **{f"shallow_anom_k{int(k)}": v for k, v in zip(s.k, s.shallow_anom)},
                           **{f"deep_anom_k{int(k)}": v for k, v in zip(s.k, s.deep_anom)}))
    return rows, ev, a


def main_by_year():
    """Every sample with both bands, every year of its ET, written to results/natural_vegetation_buffer/."""
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    os.makedirs(OUT_NV, exist_ok=True)
    yr, ev, pooled, panel, wl = [], [], [], [], []
    for sample in SAMPLES:
        t, wm = county_panel(sample)
        n = wm.drop_duplicates("st").band.value_counts()
        wl.append(dict(sample=sample, years=f"{wm.year.min()}-{wm.year.max()}" if len(wm) else "",
                       shallow_wells=int(n.get("shallow", 0)), deep_wells=int(n.get("deep", 0)),
                       counties_both=0 if t is None else t.county.nunique(),
                       used=t is not None and t.county.nunique() >= 3))
        if t is None or t.county.nunique() < 3:
            continue
        r, e, a = by_year(t, sample)
        yr += r
        ev += e
        pooled += DT.spell_rows(t, sample, n)
        panel.append(a.assign(sample=sample))
    pd.DataFrame(wl).to_csv(f"{OUT_NV}/samples.csv", index=False)
    pd.DataFrame(yr).to_csv(f"{OUT_NV}/by_year.csv", index=False)
    pd.DataFrame(ev).to_csv(f"{OUT_NV}/events.csv", index=False)
    pd.DataFrame(pooled).rename(columns={"shallow_cells": "shallow_wells", "deep_cells": "deep_wells"}).to_csv(
        f"{OUT_NV}/pooled_all_years.csv", index=False)
    pd.concat(panel).to_csv(f"{OUT_NV}/county_month_panel.csv", index=False)
    print(pd.DataFrame(wl).to_string(index=False))
    show = pd.DataFrame(yr)[["sample", "year", "months_since_onset", "counties", "G_anom_mm", "G_lo", "G_hi",
                             "shallow_anom_mm", "deep_anom_mm"]]
    print(show.round(1).to_string(index=False))


def main():
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    rows = []
    for sample in SAMPLES:
        p = f"{C.LOCAL_OUT}/_main/replication/{sample}/natural_well_month.parquet"
        if os.path.exists(p):
            wm = pd.read_parquet(p)
        else:
            wm = well_months(sample)
            wm.to_parquet(p, index=False)
        wm = wm.drop_duplicates(["st", "year", "month"])              # a well on two tiles' overlap counts once
        t = wm.groupby(["county", "year", "month", "band"]).et.mean().unstack("band")
        if not {"shallow", "deep"} <= set(t.columns):
            print(f"{sample}: no county with both bands, skipped")
            continue
        t = t.dropna()
        t["G"] = t.shallow - t.deep
        t = t.reset_index().merge(DT.monthly_weather(sample), on=["county", "year", "month"])
        if t.county.nunique() < 3:
            print(f"{sample}: fewer than 3 counties with both bands, skipped")
            continue
        n = wm.drop_duplicates("st").band.value_counts()
        rows += DT.spell_rows(t, sample, n)
    rows = pd.DataFrame(rows).rename(columns={"shallow_cells": "shallow_wells", "deep_cells": "deep_wells"})
    os.makedirs(f"{RES}/drought_timing", exist_ok=True)
    rows.to_csv(f"{RES}/drought_timing/natural_spell.csv", index=False)
    print(rows.round(2).to_string(index=False))


if __name__ == "__main__":
    main_by_year() if os.environ.get("REP_BY_YEAR") == "1" else main()   # REP_BY_YEAR=1: per year and event
