"""SMAP L3 soil moisture at the study wells (the 9 km EASE-Grid 2.0 cell containing each well), daily from
2015-03-31 to NASA's newest day, values and fill as NASA stores them.

    python 05_smap_l3.py l3e        -> smap_l3e_spl3smp_e_daily_wells.nc   (SPL3SMP_E v006, the plan's primary product)
    python 05_smap_l3.py smapsmos   -> smap_smos_l3_nsidc0800_daily_wells.nc (NSIDC-0800 v2, the Stage 2 repeat)

Plan-scope layers only: soil moisture, retrieval quality flag, surface flag (SPL3SMP_E; it marks frozen ground and
snow, which the plan removes) and the overpass time (seconds since 2000-01-01 12:00 UTC), AM and PM. Each granule's
CONUS window is streamed with earthaccess (the saved Earthdata login in _netrc); if that fails the granule is
downloaded, read and deleted. A day NASA has no granule for is fill and granule_present = 0.
"""
import contextlib
import os
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import h5py
import numpy as np
import pyproj

import ptx
from ptx import E

sys.path.insert(0, r"H:\MSU_GWR\colab_conus")
import conus_ease2 as G                                            # noqa: E402

PRODUCTS = {
    "l3e": dict(short="SPL3SMP_E", ver="006", out="smap_l3e_spl3smp_e_daily_wells.nc", layers={
        "sm_am": "Soil_Moisture_Retrieval_Data_AM/soil_moisture_dca",
        "qual_am": "Soil_Moisture_Retrieval_Data_AM/retrieval_qual_flag_dca",
        "surf_am": "Soil_Moisture_Retrieval_Data_AM/surface_flag",
        "time_am": "Soil_Moisture_Retrieval_Data_AM/tb_time_seconds",
        "sm_pm": "Soil_Moisture_Retrieval_Data_PM/soil_moisture_dca_pm",
        "qual_pm": "Soil_Moisture_Retrieval_Data_PM/retrieval_qual_flag_dca_pm",
        "surf_pm": "Soil_Moisture_Retrieval_Data_PM/surface_flag_pm",
        "time_pm": "Soil_Moisture_Retrieval_Data_PM/tb_time_seconds_pm"}),
    "smapsmos": dict(short="NSIDC-0800", ver="2", out="smap_smos_l3_nsidc0800_daily_wells.nc", layers={
        f"{src.lower()}_{k}_{p}": f"{src}_Based/Soil_Moisture_Retrieval_Data_{p.upper()}/{lay}_{p}"
        for src in ("SMAP", "SMOS") for p in ("am", "pm")
        for k, lay in (("sm", "soil_moisture"), ("qual", "retrieval_qual_flag"), ("time", "tb_time_seconds"))}),
}
P = PRODUCTS[sys.argv[1]]
log, run, pieces = ptx.start(f"smap_{sys.argv[1]}", min_free_gb=5)
BLOCK, THREADS = 32, 8
import earthaccess                                                  # noqa: E402
if not earthaccess.login(strategy="netrc").authenticated:
    raise E.PipelineStop("Earthdata login from _netrc failed")

# ---- the wells' cells on the 9 km grid --------------------------------------------------------------------------
w = ptx.wells()
x, y = pyproj.Transformer.from_crs(4326, 6933, always_xy=True).transform(w["lon"], w["lat"])
col = np.floor((np.asarray(x) - G.X0) / G.CELL).astype(int)
row = np.floor((G.Y0 - np.asarray(y)) / G.CELL).astype(int)
R0, R1, C0, C1 = row.min(), row.max() + 1, col.min(), col.max() + 1
WIN = dict(rows=slice(R0, R1), cols=slice(C0, C1))
ri, ci = row - R0, col - C0
prod = G.Product(P["short"], P["ver"], datetime(2015, 3, 31), timedelta(days=1), "days since 2015-03-31 00:00:00",
                 "UTC day of the granule", P["layers"])
INFO = {}


def read_granule(g):
    """{output name: values at the wells} from one granule: stream the window, else download the file."""
    last = None
    for mode in ("stream", "stream", "download"):
        td = None
        try:
            if mode == "stream":
                f = earthaccess.open([g], show_progress=False)[0]
                ctx = contextlib.closing(f)
            else:
                td = tempfile.mkdtemp(prefix="smap_dl_", dir=run.raw)
                f = str(earthaccess.download([prod.h5_url(g)], local_path=td, threads=1, show_progress=False)[0])
                ctx = contextlib.nullcontext()
            with ctx, h5py.File(f, "r", rdcc_nbytes=16 << 20) as h:
                out = {}
                for name, path in P["layers"].items():
                    d = h[path]
                    if d.shape != (G.NROWS, G.NCOLS):
                        raise E.DataIntegrityError(f"{path}: shape {d.shape}")
                    if name not in INFO:
                        dt, fill, attrs = G.layer_info(h, path)
                        if "qual" in name and dt.kind in "iu" and dt.itemsize == 2:
                            # NSIDC-0800 stores these flags as int16 in older granules and uint16 in newer ones,
                            # with fill 65534 and flag_masks 1, 2, 4 in both: one uint16 bit field, kept as uint16
                            dt = np.dtype("uint16")
                            attrs = dict(attrs, comment="stored as uint16; granules that type the layer int16 hold "
                                                        "the same bits and are reinterpreted, not converted")
                        INFO[name] = (dt, fill, attrs)
                    a = np.asarray(d[WIN["rows"], WIN["cols"]])
                    a = np.asarray(a, dtype=a.dtype.newbyteorder("="))
                    want = INFO[name][0]
                    if a.dtype != want:
                        if "qual" in name and a.dtype.kind in "iu" and a.dtype.itemsize == want.itemsize:
                            a = a.view(want)                  # same 16 bits; int16 -2 is the declared fill 65534
                        else:
                            raise E.DataIntegrityError(f"{path}: dtype {a.dtype}, expected {want}")
                    out[name] = a[ri, ci].astype(INFO[name][0], copy=False)
                return out
        except E.DataIntegrityError:
            raise
        except Exception as e:                                       # noqa: BLE001
            last = e
            time.sleep(10)
        finally:
            if td and os.path.exists(td):
                shutil.rmtree(td, ignore_errors=True)
    raise E.PipelineStop(f"{g['umm']['GranuleUR']} unreadable by stream and download ({last}); run again to resume")


