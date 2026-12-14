# %% [markdown]
# # gridMET daily (reference ET and more), CONUS, 1979 – present → one zarr store on Google Drive
#
# The Climatology Lab's own yearly files on their native 1/24° grid (585 × 1386), whole record. Default
# variables are `pet` (grass reference ET, ETo) and `etr` (alfalfa reference ET); add any other prefix the lab
# publishes (`pr`, `tmmx`, `vpd`, …) to `VARS`, or set `VARS = None` for all of them.
#
# Values are the lab's packed integers, unchanged: the lab stores unsigned 16-bit values that never exceed 32767
# (its fill value); they are stored as signed 16-bit (same bits; a larger value stops the run instead of being
# reinterpreted), with the lab's `scale_factor`, `add_offset` and `_FillValue`, so xarray decodes them.
# `<var>_status` gives each day's status from the lab's file attributes: 0 permanent, 1 provisional, 2 early.
#
# **Fail-safes.** Downloads are size-checked against the server and must start like a NetCDF/HDF5 file; every
# file is checked for the expected dims, grid, time units and day axis. Blocks of 61 days are copied to Drive
# and verified before they enter the ledger (CRC32 of the data); the audit re-reads blocks from Drive. Re-running
# resumes, extends the record to the lab's newest day, and rewrites blocks whose provisional days the lab has
# re-issued since (checked by the files' ETag / Last-Modified).

# %%
# CELL 1: install
!pip -q install "zarr>=3.1" netCDF4 requests 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS
import os, sys, shutil
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

TEST_MODE    = True
VARS         = ["pet", "etr"]   # lab file prefixes; None -> every daily variable the lab publishes
YEAR_START   = None             # None -> the lab's first year (1979)
BLOCK_DAYS   = 61               # days per shard (the lab's own files use 61-day chunks)
N_THREADS    = 4                # yearly files downloaded at a time
REFRESH      = True             # rewrite blocks whose provisional/early days the lab has re-issued
REBUILD      = False
AUDIT_SAMPLE = 40
FULL_AUDIT   = False
MIN_FREE_GB  = 20.0

BASE_URL   = "https://www.northwestknowledge.net/metdata/data/"
DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/gridmet_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine, names
shutil.copy(f"{CODE_DIR}/conus_zarr_engine.py", "/content/conus_zarr_engine.py")
sys.path.insert(0, "/content")
import importlib
import conus_zarr_engine as E
importlib.reload(E)
log = E.setup_logging("gridmet")

STORE = "gridMET_daily_CONUS.zarr"
run   = E.Run("gridMET_daily", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)

# %%
# CELL 4: the lab's files - listing, verified downloads, checked reads
import re, time, threading
from datetime import date, timedelta
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import netCDF4 as nc4

EPOCH  = date(1900, 1, 1)                      # the lab's own time axis: days since 1900-01-01
MAGIC  = [b"\x89HDF", b"CDF\x01", b"CDF\x02", b"CDF\x05"]
STATUS = {"permanent": 0, "provisional": 1, "early": 2, "not_stated": 3}


def list_source():
    """{prefix: {year: file name}} for the lab's yearly daily files."""
    for attempt in range(1, 6):
        try:
            r = run.http.get(BASE_URL, timeout=(30, 180))
            r.raise_for_status()
            names = sorted(set(re.findall(r'href="([^"/?]+_\d{4}\.nc)"', r.text)))
            if names:
                break
        except Exception as e:                               # noqa: BLE001
            log.warning("listing attempt %d: %s", attempt, e)
        time.sleep(10 * attempt)
    else:
        raise E.PipelineStop(f"Cannot read the lab's file listing at {BASE_URL}. Nothing is lost - run again later.")
    out = {}
    for n in names:
        m = re.fullmatch(r"(.+)_(\d{4})\.nc", n)
        out.setdefault(m.group(1), {})[int(m.group(2))] = n
    return {p: ys for p, ys in out.items() if len(ys) >= 2}   # one-off products are not daily series


