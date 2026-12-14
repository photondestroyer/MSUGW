# %% [markdown]
# # SMAP soil moisture at the study wells (L3E, SMAP/SMOS or L4) → one NetCDF on Drive
#
# Set `PRODUCT`, then Run all; run once per product. Each writes the plan-scope layers in the 9 km EASE-Grid 2.0 cell
# containing each study well (the 485 RpSy wells and the Stage 4 USGS wells listed in `wells.nc`), every step from
# 2015-03-31 to NASA's newest, values and fill as NASA stores them:
#
# * `"l3e"` — SPL3SMP_E v006, daily: DCA soil moisture, retrieval quality flag, surface flag (frozen ground, snow),
#   overpass time; AM and PM (the plan's primary product) → `smap_l3e_spl3smp_e_daily_wells.nc`
# * `"smapsmos"` — NSIDC-0800 v2, daily: SMAP- and SMOS-based soil moisture, quality flag, overpass time, AM and PM
#   (the Stage 2 repeat) → `smap_smos_l3_nsidc0800_daily_wells.nc`
# * `"l4"` — SPL4SMGP v008, 3-hourly: root-zone soil moisture (the optional model comparison); time = centre of the
#   3-hour window → `smap_l4_spl4smgp_3hourly_wells.nc`
#
# Overpass times are seconds since 2000-01-01 12:00 UTC. NSIDC-0800 types its quality flags int16 in older granules
# and uint16 in newer ones (same bits, fill 65534): they are stored as uint16, reinterpreted, never converted.
#
# **Inputs.** `MyDrive/MSUGWR/plan_scope_nc/wells.nc` and `conus_ease2.py` / `conus_zarr_engine.py` in
# `MyDrive/MSUGWR/colab_conus/`. **Earthdata login:** Colab secrets `EARTHDATA_USERNAME` / `EARTHDATA_PASSWORD`.
#
# **Fail-safes & performance.**
# * Cloud OPeNDAP (`l3e` and pre-mid-2024 `l4`) runs in one persistent `ThreadPoolExecutor` (reusing warm TLS/Earthdata
#   sessions across every piece, minimal RAM, zero fork/spawn overhead).
# * HDF5 reads (`smapsmos` and OPeNDAP fallbacks) run in clean `spawn` workers (no `fsspec` fork error) with
#   `max_tasks_per_child=32`, HDF5 chunk cache disabled (`rdcc_nbytes=0`), explicit `BlockCache` LRU clearing on close
#   (fixes `fsspec`'s 128 MB/granule reference-cycle leak), and `malloc_trim(0)` so RAM and speed stay completely flat.
# * For `smapsmos` (`READ_MODE = "auto"`), Cell 4 benchmarks 1-GET streaming download vs 1 MB range streaming on one
#   granule, verifies they match bit-for-bit, and automatically uses the faster path for the whole run.
# * Every piece records size, MD5, well fingerprint, step bounds and per-array CRC32; Drive uploads pipeline with the
#   next piece; Cell 6 assembles and verifies the NetCDF chunk-aligned on local SSD before `verified_copy` to Drive.

# %%
# CELL 1: install
!pip -q install "zarr>=3.1" earthaccess h5py pyproj netCDF4 requests 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS
import os, sys, shutil
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

PRODUCT     = "l4"             # "l3e", "smapsmos" or "l4"
TEST_MODE   = True             # True -> first two pieces and the last one, file name ends in _TEST
READ_MODE   = "auto"           # "auto" (product default; benchmarks stream vs 1-GET download for smapsmos), "stream", or "download"
VERIFY_EXISTING = True         # True -> verify CRC32, shape, dtype & finiteness of already-saved Drive pieces before resuming
N_PROCS     = 16               # max concurrent granules (capped automatically by CPU/RAM for HDF5 spawn workers)
GB_PER_PROC = 0.5              # RAM budget per spawned HDF5 worker (2 GB kept for the kernel)

from datetime import datetime, timedelta
_AM, _PM = "Soil_Moisture_Retrieval_Data_AM/", "Soil_Moisture_Retrieval_Data_PM/"
PRODUCTS = {
    "l3e": dict(short="SPL3SMP_E", ver="006", t0=datetime(2015, 3, 31), step=timedelta(days=1), offset=timedelta(0),
                units="days since 2015-03-31 00:00:00", time_name="UTC day of the granule", steps=32,
                first="opendap", out="smap_l3e_spl3smp_e_daily_wells", layers={           # OPeNDAP: 1.2 MB, not 673
                    "sm_am": _AM + "soil_moisture_dca", "qual_am": _AM + "retrieval_qual_flag_dca",
                    "surf_am": _AM + "surface_flag", "time_am": _AM + "tb_time_seconds",
                    "sm_pm": _PM + "soil_moisture_dca_pm", "qual_pm": _PM + "retrieval_qual_flag_dca_pm",
                    "surf_pm": _PM + "surface_flag_pm", "time_pm": _PM + "tb_time_seconds_pm"}),
    "smapsmos": dict(short="NSIDC-0800", ver="2", t0=datetime(2015, 3, 31), step=timedelta(days=1), offset=timedelta(0),
                     units="days since 2015-03-31 00:00:00", time_name="UTC day of the granule", steps=32,
                     first="stream", out="smap_smos_l3_nsidc0800_daily_wells", layers={   # no OPeNDAP for this one
                         f"{s.lower()}_{k}_{p}": f"{s}_Based/Soil_Moisture_Retrieval_Data_{p.upper()}/{lay}_{p}"
                         for s in ("SMAP", "SMOS") for p in ("am", "pm")
                         for k, lay in (("sm", "soil_moisture"), ("qual", "retrieval_qual_flag"), ("time", "tb_time_seconds"))}),
    "l4": dict(short="SPL4SMGP", ver="008", t0=datetime(2015, 3, 31, 1, 30), step=timedelta(hours=3),
               offset=timedelta(hours=1, minutes=30), units="minutes since 2015-03-31 01:30:00",
               time_name="centre of the 3-hour window (UTC)", steps=64, first="opendap",    # 317 kB, not 151 MB
               out="smap_l4_spl4smgp_3hourly_wells",
               layers={"sm_rootzone": "Geophysical_Data/sm_rootzone"}),   # add "sm_surface": "Geophysical_Data/sm_surface"
}
P = dict(PRODUCTS[PRODUCT])
if READ_MODE in ("stream", "download"):
    P["first"] = READ_MODE
LAYERS, STEPS = P["layers"], P["steps"]

DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/plan_scope_nc"
WORK       = f"{DRIVE_ROOT}/plan_scope_work/smap_{PRODUCT}" + ("_test" if TEST_MODE else "")   # pieces + ledger
SCRATCH    = f"/content/smap_{PRODUCT}_wells_scratch"

