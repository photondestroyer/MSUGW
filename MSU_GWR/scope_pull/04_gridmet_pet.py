"""gridmet_pet_daily_wells.nc - gridMET daily grass reference ET (pet, ETo) in the gridMET cell containing each study
well, 1981-01-01 to the lab's newest day. Values are the lab's packed integers unchanged (uint16 <= 32767 stored as
int16, same bits) with its scale_factor / add_offset / _FillValue; `status` is the day's status in the lab's file
(0 permanent, 1 provisional, 2 early). Each yearly file is size-checked against the server, must be NetCDF/HDF5,
and must have the lab's grid, time units and consecutive days."""
import os
import re
from datetime import date, timedelta

import netCDF4 as nc4
import numpy as np

import ptx
from ptx import E

log, run, pieces = ptx.start("gridmet_pet")
BASE, PREFIX, Y0 = "https://www.northwestknowledge.net/metdata/data/", "pet", 1981
EPOCH = date(1900, 1, 1)

listing = ptx.get(run, BASE).text
years = sorted(int(y) for y in re.findall(rf'href="{PREFIX}_(\d{{4}})\.nc"', listing) if int(y) >= Y0)
w = ptx.wells()
REF = {}


def fetch(y):
    name = f"{PREFIX}_{y}.nc"
    h = run.http.head(BASE + name, allow_redirects=True, timeout=(30, 60))
    h.raise_for_status()
    path = os.path.join(run.raw, name)
    run.download(BASE + name, path, expect_size=int(h.headers["Content-Length"]),
                 magic=[b"\x89HDF", b"CDF\x01", b"CDF\x02"])
    return path, (h.headers.get("ETag", ""), h.headers.get("Last-Modified", ""))


def read(path):
    with nc4.Dataset(path) as ds:
        ds.set_auto_maskandscale(False)
        lat, lon = np.asarray(ds["lat"][:], "f8"), np.asarray(ds["lon"][:], "f8")
        days = np.asarray(ds["day"][:], "f8")
        tu = str(ds["day"].units).replace("T", " ").strip()
        if tu not in ("days since 1900-01-01 00:00:00", "days since 1900-01-01") or np.any(np.diff(days) != 1):
            raise E.DataIntegrityError(f"{path}: time axis {tu!r} / not consecutive")
        name = [k for k, v in ds.variables.items() if v.dimensions == ("day", "lat", "lon")]
        if len(name) != 1:
            raise E.DataIntegrityError(f"{path}: variables {name}")
        v = ds[name[0]]
        if REF and not (np.array_equal(lat, REF["lat"]) and np.array_equal(lon, REF["lon"])):
            raise E.DataIntegrityError(f"{path}: grid differs from the first year's")
        REF.setdefault("lat", lat)
        REF.setdefault("lon", lon)
        REF.setdefault("attrs", {k: v.getncattr(k) for k in v.ncattrs()})
        ii = np.abs(lat[:, None] - w["lat"][None, :]).argmin(0)     # cell whose centre is nearest = cell containing
        jj = np.abs(lon[:, None] - w["lon"][None, :]).argmin(0)
        REF["ii"], REF["jj"] = ii, jj
        a = np.empty((len(ii), days.size), "int16")
        for k0 in range(0, days.size, 61):                         # read whole slabs: every chunk is decoded
            slab = np.asarray(v[k0:k0 + 61])
            if slab.dtype.kind == "u" and slab.size and int(slab.max()) > 32767:
                raise E.DataIntegrityError(f"{path}: value {int(slab.max())} does not fit int16")
            a[:, k0:k0 + slab.shape[0]] = slab[:, ii, jj].astype("int16").T
        g = {k: ds.getncattr(k) for k in ds.ncattrs()}
    st = np.zeros(days.size, "int8")
    for key, code in (("last_permanent_slice", 1), ("last_provisional_slice", 2)):
        try:
            st[int(str(g[key]).strip()):] = code
        except (KeyError, ValueError):
            pass
    return a, st, int(days[0]), int(days[-1])


for y in years:
    key = f"y{y}"
    if pieces.done(key) and y != years[-1]:
        continue                                                  # past years are final
    path, ver = fetch(y)                                          # the current year is re-issued daily: re-check it
    if pieces.done(key) and pieces.index[key]["meta"].get("version") == list(ver):
        os.remove(path)
        continue
    a, st, d0, d1 = read(path)
    pieces.save(key, dict(pet=a, status=st), dict(first=d0, last=d1, version=list(ver)))
    os.remove(path)
    log.info("%d: days %s..%s saved", y, EPOCH + timedelta(d0), EPOCH + timedelta(d1))

if "ii" not in REF:                                               # resumed with every year done: read the grid once
    read(fetch(years[0])[0])
first = pieces.index[f"y{years[0]}"]["meta"]["first"]
last = pieces.index[f"y{years[-1]}"]["meta"]["last"]
n = last - first + 1
attrs = {k: (v.item() if isinstance(v, np.generic) else v) for k, v in REF["attrs"].items() if k != "_FillValue"}
fill = REF["attrs"].get("_FillValue")
placements = []
for y in years:
    m = pieces.index[f"y{y}"]["meta"]
    placements.append((f"y{y}", {"pet": (slice(None), slice(m["first"] - first, m["last"] - first + 1)),
                                 "status": (slice(m["first"] - first, m["last"] - first + 1),)}))
coords = dict(ptx.well_coords(w),
              time=(("time",), np.arange(first, last + 1, dtype="int32"),
                    dict(units="days since 1900-01-01 00:00:00", calendar="standard", long_name="gridMET day")),
              cell_lat=(("well",), REF["lat"][REF["ii"]], dict(units="degrees_north", long_name="gridMET cell centre")),
              cell_lon=(("well",), REF["lon"][REF["jj"]], dict(units="degrees_east", long_name="gridMET cell centre")))
ptx.write_nc(os.path.join(ptx.OUT, "gridmet_pet_daily_wells.nc"), dict(well=len(w["lat"]), time=n), coords,
             {"pet": dict(dims=("well", "time"), dtype="int16", fill=None if fill is None else np.int16(fill),
                          chunks=(64, 3653), attrs=dict(attrs, comment="the lab's packed integers; decode with "
                                                                       "scale_factor/add_offset")),
              "status": dict(dims=("time",), dtype="int8", fill=None,
                             attrs=dict(flag_values=np.array([0, 1, 2], "i1"),
                                        flag_meanings="permanent provisional early"))},
             placements, pieces,
             dict(title="gridMET daily grass reference ET (ETo) at the study wells",
                  source=f"{BASE}{PREFIX}_<year>.nc (Climatology Lab)",
                  references="Abatzoglou 2013, doi:10.1002/joc.3413"))