def head(name):
    for attempt in range(1, 6):
        try:
            r = run.http.head(BASE_URL + name, allow_redirects=True, timeout=(30, 60))
            r.raise_for_status()
            return dict(size=int(r.headers["Content-Length"]), etag=r.headers.get("ETag", ""),
                        last_modified=r.headers.get("Last-Modified", ""))
        except Exception as e:                               # noqa: BLE001
            last = e
            time.sleep(5 * attempt)
    raise E.PipelineStop(f"Cannot query {name} ({last}). Nothing is lost - run again later.")


_fetch_lock = threading.Lock()
_file_locks = {}
VERSIONS = {}                                  # file name -> (etag, last_modified) of the copy that was read


def fetch(name, revalidate=False):
    """The file in scratch, complete and current (skips redundant HEADs for files already fetched this session)."""
    with _fetch_lock:
        fl = _file_locks.setdefault(name, threading.Lock())
    with fl:
        path = os.path.join(run.raw, name)
        if os.path.exists(path) and name in VERSIONS and not revalidate:
            return path
        info = head(name)
        if os.path.exists(path) and VERSIONS.get(name) != (info["etag"], info["last_modified"]):
            os.remove(path)                                        # the lab rewrote the file since we fetched it
        run.download(BASE_URL + name, path, expect_size=info["size"], magic=MAGIC)
        VERSIONS[name] = (info["etag"], info["last_modified"])
        return path


GRID = {}


def check_and_attrs(path, prefix):
    """Open a lab file, prove it has the expected structure, return (variable name, day axis, var attrs, status)."""
    with nc4.Dataset(path) as ds:
        ds.set_auto_maskandscale(False)
        for d in ("day", "lat", "lon"):
            if d not in ds.dimensions:
                raise E.DataIntegrityError(f"{os.path.basename(path)}: dimension '{d}' is missing")
        lat, lon = np.asarray(ds["lat"][:], "f8"), np.asarray(ds["lon"][:], "f8")
        if GRID and not (np.array_equal(lat, GRID["lat"]) and np.array_equal(lon, GRID["lon"])):
            raise E.DataIntegrityError(f"{os.path.basename(path)}: grid differs from the reference file")
        days = np.asarray(ds["day"][:], "f8")
        tu = str(getattr(ds["day"], "units", "")).replace("T", " ").strip()
        if tu not in ("days since 1900-01-01 00:00:00", "days since 1900-01-01"):
            raise E.DataIntegrityError(f"{os.path.basename(path)}: time units {tu!r}")
        if days.size == 0 or np.any(np.diff(days) != 1) or np.any(days != np.round(days)):
            raise E.DataIntegrityError(f"{os.path.basename(path)}: day axis is not consecutive whole days")
        names = [k for k, v in ds.variables.items() if v.dimensions == ("day", "lat", "lon")]
        if len(names) != 1:
            raise E.DataIntegrityError(f"{os.path.basename(path)}: expected one (day, lat, lon) variable, got {names}")
        v = ds[names[0]]
        if v.dtype.kind not in "iu" or v.dtype.itemsize != 2:
            raise E.DataIntegrityError(f"{os.path.basename(path)}: expected packed 16-bit integers, got {v.dtype}")
        attrs = {k: (v.getncattr(k).item() if isinstance(v.getncattr(k), np.generic) else v.getncattr(k))
                 for k in v.ncattrs()}
        g = {k: ds.getncattr(k) for k in ds.ncattrs()}
        st = np.full(days.size, STATUS["permanent"], "i1")

        def num(k):
            try:
                return int(str(g[k]).strip())
            except (KeyError, ValueError):
                return None

        perm, prov = num("last_permanent_slice"), num("last_provisional_slice")
        if perm is not None:
            st[max(0, perm):] = STATUS["provisional"]
        if prov is not None:
            st[max(0, prov):] = STATUS["early"]
        return names[0], days.astype("i8"), attrs, st, lat, lon