last_i = prod.latest_index()
n = last_i + 1
keys = [(f"d{k:04d}", k * BLOCK, min(n, (k + 1) * BLOCK)) for k in range((n + BLOCK - 1) // BLOCK)]
log.info("%s v%s: %d wells, %d days (2015-03-31 to %s), %d pieces, %d done", P["short"], P["ver"], len(row), n,
         prod.t0 + last_i * prod.step, len(keys), sum(pieces.done(k) for k, _, _ in keys))
for key, i0, i1 in keys:
    if pieces.done(key):
        continue
    chosen = prod.pick(prod.search(prod.t0 + i0 * prod.step, prod.t0 + i1 * prod.step - timedelta(seconds=1)), i0, i1)
    with ThreadPoolExecutor(THREADS) as ex:
        got = dict(zip(sorted(chosen), ex.map(lambda i: read_granule(chosen[i]), sorted(chosen))))
    if not INFO:
        raise E.PipelineStop(f"no granule in days {i0}..{i1} and layer attributes unknown yet; start from a later day")
    arrays = {}
    for name in P["layers"]:
        dt, fill, _ = INFO[name]
        a = np.full((len(row), i1 - i0), 0 if fill is None else fill, dt)
        for i, vals in got.items():
            a[:, i - i0] = vals[name]
        arrays[name] = a
    arrays["granule_present"] = np.array([1 if i in got else 0 for i in range(i0, i1)], "int8")
    pieces.save(key, arrays, dict(granules={str(i): chosen[i]["umm"]["GranuleUR"] for i in sorted(chosen)},
                                  info={k: [str(v[0]), v[1]] for k, v in INFO.items()}))
    log.info("piece %s: %d of %d days have a granule", key, len(got), i1 - i0)

if not INFO:                                                          # resumed with every piece done
    INFO = {k: (np.dtype(v[0]), v[1], None) for k, v in pieces.index[keys[-1][0]]["meta"]["info"].items()}
    with h5py.File(earthaccess.open([prod.pick(prod.search(prod.t0 + last_i * prod.step, prod.t0 + n * prod.step -
                   timedelta(seconds=1)), last_i, n)[last_i]], show_progress=False)[0], "r") as h:
        INFO = {k: G.layer_info(h, p) for k, p in P["layers"].items()}
variables = {name: dict(dims=("well", "time"), dtype=INFO[name][0].str,
                        fill=None if INFO[name][1] is None else INFO[name][0].type(INFO[name][1]),
                        chunks=(256, 366), attrs={k: v for k, v in INFO[name][2].items()
                                                  if isinstance(v, (str, int, float, list))})
             for name in P["layers"]}
variables["granule_present"] = dict(dims=("time",), dtype="int8", fill=None,
                                    attrs=dict(long_name="1 = NASA has a granule for the day, 0 = none (values are fill)"))
placements = [(k, {v: ((slice(None), slice(i0, i1)) if v != "granule_present" else (slice(i0, i1),))
                   for v in variables}) for k, i0, i1 in keys]
coords = dict(ptx.well_coords(w),
              time=(("time",), np.arange(n, dtype="int32"), dict(units="days since 2015-03-31 00:00:00",
                                                                calendar="standard", long_name="UTC day of the granule")),
              ease2_row=(("well",), row.astype("int32"), dict(long_name="row of the well's cell, EASE-Grid 2.0 global 9 km")),
              ease2_col=(("well",), col.astype("int32"), dict(long_name="column of the well's cell")))
ptx.write_nc(os.path.join(ptx.OUT, P["out"]), dict(well=len(row), time=n), coords, variables, placements, pieces,
             dict(title=f"{P['short']} v{P['ver']} soil moisture at the study wells (9 km cell containing each well)",
                  source=f"NASA NSIDC DAAC {P['short']} version {P['ver']}, read with earthaccess",
                  comment="Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC "
                          "(J2000); SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag "
                          "bits mark frozen ground, snow/ice, water and other conditions."))