# %%
# CELL 3: helpers
for f in ("conus_zarr_engine.py", "conus_ease2.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
if "/content" not in sys.path:
    sys.path.insert(0, "/content")
import contextlib, gc, importlib, json, random, tempfile, threading, time, zipfile, zlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, TimeoutError as FuturesTimeout, as_completed
from concurrent.futures.process import BrokenProcessPool
import psutil
from datetime import datetime, timedelta
import numpy as np, h5py, pyproj, netCDF4 as nc4, earthaccess, requests
import conus_zarr_engine as E, conus_ease2 as G
importlib.reload(E); importlib.reload(G)
log = E.setup_logging(f"smap_{PRODUCT}_wells")
if os.path.exists(SCRATCH):
    shutil.rmtree(SCRATCH, ignore_errors=True)
for d in (OUT_DIR, WORK, SCRATCH, f"{WORK}/pieces"):
    os.makedirs(d, exist_ok=True)
LEDGER = f"{WORK}/ledger.jsonl"
_LEDGER_LOCK = threading.Lock()


def crc32(a):
    return zlib.crc32(np.ascontiguousarray(a).view(np.uint8).reshape(-1))


def ledger():
    out = {}
    if os.path.exists(LEDGER):
        with open(LEDGER) as f:
            for line in f:
                try:
                    e = json.loads(line)
                    out[e["key"]] = e
                except (ValueError, KeyError):
                    pass
    return out


def save_piece(key, arrays, meta):
    p = f"{WORK}/pieces/{key}.npz"
    local = f"{SCRATCH}/{key}_{os.getpid()}.npz"
    try:
        with open(local, "wb") as f:
            np.savez_compressed(f, **arrays)
            f.flush()
            os.fsync(f.fileno())
        size, md5 = run.verified_copy(local, p)           # temp name on Drive, re-read, size + MD5, then rename
    finally:
        if os.path.exists(local):
            os.remove(local)
    e = dict(key=key, size=size, md5=md5, crc={k: crc32(v) for k, v in arrays.items()}, meta=meta, t=E.iso())
    with _LEDGER_LOCK, open(LEDGER, "a") as f:
        f.write(json.dumps(e) + "\n")
        f.flush()
        os.fsync(f.fileno())


def load_piece(key, led):
    p = f"{WORK}/pieces/{key}.npz"
    entry = led[key]
    last = None
    for attempt in range(1, 4):
        try:
            if os.path.getsize(p) != entry["size"]:
                raise E.DataIntegrityError(f"piece {key} size differs from ledger on Drive - delete {p} and run again")
            with np.load(p) as z:
                a = {k: z[k] for k in z.files}
            break
        except E.DataIntegrityError:
            raise
        except (OSError, ValueError, zipfile.BadZipFile, zlib.error) as e:
            last = e
            if attempt == 3:
                raise E.DataIntegrityError(f"piece {key} unreadable on Drive ({last}) - delete {p} and run again") from e
            time.sleep(2 * attempt)
    for k, want_crc in entry["crc"].items():
        if k not in a:
            raise E.DataIntegrityError(f"piece {key}/{k} missing on Drive - delete {p} and run again")
        if crc32(a[k]) != want_crc:
            raise E.DataIntegrityError(f"piece {key}/{k} is damaged on Drive - delete {p} and run again")
    return a


run = E.Run(f"smap_{PRODUCT}_wells", WORK, SCRATCH, min_free_gb=5)
G.login()

# %%
# CELL 4: the wells' cells, OPeNDAP thread reader & leak-free spawn HDF5 worker pool
with nc4.Dataset(f"{OUT_DIR}/wells.nc") as ds:
    W = {k: np.asarray(ds[k][:]) for k in ("site_no", "lat", "lon")}
if not (np.isfinite(W["lat"]).all() and np.isfinite(W["lon"]).all()):
    raise E.DataIntegrityError("wells.nc contains non-finite lat/lon values")
WELLS_CRC = zlib.crc32(
    "|".join(str(s) for s in W["site_no"]).encode("utf-8")
    + np.ascontiguousarray(W["lat"], "float64").tobytes()
    + np.ascontiguousarray(W["lon"], "float64").tobytes()
)
x, y = pyproj.Transformer.from_crs(4326, 6933, always_xy=True).transform(W["lon"], W["lat"])
col = np.floor((np.asarray(x) - G.X0) / G.CELL).astype(int)
row = np.floor((G.Y0 - np.asarray(y)) / G.CELL).astype(int)
R0, R1, C0, C1 = int(row.min()), int(row.max()) + 1, int(col.min()), int(col.max()) + 1
if R0 < 0 or R1 > G.NROWS or C0 < 0 or C1 > G.NCOLS:
    raise E.DataIntegrityError(f"well EASE2 indices out of bounds: rows {R0}..{R1}, cols {C0}..{C1}")
WIN = (slice(R0, R1), slice(C0, C1))
WIN_SHAPE = (R1 - R0, C1 - C0)
ri, ci = row - R0, col - C0
prod = G.Product(P["short"], P["ver"], P["t0"], P["step"], P["units"], P["time_name"], LAYERS, label_offset=P["offset"])
INFO = {}

DAPW = f"[{R0}:1:{R1 - 1}][{C0}:1:{C1 - 1}]"             # the wells' window as a DAP4 index range
DAP_CE = ";".join(f"/{p}{DAPW}" for p in LAYERS.values())
CID = None
if P["first"] == "opendap":
    last_err = None
    for attempt in range(1, 6):
        try:
            ds_hits = earthaccess.search_datasets(short_name=P["short"], version=P["ver"])
            if not ds_hits:
                raise E.PipelineStop(f"NASA CMR returned no dataset for {P['short']} v{P['ver']}")
            CID = ds_hits[0]["meta"]["concept-id"]
            break
        except E.PipelineStop:
            raise
        except Exception as e:                               # noqa: BLE001
            last_err = e
            time.sleep(5 * attempt)
    else:
        raise E.PipelineStop(f"NASA CMR dataset lookup failed ({last_err}). Run again later.")

# Standalone worker module written to SCRATCH so 'spawn' child processes import it cleanly in Colab.
# Key anti-leak / speed measures:
#   1. Clear fsspec BlockCache lru_cache & break its reference cycle immediately on file close.
#   2. Disable HDF5 chunk cache (rdcc_nbytes=0, rdcc_nslots=1) since each dataset slice is read once.
#   3. Use 1 MB blocks (maxblocks=8 = max 8 MB) instead of 4 MB x 32 (128 MB) in stream mode.
#   4. Provide fast 1-GET streaming download via persistent requests.Session (0 fsspec/RTT overhead).
#   5. Trim glibc arenas (malloc_trim) + gc.collect() and recycle workers via max_tasks_per_child.
WORKER_SOURCE = r'''
import contextlib, ctypes, gc, os, random, shutil, sys, tempfile, time
import h5py, numpy as np, earthaccess, requests

CFG = None
FS = None
REQ = None
CALLS = 0
_LIBC = None
if sys.platform.startswith("linux"):
    try:
        _LIBC = ctypes.CDLL("libc.so.6")
    except OSError:
        _LIBC = None


def _trim_mem():
    gc.collect()
    if _LIBC is not None:
        try:
            _LIBC.malloc_trim(0)
        except Exception:                                              # noqa: BLE001
            pass


def _close_fsspec_file(f):
    """Break fsspec BlockCache's self-referential lru_cache cycle (which otherwise traps up to 128 MB/granule)."""
    try:
        inner = getattr(f, "f", f)
        cache = getattr(inner, "cache", None)
        if cache is not None:
            lru = getattr(cache, "_fetch_block_cached", None)
            if lru is not None and hasattr(lru, "cache_clear"):
                lru.cache_clear()
            if hasattr(cache, "cache"):
                cache.cache = b""
            try:
                inner.cache = None
            except Exception:                                          # noqa: BLE001
                pass
    except Exception:                                                  # noqa: BLE001
        pass
    try:
        f.close()
    except Exception:                                                  # noqa: BLE001
        pass


def _same_fill(got, want, dt):
    if got is None or want is None:
        return True
    if isinstance(got, np.ndarray):
        got = got.item() if got.size == 1 else got.flat[0]
    if isinstance(got, np.generic):
        got = got.item()
    if dt.kind == "f":
        if np.isnan(got) and np.isnan(want):
            return True
        return bool(np.isclose(float(got), float(want), rtol=0, atol=1e-6))
    if int(got) == int(want):
        return True
    if dt.kind in "iu":
        mask = (1 << (8 * dt.itemsize)) - 1
        return (int(got) & mask) == (int(want) & mask)
    return False


def _check_dtype(name, path, a, info_dt):
    want = np.dtype(info_dt)
    a = np.asarray(a, dtype=a.dtype.newbyteorder("="))
    if a.dtype != want:
        if a.dtype.kind in "iu" and want.kind in "iu" and a.dtype.itemsize == want.itemsize:
            return a.view(want)
        import conus_zarr_engine as E
        raise E.DataIntegrityError(f"{path}: dtype {a.dtype}, expected {want}")
    return a


def _auth_setup(force=False):
    global FS, REQ
    FS = None
    if REQ is not None:
        try:
            REQ.close()
        except Exception:                                              # noqa: BLE001
            pass
        REQ = None
    if CFG["username"]:
        os.environ["EARTHDATA_USERNAME"] = CFG["username"]
    if CFG["password"]:
        os.environ["EARTHDATA_PASSWORD"] = CFG["password"]
    if not force and CFG["token"]:
        a = earthaccess._auth if hasattr(earthaccess, "_auth") else earthaccess.__auth__
        a.username = CFG["username"]
        a.password = CFG["password"]
        a.token = CFG["token"]
        a.authenticated = True
        earthaccess.__auth__ = a
        earthaccess.__store__ = earthaccess.Store(a)
    else:
        import conus_ease2 as G
        G.login(force=True)


def _get_fs():
    global FS
    if FS is None:
        FS = earthaccess.get_fsspec_https_session()
    return FS


def _get_req():
    global REQ
    if REQ is None:
        s = earthaccess.get_requests_https_session()
        ad = requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=4)
        s.mount("https://", ad)
        s.mount("http://", ad)
        REQ = s
    return REQ


def init(cfg):
    global CFG, FS, REQ, CALLS
    for d in cfg["code_dirs"]:
        if d not in sys.path:
            sys.path.insert(0, d)
    CFG, FS, REQ, CALLS = cfg, None, None, 0
    _auth_setup(force=False)


def _read_h5(h):
    import conus_zarr_engine as E
    r0, r1, c0, c1 = CFG["bounds"]
    win = (slice(r0, r1), slice(c0, c1))
    ri, ci = CFG["ri"], CFG["ci"]
    nrows, ncols = CFG["grid_shape"]
    out = {}
    for name, path in CFG["layers"].items():
        d = h[path]
        if d.shape != (nrows, ncols):
            raise E.DataIntegrityError(f"{path}: shape {d.shape}")
        dt_str, want_fill = CFG["info"][name]
        fv = d.attrs.get("_FillValue", None)
        if not _same_fill(fv, want_fill, np.dtype(dt_str)):
            raise E.DataIntegrityError(f"{path}: _FillValue {fv!r} != expected {want_fill!r}")
        out[name] = _check_dtype(name, path, np.asarray(d[win]), dt_str)[ri, ci]
    return out


def _fast_download_read(url):
    """Single-GET HTTPS download to local SSD (verified HDF5 magic + Content-Length), read with h5py, delete."""
    s = _get_req()
    fd, tmp = tempfile.mkstemp(prefix="smap_dl_", suffix=".h5", dir=CFG["scratch"])
    os.close(fd)
    try:
        with s.get(url, stream=True, allow_redirects=True, timeout=(30, 300)) as r:
            r.raise_for_status()
            expected = int(r.headers["Content-Length"]) if "Content-Length" in r.headers else None
            got_bytes = 0
            first_chunk = True
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    if not chunk:
                        continue
                    if first_chunk:
                        if not chunk.startswith(b"\x89HDF"):
                            raise IOError(f"not an HDF5 file (starts with {chunk[:40]!r})")
                        first_chunk = False
                    f.write(chunk)
                    got_bytes += len(chunk)
        if first_chunk or (expected is not None and got_bytes != expected):
            raise IOError(f"truncated download: {got_bytes} of {expected} bytes")
        with h5py.File(tmp, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
            return _read_h5(h)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def _stream_fs_read(url):
    fs = _get_fs()
    f = fs.open(url, mode="rb", cache_type="blockcache", block_size=1 << 20, cache_options={"maxblocks": 8})
    try:
        with h5py.File(f, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
            return _read_h5(h)
    finally:
        _close_fsspec_file(f)


def read_h5_granule(url, granule_ur, first_mode="stream"):
    """Read one granule; returns (vals_dict, how, retries)."""
    global CALLS, FS, REQ
    import conus_zarr_engine as E
    CALLS += 1
    if first_mode == "download":
        modes = ("fast_dl", "fast_dl", "stream_fs", "ea_dl")
    else:
        modes = ("stream_fs", "fast_dl", "stream_open", "ea_dl")
    last, reauthed = None, False
    try:
        for attempt, mode in enumerate(modes):
            td = None
            try:
                if mode == "fast_dl":
                    return _fast_download_read(url), "download", attempt
                if mode == "stream_fs":
                    return _stream_fs_read(url), "stream", attempt
                if mode == "stream_open":
                    f = earthaccess.open([url], show_progress=False)[0]
                    try:
                        with h5py.File(f, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
                            return _read_h5(h), "stream", attempt
                    finally:
                        _close_fsspec_file(f)
                td = tempfile.mkdtemp(prefix="smap_dl_", dir=CFG["scratch"])
                p = str(earthaccess.download([url], local_path=td, threads=1, show_progress=False)[0])
                with h5py.File(p, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
                    return _read_h5(h), "download", attempt
            except E.DataIntegrityError:
                raise
            except Exception as e:                                     # noqa: BLE001
                last = e
                FS = None
                if mode == "fast_dl" and REQ is not None:
                    try:
                        REQ.close()
                    except Exception:                                  # noqa: BLE001
                        pass
                    REQ = None
                msg = str(e)
                code = getattr(getattr(e, "response", None), "status_code", None)
                if not reauthed and (code in (401, 403) or any(c in msg for c in ("401", "403", "Unauthorized"))):
                    reauthed = True
                    try:
                        _auth_setup(force=True)
                    except Exception:                                  # noqa: BLE001
                        pass
                time.sleep(min(45.0, 3.0 * (2 ** attempt)) * random.uniform(0.8, 1.2))
            finally:
                if td and os.path.exists(td):
                    shutil.rmtree(td, ignore_errors=True)
    finally:
        if CALLS % 5 == 0:
            _trim_mem()
    raise E.PipelineStop(f"{granule_ur} unreadable by stream and download ({last}); run again")
'''

WORKER_FILE = os.path.join(SCRATCH, "_smap_wells_worker.py")
with open(WORKER_FILE, "w", encoding="utf-8") as _wf:
    _wf.write(WORKER_SOURCE)
if SCRATCH not in sys.path:
    sys.path.insert(0, SCRATCH)
_pp = [d for d in (SCRATCH, "/content", os.environ.get("PYTHONPATH", "")) if d]
os.environ["PYTHONPATH"] = os.pathsep.join(_pp)
import _smap_wells_worker as SW
importlib.reload(SW)

_TL = threading.local()
_NC4_LOCK = threading.Lock()
_AUTH_LOCK = threading.Lock()


def _get_dap_session(reset=False):
    if reset:
        old = getattr(_TL, "session", None)
        if old is not None:
            try:
                old.close()
            except Exception:                                          # noqa: BLE001
                pass
            _TL.session = None
        with _AUTH_LOCK:
            G.login(force=True)
    s = getattr(_TL, "session", None)
    if s is None:
        s = earthaccess.get_requests_https_session()
        ad = requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=4)
        s.mount("https://", ad)
        s.mount("http://", ad)
        _TL.session = s
    return s