def read_days(path, prefix, i0, i1):
    """Rows i0:i1 of the file's variable, the lab's integers unchanged, as int16."""
    with nc4.Dataset(path) as ds:
        ds.set_auto_maskandscale(False)
        name = [k for k, v in ds.variables.items() if v.dimensions == ("day", "lat", "lon")][0]
        a = np.asarray(ds[name][i0:i1])
    if a.dtype.kind == "u" and a.size and int(a.max()) > 32767:
        raise E.DataIntegrityError(f"{os.path.basename(path)}: value {int(a.max())} does not fit int16")
    return a.astype("int16", copy=False)

# %%
# CELL 5: schema from the lab's files
source = list_source()
prefixes = sorted(source) if VARS is None else VARS
missing = [p for p in prefixes if p not in source]
if missing:
    raise E.DataIntegrityError(f"The lab does not publish {missing}; it publishes {sorted(source)}")
y0 = YEAR_START or max(min(source[p]) for p in prefixes)
y1 = min(max(source[p]) for p in prefixes)
log.info("Variables %s, years %d-%d", prefixes, y0, y1)

VAR_ATTRS = {}
with ThreadPoolExecutor(N_THREADS) as ex:
    first = dict(zip(prefixes, ex.map(lambda p: fetch(source[p][y0]), prefixes)))
    last = dict(zip(prefixes, ex.map(lambda p: fetch(source[p][y1]), prefixes)))
first_days = []
for p in prefixes:
    name, days, attrs, _, lat, lon = check_and_attrs(first[p], p)
    GRID.setdefault("lat", lat)
    GRID.setdefault("lon", lon)
    VAR_ATTRS[p] = dict(attrs, source_variable=name)
    first_days.append(int(days[0]))
d_first = max(first_days)                                                 # oldest day every variable has
d_last = min(int(check_and_attrs(last[p], p)[1][-1]) for p in prefixes)   # newest day every variable has
n_days = d_last - d_first + 1
log.info("Record: %s to %s (%d days), grid %d x %d", EPOCH + timedelta(d_first), EPOCH + timedelta(d_last),
         n_days, len(GRID["lat"]), len(GRID["lon"]))


def locate(day_number):
    """(year, row in that year's file) of a lab day number."""
    d = EPOCH + timedelta(days=int(day_number))
    return d.year, (d - date(d.year, 1, 1)).days


def load_block(block, need):
    s = block.sl("time")
    nums = np.arange(d_first + s.start, d_first + s.stop)
    years = sorted({locate(n)[0] for n in nums})
    for old in os.listdir(run.raw):                         # files of years before this block are done
        m = re.fullmatch(r".+_(\d{4})\.nc", old)
        if m and int(m.group(1)) < years[0] - 1:
            os.remove(os.path.join(run.raw, old))
    arrays, meta = {}, {"files": {}}
    for v in need:
        p = v[:-len("_status")] if v.endswith("_status") else v
        if v.endswith("_status") and p in need:
            continue                                         # filled together with its variable below
        data = np.empty((len(nums), len(GRID["lat"]), len(GRID["lon"])), "int16")
        st = np.empty(len(nums), "i1")
        for y in years:
            path = fetch(source[p][y])
            _, fdays, _, fst, _, _ = check_and_attrs(path, p)
            sel = np.where((nums >= fdays[0]) & (nums <= fdays[-1]))[0]
            if sel.size == 0:
                raise E.DataIntegrityError(f"{source[p][y]} holds none of the days of block {block.key}")
            i0 = int(nums[sel[0]] - fdays[0])
            data[sel] = read_days(path, p, i0, i0 + sel.size)
            st[sel] = fst[i0:i0 + sel.size]
            meta["files"][source[p][y]] = VERSIONS[source[p][y]]
        if p in need:
            arrays[p] = data
        if f"{p}_status" in need:
            arrays[f"{p}_status"] = st
    meta["status"] = {v: arrays[v].tolist() for v in arrays if v.endswith("_status")}
    return arrays, meta

