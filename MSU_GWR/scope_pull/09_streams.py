"""stream_distance_wells.nc - distance from each study well to the nearest NHDPlus V2 flowline (network flowlines
from the USGS NHDPlus web service), measured in CONUS Albers (EPSG:5070), with that flowline's COMID, name, type and
stream order. Flowlines are fetched in a +-0.05 degree box around the well, widened to +-0.25 degree if empty. For
the 485 RpSy wells, Malakar's own distance (wells.nc: malakar_stream_dist) is compared and the agreement reported."""
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pyproj
from shapely.geometry import Point, shape
from shapely.ops import transform

import ptx
from ptx import E

log, run, pieces = ptx.start("streams")
WFS = "https://api.water.usgs.gov/geoserver/wmadata/ows"
TO_ALBERS = pyproj.Transformer.from_crs(4269, 5070, always_xy=True).transform
w = ptx.wells()
CHUNK = 250


def nearest(i):
    lo, la = float(w["lon"][i]), float(w["lat"][i])
    p = Point(TO_ALBERS(lo, la))
    for half in (0.05, 0.25):
        r = ptx.get(run, WFS, dict(service="WFS", version="1.0.0", request="GetFeature",
                                   typeName="wmadata:nhdflowline_network", outputFormat="application/json",
                                   srsName="EPSG:4269", bbox=f"{lo - half},{la - half},{lo + half},{la + half},EPSG:4269",
                                   propertyName="comid,gnis_name,ftype,streamorde,the_geom"))
        feats = r.json().get("features", []) if r is not None else []
        if feats:
            best = min(feats, key=lambda f: transform(TO_ALBERS, shape(f["geometry"])).distance(p))
            d = transform(TO_ALBERS, shape(best["geometry"])).distance(p)
            pr = best["properties"]
            return d, int(pr.get("comid") or -1), pr.get("gnis_name") or "", pr.get("ftype") or "", \
                int(pr.get("streamorde") or -1)
    return np.nan, -1, "", "", -1


keys = [(f"c{k:03d}", k * CHUNK, min(len(w["lat"]), (k + 1) * CHUNK)) for k in range((len(w["lat"]) + CHUNK - 1) // CHUNK)]
for key, a, b in keys:
    if pieces.done(key):
        continue
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(nearest, range(a, b)))
    pieces.save(key, dict(dist_to_flowline=np.array([x[0] for x in res], "float64"),
                          flowline_comid=np.array([x[1] for x in res], "int64"),
                          flowline_streamorder=np.array([x[4] for x in res], "int16")),
                dict(names=[x[2] for x in res], ftypes=[x[3] for x in res]))
    log.info("%s: wells %d-%d done", key, a, b - 1)

names = sum((pieces.index[k]["meta"]["names"] for k, _, _ in keys), [])
ftypes = sum((pieces.index[k]["meta"]["ftypes"] for k, _, _ in keys), [])
import netCDF4 as nc4                                                       # noqa: E402
with nc4.Dataset(os.path.join(ptx.OUT, "wells.nc")) as ds:
    mal = np.asarray(ds["malakar_stream_dist"][:], "float64")
dist = np.concatenate([pieces.load(k)["dist_to_flowline"] for k, _, _ in keys])
m = (mal > 0) & np.isfinite(dist)
agree = (f"RpSy wells with both distances: {int(m.sum())}; median |difference| {np.median(np.abs(dist[m] - mal[m])):.0f} m; "
         f"Spearman-like rank agreement {np.corrcoef(np.argsort(np.argsort(dist[m])), np.argsort(np.argsort(mal[m])))[0, 1]:.3f}")
log.info(agree)
ptx.write_nc(os.path.join(ptx.OUT, "stream_distance_wells.nc"), dict(well=len(w["lat"])),
             dict(ptx.well_coords(w), flowline_name=(("well",), np.array(names), {}),
                  flowline_ftype=(("well",), np.array(ftypes), {})),
             {"dist_to_flowline": dict(dims=("well",), dtype="float64", fill=np.nan,
                                       attrs=dict(units="m", long_name="distance to the nearest NHDPlus V2 network flowline "
                                                                       "(EPSG:5070)")),
              "flowline_comid": dict(dims=("well",), dtype="int64", fill=np.int64(-1), attrs=dict(long_name="NHDPlus COMID")),
              "flowline_streamorder": dict(dims=("well",), dtype="int16", fill=np.int16(-1),
                                           attrs=dict(long_name="Strahler stream order (NHDPlus streamorde)"))},
             [(k, {"dist_to_flowline": (slice(a, b),), "flowline_comid": (slice(a, b),), "flowline_streamorder": (slice(a, b),)})
              for k, a, b in keys], pieces,
             dict(title="Distance from the study wells to the nearest NHDPlus V2 flowline", source=WFS,
                  comment=agree))