def read_opendap(g):
    """NASA's cloud OPeNDAP cuts the wells' window of every layer out of the granule (~0.3-1.2 MB instead of
    151-673 MB); checked bit-for-bit against HDF5 at startup."""
    h5 = prod.h5_url(g).rsplit("/", 1)[1]
    url = f"https://opendap.earthdata.nasa.gov/collections/{CID}/granules/{h5}.dap.nc4"
    s = _get_dap_session()
    with s.get(url, params={"dap4.ce": DAP_CE}, timeout=(30, 300)) as r:
        if r.status_code in (401, 403):
            s = _get_dap_session(reset=True)
            with s.get(url, params={"dap4.ce": DAP_CE}, timeout=(30, 300)) as r2:
                r2.raise_for_status()
                body = r2.content
        else:
            r.raise_for_status()
            body = r.content
    if not body.startswith(b"\x89HDF"):
        raise IOError(f"OPeNDAP replied with something other than NetCDF-4: {body[:80]!r}")
    out = {}
    with _NC4_LOCK, nc4.Dataset("dap", memory=body) as ds:
        for name, path in LAYERS.items():
            node, (*groups, leaf) = ds, path.split("/")
            for grp in groups:
                node = node.groups[grp]
            v = node[leaf]
            v.set_auto_maskandscale(False)
            fv = getattr(v, "_FillValue", None)
            if not SW._same_fill(fv, INFO[name][1], INFO[name][0]):
                raise E.DataIntegrityError(f"{path}: OPeNDAP _FillValue {fv!r} != expected {INFO[name][1]!r}")
            a = np.asarray(v[:])
            if a.shape != WIN_SHAPE:
                raise IOError(f"{path}: OPeNDAP window has shape {a.shape}, expected {WIN_SHAPE}")
            out[name] = SW._check_dtype(name, path, a, INFO[name][0].str)[ri, ci]
    return out