# %%
# CELL 6: build or resume the store, refresh re-issued blocks, write
coords = {
    "time": (("time",), np.arange(d_first, d_last + 1, dtype="int32"),
             dict(units="days since 1900-01-01 00:00:00", calendar="standard", standard_name="time", axis="T",
                  long_name="gridMET day (the lab's own day numbers)")),
    "lat": (("lat",), GRID["lat"], dict(units="degrees_north", standard_name="latitude", axis="Y")),
    "lon": (("lon",), GRID["lon"], dict(units="degrees_east", standard_name="longitude", axis="X")),
}
variables = {}
for p in prefixes:
    a = dict(VAR_ATTRS[p])
    fill = a.pop("_FillValue", None)
    if fill is not None and not (-32768 <= int(fill) <= 32767):
        raise E.DataIntegrityError(f"{p}: fill value {fill} does not fit int16")
    variables[p] = E.Var(("time", "lat", "lon"), "int16", None if fill is None else np.int16(fill),
                         shards=(BLOCK_DAYS, len(GRID["lat"]), len(GRID["lon"])), chunks=(BLOCK_DAYS, 256, 256),
                         attrs=a)
    variables[f"{p}_status"] = E.Var(("time",), "int8", np.int8(3), shards=(BLOCK_DAYS,), chunks=(BLOCK_DAYS,),
                                     attrs=dict(long_name=f"status of each day of {p} in the lab's file when stored",
                                                flag_values=[0, 1, 2, 3],
                                                flag_meanings="permanent provisional early not_stated"))
root_attrs = dict(
    title="gridMET daily surface meteorology, conterminous US, the lab's native 1/24 degree grid",
    source=f"{BASE_URL}<var>_<year>.nc (Climatology Lab direct downloads)",
    institution="Climatology Lab, University of California Merced (producer); stored by the MSU GWR project",
    references="Abatzoglou 2013, Int. J. Climatol. 33, 121-131, doi:10.1002/joc.3413 ; https://www.climatologylab.org/gridmet.html",
    crs="EPSG:4326 (WGS84 geographic; cell centres)",
    comment="Packed integers as the lab stores them (uint16 <= 32767 kept as int16, same bits); decode with "
            "scale_factor/add_offset. <var>_status: 0 permanent, 1 provisional, 2 early.",
    Conventions="CF-1.10",
)
store = E.ZarrStore(run, STORE)
store.define(coords, variables, root_attrs, rebuild=REBUILD)

if REFRESH:
    stale, head_cache = [], {}
    for b in store.blocks([prefixes[0]]):
        for p in prefixes:
            rec = store.record(p, b)
            if not rec or not any(any(x) for x in (rec.get("meta") or {}).get("status", {}).values()):
                continue                                     # all days permanent: never changes
            for fname, ver in (rec["meta"].get("files") or {}).items():
                if fname not in head_cache:
                    head_cache[fname] = head(fname)
                h = head_cache[fname]
                if tuple(ver) != (h["etag"], h["last_modified"]):
                    stale += [store.vkey(p, b), store.vkey(f"{p}_status", b)]
                    break
    store.invalidate(stale, "the lab re-issued provisional/early days of these blocks")

names = [x for p in prefixes for x in (p, f"{p}_status")]
store.run_phase(names, load_block, select="test" if TEST_MODE else None)

# %%
# CELL 7: audit, completeness, status
problems = store.audit([names], sample=AUDIT_SAMPLE, full=FULL_AUDIT)
newest = list_source()
if any(max(newest[p]) > y1 for p in prefixes):
    problems.append("the lab has a newer year; run the notebook again")
store.set_attrs(processing_status="complete" if not problems else "partial",
                time_coverage_start=str(EPOCH + timedelta(d_first)), time_coverage_end=str(EPOCH + timedelta(d_last)),
                audit_problems="; ".join(problems))
run.event("finished", problems=problems, totals=run.totals)
print("STATUS:", "complete" if not problems else "partial", *problems, sep="\n  ")

import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/{STORE}", consolidated=False))
