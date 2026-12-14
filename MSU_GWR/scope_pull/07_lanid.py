"""lanid_irrigation_wells.nc - LANID-US v3.0 (Zenodo 5548555) at the study wells: for every annual map 1997-2017 the
value of the 30 m cell containing the well (1 irrigated, 0 not) and the irrigated fraction within 1 km and 5 km;
for every derived layer (irrFreq, maxIrrExt, ...) the value of the cell containing the well on that layer's own
native grid. Every Zenodo file is checked against Zenodo's size and MD5; GeoTIFFs come out with zipfile's CRC check."""
import os
import re
import zipfile

import numpy as np
import pyproj
import rasterio
from rasterio.windows import Window

import ptx
from ptx import E

log, run, pieces = ptx.start("lanid", min_free_gb=5)
rec = ptx.get(run, "https://zenodo.org/api/records/5548555").json()
FILES = {f["key"]: dict(url=f["links"]["self"], size=int(f["size"]), md5=f["checksum"].split(":", 1)[1])
         for f in rec["files"]}
RADII = (1000, 5000)
w = ptx.wells()


def get(name):
    p = os.path.join(run.raw, name)
    run.download(FILES[name]["url"], p, expect_size=FILES[name]["size"], expect_md5=FILES[name]["md5"])
    return p


LAYERS = {}
for name in FILES:
    if name.endswith(".zip") and not name.startswith("groundReference"):
        with zipfile.ZipFile(get(name)) as z:
            for m in z.namelist():
                if m.lower().endswith(".tif"):
                    LAYERS[os.path.splitext(os.path.basename(m))[0]] = (name, m)
    elif name.endswith(".tif"):
        LAYERS[name[:-4]] = (name, None)
ANNUAL = sorted(k for k in LAYERS if re.fullmatch(r"lanid\d{4}", k))
DERIVED = sorted(k for k in LAYERS if k not in ANNUAL)
log.info("annual %s..%s, derived %s", ANNUAL[0], ANNUAL[-1], DERIVED)


def tif(layer):
    zname, member = LAYERS[layer]
    if member is None:
        return get(zname)
    with zipfile.ZipFile(get(zname)) as z:
        return z.extract(member, os.path.join(run.raw, "tif"))


def cells(r):
    xs, ys = pyproj.Transformer.from_crs(4269, r.crs, always_xy=True).transform(w["lon"], w["lat"])
    return [r.index(a, b) for a, b in zip(xs, ys)]


REF = {}
for layer in ANNUAL:
    if pieces.done(layer):
        continue
    p = tif(layer)
    with rasterio.open(p) as r:
        g = (r.width, r.height, tuple(r.transform)[:6], r.crs.to_wkt(), r.dtypes[0])
        if REF and g != REF["g"]:
            raise E.DataIntegrityError(f"{layer}: grid differs from {ANNUAL[0]}")
        if not REF:
            h = int(np.ceil(max(RADII) / r.transform.a))
            yy, xx = np.mgrid[-h:h + 1, -h:h + 1] * r.transform.a
            REF.update(g=g, rc=cells(r), h=h, masks=[np.hypot(yy, xx) <= rad for rad in RADII], nodata=r.nodata)
        h, at = REF["h"], np.full(len(w["lat"]), 255, "uint8")
        frac = np.full((len(RADII), len(w["lat"])), np.nan, "float32")
        for i, (rr, cc) in enumerate(REF["rc"]):
            a = r.read(1, window=Window(cc - h, rr - h, 2 * h + 1, 2 * h + 1), boundless=True, fill_value=255)
            at[i] = a[h, h]
            for k, m in enumerate(REF["masks"]):
                v = a[m]
                v = v[v != 255]                                # 255 = outside the raster (boundless read)
                if v.size:
                    if not np.isin(v, (0, 1)).all():
                        raise E.DataIntegrityError(f"{layer}: values other than 0/1: {np.unique(v)[:10]}")
                    frac[k, i] = v.mean()
    os.remove(p)
    pieces.save(layer, dict(irrigated=at, irr_frac_1km=frac[0], irr_frac_5km=frac[1]), dict(nodata=REF["nodata"]))
    log.info("%s saved: %d wells on irrigated cells", layer, int((at == 1).sum()))

DINFO = {}
for layer in DERIVED:
    p = tif(layer)
    with rasterio.open(p) as r:
        rc = cells(r)
        vals = np.array([r.read(1, window=Window(c, rw, 1, 1), boundless=True, fill_value=r.nodata or 0)[0, 0]
                         for rw, c in rc], dtype=r.dtypes[0])
        DINFO[layer] = dict(dtype=r.dtypes[0], nodata=r.nodata, res=r.transform.a)
    if not pieces.done(layer):
        pieces.save(layer, {layer: vals}, DINFO[layer])
    if LAYERS[layer][1]:
        os.remove(p)

years = [int(a[5:]) for a in ANNUAL]
variables = {"irrigated": dict(dims=("well", "year"), dtype="uint8", fill=np.uint8(255),
                               attrs=dict(long_name="LANID annual map at the well's 30 m cell: 1 irrigated, 0 not")),
             "irr_frac_1km": dict(dims=("well", "year"), dtype="float32", fill=np.float32(np.nan),
                                  attrs=dict(units="1", long_name="irrigated fraction of 30 m cells within 1 km")),
             "irr_frac_5km": dict(dims=("well", "year"), dtype="float32", fill=np.float32(np.nan),
                                  attrs=dict(units="1", long_name="irrigated fraction of 30 m cells within 5 km"))}
for d, info in DINFO.items():
    variables[d] = dict(dims=("well",), dtype=info["dtype"],
                        fill=None if info["nodata"] is None else np.dtype(info["dtype"]).type(info["nodata"]),
                        attrs=dict(long_name=f"LANID derived layer {d} at the well's cell (its own {info['res']:.0f} m grid)"))
placements = [(a, {"irrigated": (slice(None), j), "irr_frac_1km": (slice(None), j), "irr_frac_5km": (slice(None), j)})
              for j, a in enumerate(ANNUAL)] + [(d, {d: (slice(None),)}) for d in DINFO]
ptx.write_nc(os.path.join(ptx.OUT, "lanid_irrigation_wells.nc"), dict(well=len(w["lat"]), year=len(years)),
             dict(ptx.well_coords(w), year=(("year",), np.array(years, "int16"), {})), variables, placements, pieces,
             dict(title="LANID-US v3.0 irrigation at the study wells",
                  source="https://doi.org/10.5281/zenodo.5548555",
                  references="Xie, Gibbs and Lark 2021, ESSD 13, 5689; Xie and Lark 2021, RSE 260, 112445",
                  comment="Values as distributed; 255 = the well lies outside the map."))