def try_opendap(g):
    """Return (vals, dap_404, retries): vals is dict on success, or None if OPeNDAP 404'd / failed."""
    for attempt in range(2):
        try:
            return read_opendap(g), False, attempt
        except E.DataIntegrityError:
            raise
        except Exception as e:                                         # noqa: BLE001
            code = getattr(getattr(e, "response", None), "status_code", None)
            if code == 404:
                return None, True, 0
            if attempt == 0:
                time.sleep(3.0 * random.uniform(0.8, 1.2))
    return None, False, 1


def _open_granule_info(g, read_layers=False):
    """Read INFO (and optionally layer values) from one granule with stream -> download fallback."""
    last = None
    url = prod.h5_url(g)
    for mode in ("stream", "stream", "download"):
        td = None
        try:
            if mode == "stream":
                f = earthaccess.open([url], show_progress=False)[0]
                try:
                    with h5py.File(f, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
                        info = {k: G.layer_info(h, p) for k, p in LAYERS.items()}
                        vals = {k: SW._check_dtype(k, p, np.asarray(h[p][WIN]), info[k][0].str)[ri, ci]
                                for k, p in LAYERS.items()} if read_layers else None
                        return info, vals
                finally:
                    SW._close_fsspec_file(f)
            td = tempfile.mkdtemp(prefix="smap_init_", dir=SCRATCH)
            p = str(earthaccess.download([url], local_path=td, threads=1, show_progress=False)[0])
            with h5py.File(p, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
                info = {k: G.layer_info(h, p) for k, p in LAYERS.items()}
                vals = {k: SW._check_dtype(k, p, np.asarray(h[p][WIN]), info[k][0].str)[ri, ci]
                        for k, p in LAYERS.items()} if read_layers else None
                return info, vals
        except E.DataIntegrityError:
            raise
        except Exception as e:                                         # noqa: BLE001
            last = e
            time.sleep(5)
        finally:
            if td and os.path.exists(td):
                shutil.rmtree(td, ignore_errors=True)
    raise E.PipelineStop(f"Could not inspect startup granule {g['umm']['GranuleUR']} ({last}); run again")


last_i = prod.latest_index()
n = last_i + 1
_latest = prod.pick(prod.search(prod.t0 + last_i * prod.step - prod.label_offset,
                                prod.t0 + n * prod.step - prod.label_offset - timedelta(seconds=1)), last_i, n)[last_i]
_info0, _ = _open_granule_info(_latest, read_layers=False)
INFO.update(_info0)

if P["first"] == "opendap":
    _early = prod.pick(prod.search(prod.t0 - prod.label_offset,
                                   prod.t0 + min(n, 32) * prod.step - prod.label_offset - timedelta(seconds=1)),
                       0, min(n, 32))
    if not _early:
        raise E.PipelineStop("No early granule found to verify OPeNDAP cut-out")
    _g0 = _early[min(_early)]
    _ref = None
    for attempt in range(1, 4):
        try:
            _ref = read_opendap(_g0)
            break
        except Exception as e:                                         # noqa: BLE001
            if attempt == 3:
                raise E.PipelineStop(f"Startup OPeNDAP check failed ({e}); run again or set READ_MODE='stream'") from e
            time.sleep(5 * attempt)
    _, _h5_ref = _open_granule_info(_g0, read_layers=True)
    for k in LAYERS:
        if not np.array_equal(np.ascontiguousarray(_h5_ref[k]).view(np.uint8),
                              np.ascontiguousarray(_ref[k]).view(np.uint8)):
            raise E.DataIntegrityError(f"{k}: OPeNDAP values differ from the HDF5 file - set READ_MODE='stream'")
    log.info("OPeNDAP cut-out checked against the HDF5 file (%s): bit-for-bit identical", _g0["umm"]["GranuleUR"])


# Config passed to spawned HDF5 workers (pure primitives + numpy index arrays; no fsspec objects pickled)
def _worker_cfg():
    a = earthaccess.__auth__
    return dict(
        code_dirs=[SCRATCH, "/content"],
        scratch=SCRATCH,
        bounds=(R0, R1, C0, C1),
        ri=ri,
        ci=ci,
        grid_shape=(G.NROWS, G.NCOLS),
        layers=LAYERS,
        info={k: (v[0].str, v[1]) for k, v in INFO.items()},
        username=getattr(a, "username", None) or os.environ.get("EARTHDATA_USERNAME"),
        password=getattr(a, "password", None) or os.environ.get("EARTHDATA_PASSWORD"),
        token=getattr(a, "token", None),
    )


# When READ_MODE == "auto" and product has no OPeNDAP (e.g. smapsmos), benchmark 1-GET download vs 1 MB stream
# on one granule, verify bit-for-bit equality, and pick whichever is faster for this Colab network.
if READ_MODE == "auto" and P["first"] == "stream":
    SW.init(_worker_cfg())
    _u = prod.h5_url(_latest)
    try:
        t0 = time.time(); _v_st = SW._stream_fs_read(_u); t_st = time.time() - t0
        t0 = time.time(); _v_dl = SW._fast_download_read(_u); t_dl = time.time() - t0
        for k in LAYERS:
            if not np.array_equal(np.ascontiguousarray(_v_st[k]).view(np.uint8),
                                  np.ascontiguousarray(_v_dl[k]).view(np.uint8)):
                raise E.DataIntegrityError(f"{k}: stream and download values differ on {_latest['umm']['GranuleUR']}")
        P["first"] = "download" if t_dl < t_st else "stream"
        log.info("Auto-benchmark (%s): stream %.2fs vs 1-GET download %.2fs (bit-for-bit identical) -> using %s",
                 _latest["umm"]["GranuleUR"], t_st, t_dl, P["first"])
    except E.DataIntegrityError:
        raise
    except Exception as e:                                             # noqa: BLE001
        log.warning("Auto-benchmark skipped (%s); keeping mode=%s", e, P["first"])
    finally:
        SW._trim_mem()

log.info("layers: %s", {k: str(v[0]) for k, v in INFO.items()})

_ram_cap = max(1, int((psutil.virtual_memory().available / 2**30 - 2) / GB_PER_PROC))
_cpu_cap = max(4, (os.cpu_count() or 2) * 4)                           # avoids 24-process thrashing on 2-vCPU Colab
N_WORK = max(1, min(N_PROCS, _ram_cap, _cpu_cap))
POOL = None                      # spawned lazily ONLY when HDF5 streaming/downloading is actually needed
DAP_POOL = None                  # persistent thread pool for OPeNDAP (keeps TLS/Earthdata sessions warm across pieces)
SW_LOCAL_READY = False
STALL_TIMEOUT_S = 1800           # kill & recreate pool if no granule completes in 30 min
RECYCLE_TASKS = 32               # recycle each spawned worker every 32 granules so C/HDF5/aiohttp RAM stays flat


def _cleanup_scratch_dl():
    for name in os.listdir(SCRATCH):
        if name.startswith("smap_dl_"):
            p = os.path.join(SCRATCH, name)
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            else:
                try:
                    os.remove(p)
                except OSError:
                    pass


def _make_spawn_pool(n_work):
    kw = dict(mp_context=mp.get_context("spawn"), initializer=SW.init, initargs=(_worker_cfg(),))
    if sys.version_info >= (3, 11):
        kw["max_tasks_per_child"] = RECYCLE_TASKS
    return ProcessPoolExecutor(n_work, **kw)


def _reset_pool(new_workers=None):
    global POOL, N_WORK
    if POOL is not None:
        try:
            POOL.shutdown(wait=False, cancel_futures=True)
        except Exception:                                              # noqa: BLE001
            pass
        POOL = None
    _cleanup_scratch_dl()
    if new_workers is not None:
        N_WORK = new_workers


def _shutdown_dap_pool():
    global DAP_POOL
    if DAP_POOL is not None:
        try:
            DAP_POOL.shutdown(wait=True, cancel_futures=True)
        except Exception:                                              # noqa: BLE001
            pass
        DAP_POOL = None


def _read_h5_batch(granules_map, first_mode="stream"):
    """Read {i: granule} via HDF5 stream/download using recycled 'spawn' workers (or in-process if N_WORK <= 1)."""
    global POOL, N_WORK, SW_LOCAL_READY
    got, hows, retries = {}, {}, 0
    todo_idx = sorted(granules_map)
    while todo_idx:
        if N_WORK <= 1:
            if not SW_LOCAL_READY:
                SW.init(_worker_cfg())
                SW_LOCAL_READY = True
            for i in todo_idx:
                g = granules_map[i]
                vals, how, ret = SW.read_h5_granule(prod.h5_url(g), g["umm"]["GranuleUR"], first_mode)
                got[i] = vals
                hows[how] = hows.get(how, 0) + 1
                retries += ret
            break
        futs = {}
        try:
            if POOL is None:
                POOL = _make_spawn_pool(N_WORK)
            for i in todo_idx:
                g = granules_map[i]
                futs[POOL.submit(SW.read_h5_granule, prod.h5_url(g), g["umm"]["GranuleUR"], first_mode)] = i
            for f in as_completed(futs, timeout=STALL_TIMEOUT_S):
                vals, how, ret = f.result()
                got[futs[f]] = vals
                hows[how] = hows.get(how, 0) + 1
                retries += ret
        except BrokenProcessPool:
            for f, i in futs.items():
                if f.done() and not f.cancelled() and f.exception() is None:
                    vals, how, ret = f.result()
                    if i not in got:
                        got[i] = vals
                        hows[how] = hows.get(how, 0) + 1
                        retries += ret
            log.warning("a worker died (%.1f GB RAM free now; usually out of memory) - %d granules still to read, "
                        "workers %d -> %d", psutil.virtual_memory().available / 2**30, len(granules_map) - len(got),
                        N_WORK, max(1, N_WORK // 2) if N_WORK > 1 else 0)
            _reset_pool(N_WORK // 2)
        except FuturesTimeout:
            log.warning("worker pool stalled for %d min with %d granules left - recycling pool",
                        STALL_TIMEOUT_S // 60, len(granules_map) - len(got))
            _reset_pool(max(1, N_WORK // 2))
        todo_idx = [i for i in todo_idx if i not in got]
    return got, hows, retries


def read_all(chosen, skip_dap=False):
    """({i: values at the wells}, hows, all_dap_404, retries) for one piece's granules.
    OPeNDAP runs in one persistent thread pool; HDF5 streaming/download runs in recycled spawn workers."""
    global DAP_POOL
    if not chosen:
        return {}, {}, False, 0
    got, hows, dap404_count, retries = {}, {}, 0, 0
    if P["first"] == "opendap" and not skip_dap:
        if DAP_POOL is None:
            DAP_POOL = ThreadPoolExecutor(max_workers=min(N_PROCS, 24))
        fallback = {}
        futs = {DAP_POOL.submit(try_opendap, chosen[i]): i for i in sorted(chosen)}
        for f in as_completed(futs):
            i = futs[f]
            vals, is_404, ret = f.result()
            retries += ret
            if vals is not None:
                got[i] = vals
                hows["opendap"] = hows.get("opendap", 0) + 1
            else:
                dap404_count += int(is_404)
                fallback[i] = chosen[i]
        if fallback:
            f_got, f_hows, f_ret = _read_h5_batch(fallback, first_mode="stream")
            got.update(f_got)
            retries += f_ret
            for k_h, v_h in f_hows.items():
                hows[k_h] = hows.get(k_h, 0) + v_h
        all_404 = dap404_count == len(chosen)
        return got, hows, all_404, retries
    first_mode = "download" if P["first"] == "download" else "stream"
    got, hows, retries = _read_h5_batch(chosen, first_mode=first_mode)
    return got, hows, skip_dap, retries


def piece_done(key, i0, i1, led, check_tail_shape=False):
    e = led.get(key)
    if not e:
        return False
    p = f"{WORK}/pieces/{key}.npz"
    if not (os.path.exists(p) and os.path.getsize(p) == e.get("size")):
        return False
    crcs = e.get("crc", {})
    if any(k not in crcs for k in list(LAYERS) + ["granule_present"]):
        return False
    meta = e.get("meta") or {}
    if "wells_crc" in meta and meta["wells_crc"] != WELLS_CRC:
        raise E.DataIntegrityError(f"piece {key} was built for a different wells.nc (wells_crc mismatch)")
    if "i0" in meta and "i1" in meta:
        if meta["i0"] != i0 or meta["i1"] != i1 or meta.get("n_wells") != len(row):
            return False
    elif check_tail_shape:
        try:
            with np.load(p) as z:
                if len(z["granule_present"]) != (i1 - i0):
                    return False
        except Exception:                                              # noqa: BLE001
            return False
    return True


def verify_existing_piece(key, i0, i1, led):
    """Deep-verify an already-saved Drive piece: size, CRC32 of every array, shape, dtype, and finiteness.
    Returns None if healthy, or a string describing the corruption/mismatch."""
    e = led.get(key)
    if not e:
        return "not in ledger"
    p = f"{WORK}/pieces/{key}.npz"
    if not os.path.exists(p):
        return "file missing"
    if os.path.getsize(p) != e.get("size"):
        return f"size {os.path.getsize(p)} != ledger {e.get('size')}"
    meta = e.get("meta") or {}
    if "wells_crc" in meta and meta["wells_crc"] != WELLS_CRC:
        raise E.DataIntegrityError(f"piece {key} was built for a different wells.nc (wells_crc mismatch)")
    if "i0" in meta and "i1" in meta:
        if meta["i0"] != i0 or meta["i1"] != i1 or meta.get("n_wells") != len(row):
            return f"bounds/wells changed ({meta['i0']}..{meta['i1']} vs {i0}..{i1})"
    want_steps = i1 - i0
    try:
        with np.load(p) as z:
            a = {k: z[k] for k in z.files}
    except (OSError, ValueError, zipfile.BadZipFile, zlib.error) as err:
        return f"unreadable npz ({err})"
    crcs = e.get("crc", {})
    for name in list(LAYERS) + ["granule_present"]:
        if name not in a or name not in crcs:
            return f"missing array '{name}'"
        arr = a[name]
        if crc32(arr) != crcs[name]:
            return f"{name} CRC32 mismatch (corrupted on Drive)"
        if name == "granule_present":
            if arr.shape != (want_steps,) or arr.dtype != np.dtype("int8"):
                return f"granule_present shape/dtype {arr.shape}/{arr.dtype} != ({want_steps},)/int8"
            if not np.isin(arr, [0, 1]).all():
                return f"granule_present invalid values {np.unique(arr)}"
        else:
            dt, fill, _ = INFO[name]
            if arr.shape != (len(row), want_steps) or arr.dtype != dt:
                return f"{name} shape/dtype {arr.shape}/{arr.dtype} != {(len(row), want_steps)}/{dt}"
            if dt.kind == "f":
                if np.isinf(arr).any():
                    return f"{name} contains Inf values"
                if (fill is None or not np.isnan(fill)) and np.isnan(arr).any():
                    log.warning("piece %s/%s has %d NaN value(s) (CRC32 matches NASA source)", key, name, int(np.isnan(arr).sum()))
    return None


keys = [(f"s{k:05d}", k * STEPS, min(n, (k + 1) * STEPS)) for k in range((n + STEPS - 1) // STEPS)]
target_keys = (keys[:2] + keys[-1:]) if (TEST_MODE and len(keys) > 3) else list(keys)
led0 = ledger()
last_led_key = max(led0) if led0 else None
todo = []
checked_ok, quarantined = 0, 0
for k in target_keys:
    key, i0, i1 = k
    if VERIFY_EXISTING and key in led0 and os.path.exists(f"{WORK}/pieces/{key}.npz"):
        bad = verify_existing_piece(key, i0, i1, led0)
        if bad is None:
            checked_ok += 1
            continue
        p_bad = f"{WORK}/pieces/{key}.npz"
        log.warning("existing piece %s failed integrity check (%s) -> moving aside and re-fetching", key, bad)
        try:
            os.replace(p_bad, f"{p_bad}.corrupt")
        except OSError:
            pass
        quarantined += 1
        todo.append(k)
    elif not piece_done(key, i0, i1, led0, check_tail_shape=(key == last_led_key or k == keys[-1])):
        todo.append(k)
if VERIFY_EXISTING and (checked_ok or quarantined):
    log.info("Existing pieces audit: %d verified clean (CRC32+shape+dtype+finite), %d quarantined for re-fetch",
             checked_ok, quarantined)
log.info("%d wells, %d steps (to %s), %d target pieces, %d to do, mode=%s (%d HDF5 workers, %d OPeNDAP threads)",
         len(row), n, prod.t0 + last_i * prod.step, len(target_keys), len(todo), P["first"], N_WORK, min(N_PROCS, 24))

# %%
# CELL 5: every piece (batched CMR searches + pipelined Drive saves)
CMR_CACHE = {}                   # (i0, i1) -> chosen dict


def search_for_piece(piece_idx):
    key, i0, i1 = todo[piece_idx]
    if (i0, i1) in CMR_CACHE:
        return CMR_CACHE.pop((i0, i1))
    if TEST_MODE:
        t_a = prod.t0 + i0 * prod.step - prod.label_offset
        t_b = prod.t0 + i1 * prod.step - prod.label_offset - timedelta(seconds=1)
        return prod.pick(prod.search(t_a, t_b), i0, i1)
    max_span = max(STEPS, int(timedelta(days=365) / prod.step))
    b_start = i0
    batch = [todo[piece_idx]]
    k = piece_idx + 1
    while k < len(todo) and todo[k][2] - b_start <= max_span:
        batch.append(todo[k])
        k += 1
    b_end = batch[-1][2]
    t_a = prod.t0 + b_start * prod.step - prod.label_offset
    t_b = prod.t0 + b_end * prod.step - prod.label_offset - timedelta(seconds=1)
    all_chosen = prod.pick(prod.search(t_a, t_b), b_start, b_end)
    for _, pi0, pi1 in batch:
        CMR_CACHE[(pi0, pi1)] = {i: g for i, g in all_chosen.items() if pi0 <= i < pi1}
    return CMR_CACHE.pop((i0, i1))


t_start = time.time()
prev_all_404 = False
save_fut = None
try:
    with ThreadPoolExecutor(1) as saver:
        for j, (key, i0, i1) in enumerate(todo):
            tp0 = time.time()
            chosen = search_for_piece(j)
            got, hows, all_404, retries = {}, {}, False, 0
            if chosen:
                if P["first"] == "opendap" and prev_all_404:
                    # Probe first granule on OPeNDAP; if still 404, stream the whole piece without wasting 404s
                    i_probe = min(chosen)
                    p_vals, p_404, p_ret = try_opendap(chosen[i_probe])
                    retries += p_ret
                    if p_vals is not None:
                        got[i_probe] = p_vals
                        hows["opendap"] = 1
                        rest = {i: g for i, g in chosen.items() if i != i_probe}
                        r_got, r_hows, r_404, r_ret = read_all(rest, skip_dap=False)
                        got.update(r_got)
                        retries += r_ret
                        for k_h, v_h in r_hows.items():
                            hows[k_h] = hows.get(k_h, 0) + v_h
                        all_404 = False
                    else:
                        got, hows, _, r_ret = read_all(chosen, skip_dap=p_404)
                        retries += r_ret
                        all_404 = p_404
                else:
                    got, hows, all_404, retries = read_all(chosen, skip_dap=False)
                prev_all_404 = all_404
            arrays = {}
            for name in LAYERS:
                dt, fill, _ = INFO[name]
                a = np.full((len(row), i1 - i0), 0 if fill is None else fill, dt)
                for i, vals in got.items():
                    a[:, i - i0] = vals[name]
                arrays[name] = a
            arrays["granule_present"] = np.array([1 if i in got else 0 for i in range(i0, i1)], "int8")
            meta = dict(i0=i0, i1=i1, n_wells=len(row), wells_crc=WELLS_CRC,
                        granules={str(i): chosen[i]["umm"]["GranuleUR"] for i in sorted(chosen)},
                        info={k: [v[0].str, v[1]] for k, v in INFO.items()}, read=hows)
            del got
            if save_fut is not None:
                save_fut.result()                             # finish previous Drive upload before starting next
            save_fut = saver.submit(save_piece, key, arrays, meta)
            del arrays
            this_s = time.time() - tp0
            avg_s = (time.time() - t_start) / (j + 1)
            free_gb = psutil.virtual_memory().available / 2**30
            log.info("piece %s: %d/%d steps (%s, retries=%d) - %.0fs (avg %.0fs/piece), %.1f GB RAM free, ~%.1f h left",
                     key, int((meta["granules"] and len(meta["granules"])) or 0), i1 - i0,
                     hows or "empty", retries, this_s, avg_s, free_gb, avg_s * (len(todo) - j - 1) / 3600)
        if save_fut is not None:
            save_fut.result()
finally:
    _reset_pool()                                             # release worker processes & RAM before NetCDF assembly
    _shutdown_dap_pool()
    SW._trim_mem()

# %%
# CELL 6: write and verify the NetCDF chunk-aligned on local SSD, then copy verified to Drive
led = ledger()
use = target_keys
missing = [k for k, i0, i1 in use if not piece_done(k, i0, i1, led, check_tail_shape=(i1 == n))]
if missing:
    raise E.PipelineStop(f"{len(missing)} pieces not written yet ({missing[:5]}) - run cell 5 again")
if not INFO:
    _info0, _ = _open_granule_info(_latest, read_layers=False)
    INFO.update(_info0)

final = f"{OUT_DIR}/{P['out']}{'_TEST' if TEST_MODE else ''}.nc"
local = f"{SCRATCH}/out_{os.getpid()}.nc"
chunk_w = min(256, len(row))
chunk_t = min(2920, n)

bytes_per_step = len(row) * sum(INFO[name][0].itemsize for name in LAYERS)
band_steps = max(STEPS, min(chunk_t, int((384 << 20) // max(1, bytes_per_step))))
bands, cur = [], []
for item in use:
    if cur and (item[1] != cur[-1][2] or (item[2] - cur[0][1]) > band_steps):
        bands.append(cur)
        cur = []
    cur.append(item)
if cur:
    bands.append(cur)

try:
    with nc4.Dataset(local, "w", format="NETCDF4") as ds:
        ds.createDimension("well", len(row))
        ds.createDimension("time", n)
        v = ds.createVariable("site_no", str, ("well",))
        v[:] = W["site_no"].astype(object)
        v.long_name = "USGS site number (see wells.nc)"
        for k, u, ln in (("lat", "degrees_north", "well latitude (NAD83, USGS)"),
                         ("lon", "degrees_east", "well longitude (NAD83, USGS)")):
            v = ds.createVariable(k, "f8", ("well",), zlib=True, complevel=4)
            v[:] = W[k]
            v.units, v.long_name = u, ln
        unit = {"days": timedelta(days=1), "minutes": timedelta(minutes=1)}[P["units"].split()[0]]
        v = ds.createVariable("time", "i4", ("time",), zlib=True, complevel=4)
        v[:] = np.arange(n, dtype="i4") * int(P["step"] / unit)
        v.units, v.calendar, v.standard_name, v.long_name = P["units"], "standard", "time", P["time_name"]
        for k, a, ln in (("ease2_row", row, "row of the well's cell, EASE-Grid 2.0 global 9 km"),
                         ("ease2_col", col, "column of the well's cell, EASE-Grid 2.0 global 9 km")):
            v = ds.createVariable(k, "i4", ("well",), zlib=True, complevel=4)
            v[:] = a
            v.long_name = ln
        for name in LAYERS:
            dt, fill, attrs = INFO[name]
            v = ds.createVariable(name, dt, ("well", "time"), zlib=True, complevel=4, shuffle=True,
                                  chunksizes=(chunk_w, chunk_t),
                                  fill_value=None if fill is None else dt.type(fill))
            v.set_auto_maskandscale(False)
            v.setncatts({a: b for a, b in attrs.items() if isinstance(b, (str, int, float, list))})
        v = ds.createVariable("granule_present", "i1", ("time",), zlib=True, complevel=4, fill_value=np.int8(-1))
        v.set_auto_maskandscale(False)
        v.long_name = "1 = NASA has a granule for the step, 0 = none (values are fill)"
        for band in bands:
            b0, b1 = band[0][1], band[-1][2]
            bufs = {name: np.empty((len(row), b1 - b0), dtype=INFO[name][0]) for name in LAYERS}
            gp = np.empty(b1 - b0, dtype="int8")
            for key, i0, i1 in band:
                a = load_piece(key, led)
                for name in LAYERS:
                    bufs[name][:, i0 - b0:i1 - b0] = a[name]
                gp[i0 - b0:i1 - b0] = a["granule_present"]
            for name in LAYERS:
                ds[name][:, b0:b1] = bufs[name]
            ds["granule_present"][b0:b1] = gp
            del bufs, gp
        ds.setncatts(dict(title=f"{P['short']} v{P['ver']} soil moisture at the study wells (9 km cell containing each well)",
                          source=f"NASA NSIDC DAAC {P['short']} version {P['ver']}, read with earthaccess", Conventions="CF-1.10",
                          date_created=E.iso(),
                          comment="Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC. "
                                  "SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag bits mark "
                                  "frozen ground, snow/ice and water. SPL4SMGP is model-based (land data assimilation)."))
    with nc4.Dataset(local) as ds:                                    # chunk-aligned read-back & per-piece CRC32 check
        ds.set_auto_maskandscale(False)
        for band in bands:
            b0, b1 = band[0][1], band[-1][2]
            for name in list(LAYERS) + ["granule_present"]:
                buf = np.asarray(ds[name][:, b0:b1] if name != "granule_present" else ds[name][b0:b1])
                for key, i0, i1 in band:
                    sub = buf[:, i0 - b0:i1 - b0] if name != "granule_present" else buf[i0 - b0:i1 - b0]
                    if crc32(sub) != led[key]["crc"][name]:
                        raise E.DataIntegrityError(f"{name} of piece {key} reads back differently")
                del buf
    size, _ = run.verified_copy(local, final)
finally:
    if os.path.exists(local):
        os.remove(local)
print("Wrote and verified", final, E.human(size))

# %%
# CELL 7: independent integrity audit of the final NetCDF directly on Drive
print("Auditing final NetCDF on Drive:", final)
with nc4.Dataset(final) as ds:
    ds.set_auto_maskandscale(False)
    assert list(ds["site_no"][:]) == list(W["site_no"]), "site_no order differs from wells.nc!"
    assert np.array_equal(np.asarray(ds["lat"][:]), W["lat"]), "lat differs from wells.nc!"
    assert np.array_equal(np.asarray(ds["lon"][:]), W["lon"]), "lon differs from wells.nc!"
    gp = np.asarray(ds["granule_present"][:])
    present = int((gp == 1).sum())
    absent = int((gp == 0).sum())
    unfilled = int((gp == -1).sum())
    print(f"  wells={len(ds.dimensions['well'])}, steps={len(ds.dimensions['time'])}, "
          f"granule_present: {present} present, {absent} no-granule, {unfilled} unwritten (TEST_MODE)")
    if not TEST_MODE and unfilled:
        raise E.DataIntegrityError(f"{unfilled} time steps were never written in full mode!")
    # Re-verify every written piece's CRC32 directly from Drive AND summarize non-fill ranges
    stats = {name: [0, np.inf, -np.inf, 0, 0] for name in LAYERS}  # [n_valid, vmin, vmax, n_nan, n_inf]
    for band in bands:
        b0, b1 = band[0][1], band[-1][2]
        for name in list(LAYERS) + ["granule_present"]:
            buf = np.asarray(ds[name][:, b0:b1] if name != "granule_present" else ds[name][b0:b1])
            for key, i0, i1 in band:
                sub = buf[:, i0 - b0:i1 - b0] if name != "granule_present" else buf[i0 - b0:i1 - b0]
                if crc32(sub) != led[key]["crc"][name]:
                    raise E.DataIntegrityError(f"DRIVE AUDIT FAILED: {name} of piece {key} differs on Drive!")
            if name in LAYERS:
                dt, fill, _ = INFO[name]
                if dt.kind == "f":
                    stats[name][3] += int(np.isnan(buf).sum())
                    stats[name][4] += int(np.isinf(buf).sum())
                    valid = np.isfinite(buf) & (True if (fill is None or np.isnan(fill)) else (buf != dt.type(fill)))
                else:
                    valid = np.ones(buf.shape, dtype=bool) if fill is None else (buf != dt.type(fill))
                nv = int(valid.sum())
                if nv:
                    v = buf[valid]
                    stats[name][0] += nv
                    stats[name][1] = min(stats[name][1], float(v.min()))
                    stats[name][2] = max(stats[name][2], float(v.max()))
            del buf
    for name, (nv, vmin, vmax, n_nan, n_inf) in stats.items():
        if n_inf:
            raise E.DataIntegrityError(f"DRIVE AUDIT FAILED: {name} has {n_inf} Inf values!")
        rng_s = f"[{vmin:.4g}, {vmax:.4g}]" if nv else "[no valid values]"
        print(f"  {name:16s}: {nv:>10,d} valid values, range {rng_s}, nan={n_nan}, inf={n_inf}")
print("DRIVE AUDIT PASSED: every piece matches ledger CRC32 bit-for-bit on Drive.")
