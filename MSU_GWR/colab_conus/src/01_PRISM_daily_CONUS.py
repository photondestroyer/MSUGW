# %% [markdown]
# # PRISM daily precipitation, CONUS, 1981 – present → one zarr store on Google Drive
#
# Every PRISM daily grid from 1981-01-01 to the latest day PRISM has released, on PRISM's own grid
# (800 m by default, its native resolution; 4 km is the product the RpSy recharge dataset was built with).
# Values are copied exactly as PRISM stores them (float32 mm, nodata −9999).
#
# **Source.** PRISM web service, one COG zip per day:
# `https://services.nacse.org/prism/data/get/us/<res>/ppt/<YYYYMMDD>`; release dates and grid counts from
# `.../releaseDate/us/<res>/ppt/<from>/<to>?json=true`. A PRISM day is the 24 h ending at 12:00 UTC on the date.
#
# **Fail-safes.** PRISM blocks a file for 24 h after its second download, so every request is logged to Drive
# first and a third request within 24 h is refused by the notebook itself (it stops cleanly instead). Each zip is
# checked (CRC of every member, one GeoTIFF for the right day, identical grid/CRS/nodata, no negative rain, not
# empty). The store is written in 32-day blocks; each block's shard is copied to Drive and verified (size + MD5)
# before it is entered in the ledger with a CRC32 of the data, and the audit re-reads blocks from Drive.
# Re-running resumes; with `REFRESH_RECENT` it also rewrites blocks PRISM has re-released since.
#
# **Size.** 800 m: about 16,800 days × 21.8 M cells; expect a few hundred GB on Drive and many hours of
# downloads over several Colab sessions. Run with `TEST_MODE = True` first.

# %%
# CELL 1: install (restart the runtime if Colab asks, then Run all again)
!pip -q install "zarr>=3.1" rasterio requests 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS (edit these, then Run all)
import os, sys, shutil
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

TEST_MODE      = True          # True -> first two blocks + the last one, into .../CONUS_zarr/_test/
RESOLUTION     = "800m"        # "800m" (PRISM's native grid) or "4km"
ELEMENT        = "ppt"         # ppt, tmin, tmax, tmean, tdmean, vpdmin, vpdmax
START          = "1981-01-01"  # first PRISM daily grid
END            = None          # None -> the latest day PRISM has released; or "YYYY-MM-DD"
BLOCK_DAYS     = 32            # days per shard (= per block); 32 x 800 m is about 2.8 GB in memory
N_THREADS      = 2             # downloads at a time - PRISM asks scripts to be gentle
POLITE_S       = 1.0           # pause after every request, per thread
REFRESH_RECENT = True          # rewrite blocks whose days PRISM has re-released (grids < 6 months old change)
REBUILD        = False         # True -> move the existing store aside and start again (nothing is deleted)
AUDIT_SAMPLE   = 40            # blocks re-read from Drive by the audit (FULL_AUDIT reads all of them)
FULL_AUDIT     = False
MIN_FREE_GB    = 20.0

DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"                 # conus_zarr_engine.py lives here
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/prism_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine, names
shutil.copy(f"{CODE_DIR}/conus_zarr_engine.py", "/content/conus_zarr_engine.py")
sys.path.insert(0, "/content")
import importlib
import conus_zarr_engine as E
importlib.reload(E)
log = E.setup_logging("prism")

RES_CODE = {"800m": "30s", "4km": "25m"}[RESOLUTION]
STORE    = f"PRISM_{ELEMENT}_{RESOLUTION}_daily_CONUS.zarr"
run      = E.Run(f"PRISM_{ELEMENT}_{RESOLUTION}_daily", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)

# %%
# CELL 4: PRISM web service - quota guard, release dates, verified daily grids
import json, re, time, zipfile, threading
from datetime import date, datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import rasterio
from rasterio.io import MemoryFile

BASE  = "https://services.nacse.org/prism/data/get"
T0    = date.fromisoformat(START)
QUOTA = os.path.join(run.logs, "prism_requests.jsonl")
_qlock, _requests = threading.Lock(), {}
if os.path.exists(QUOTA):
    for _line in open(QUOTA):
        try:
            _e = json.loads(_line)
            _requests.setdefault(_e["url"], []).append(_e["ts"])
        except (ValueError, KeyError):
            pass


def quota_guard(url):
    """PRISM blocks a file for 24 h after its second download. Log every request to Drive BEFORE sending it,
    and refuse a third one within 24 h ourselves, so a crash can never make the notebook forget a request."""
    with _qlock:
        now = time.time()
        recent = [t for t in _requests.get(url, []) if t > now - 86400]
        if len(recent) >= 2:
            raise E.PipelineStop(f"{url} was requested twice in the last 24 h; PRISM would block it. Nothing is lost - "
                                 f"run again after {datetime.fromtimestamp(min(recent) + 86400, timezone.utc):%Y-%m-%d %H:%M} UTC.")
        _requests.setdefault(url, []).append(now)
        with open(QUOTA, "a") as f:
            f.write(json.dumps(dict(url=url, ts=now)) + "\n")
            f.flush()
            os.fsync(f.fileno())


def _get_text(url):
    last = None
    for attempt in range(1, 6):
        try:
            r = run.http.get(url, timeout=(30, 120))
            r.raise_for_status()
            return r.text
        except Exception as e:                                   # noqa: BLE001
            last = e
            time.sleep(10 * attempt)
    raise E.PipelineStop(f"PRISM's release-date service did not answer ({last}). Nothing is lost - run again later.")


def release_info(d0, d1):
    """{date: (release date, grid count 1-8)} for d0..d1 from one request to the release-date service.
    Release information starts in April 2014; earlier days are final (grid count 8 is assumed for them)."""
    if d1 < date(2014, 4, 1):
        return {d0 + timedelta(days=i): (None, 8) for i in range((d1 - d0).days + 1)}
    txt = _get_text(f"{BASE}/releaseDate/us/{RESOLUTION}/{ELEMENT}/{d0:%Y%m%d}/{d1:%Y%m%d}?json=true")
    try:
        rows = json.loads(txt)
    except ValueError:
        raise E.PipelineStop(f"release-date service: {txt[:200]!r}")
    out = {}
    for row in rows:
        if row and row[0]:
            d = date.fromisoformat(row[0])
            gc = int(row[3]) if len(row) > 3 and str(row[3]).strip().isdigit() else (8 if d < date(2014, 4, 1) else -1)
            out[d] = (row[1] or None, gc)
    return out


def latest_available():
    """The newest day PRISM has released. Asking past it returns 'Valid day ranges ... are 1 to N'."""
    d = E.utcnow().date()
    for _ in range(40):
        txt = _get_text(f"{BASE}/releaseDate/us/{RESOLUTION}/{ELEMENT}/{d:%Y%m%d}?json=true")
        m = re.search(r"Valid day ranges for the given month are 1 to (\d+)", txt)
        if m:
            d = d.replace(day=int(m.group(1)))
            continue
        try:
            rows = json.loads(txt)
            if rows and rows[0] and rows[0][1]:
                return d
        except ValueError:
            pass
        d -= timedelta(days=1)
    raise E.PipelineStop("Could not find PRISM's latest released day.")


def day_of(i):
    return T0 + timedelta(days=int(i))


def fetch_day(d):
    path = os.path.join(run.raw, f"prism_{ELEMENT}_us_{RES_CODE}_{d:%Y%m%d}.zip")
    run.download(f"{BASE}/us/{RESOLUTION}/{ELEMENT}/{d:%Y%m%d}", path, tries=2, resume=False,
                 magic=[b"PK\x03\x04"], polite_s=POLITE_S, before_request=quota_guard)
    return path


GRID = {}


def _same_grid(a, b, tol=1e-9):
    return (a["width"], a["height"], a["crs"], a["dtype"], a["nodata"], a["count"]) == \
        (b["width"], b["height"], b["crs"], b["dtype"], b["nodata"], b["count"]) and \
        all(abs(x - y) <= tol * max(1.0, abs(x)) for x, y in zip(a["transform"], b["transform"]))


def read_zip(path, d):
    """The day's grid from a PRISM zip, after proving the zip and the grid are what they must be."""
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        tifs = [n for n in names if n.lower().endswith(".tif")]
        if len(tifs) != 1 or f"{d:%Y%m%d}" not in tifs[0]:
            raise IOError(f"expected one GeoTIFF for {d}, found {tifs}")
        tif_bytes, info = None, ""
        for member in names:
            data = z.read(member)                              # single-pass CRC32 check of every member
            if member == tifs[0]:
                tif_bytes = data
            elif member.endswith(".info.txt"):
                info = data.decode("utf-8", "replace")
    with MemoryFile(tif_bytes) as mf, mf.open() as r:
        g = dict(width=r.width, height=r.height, transform=tuple(r.transform)[:6], crs=r.crs.to_wkt(),
                 dtype=r.dtypes[0], nodata=r.nodata, count=r.count)
        if GRID and not _same_grid(g, GRID):
            raise E.DataIntegrityError(f"{d}: grid differs from the first day's: {g} vs {GRID}")
        a = r.read(1)
    del tif_bytes
    valid = a != g["nodata"]
    if not valid.any():
        raise IOError(f"{d}: the grid holds no value")
    if not np.isfinite(a[valid]).all():
        raise E.DataIntegrityError(f"{d}: non-finite values in PRISM grid")
    if ELEMENT == "ppt" and float(a[valid].min()) < 0:
        raise E.DataIntegrityError(f"{d}: negative precipitation {a[valid].min()}")
    return a, g, info


def read_day(d):
    """Download (or reuse) and read one day; a zip that fails its checks is fetched once more."""
    p = fetch_day(d)
    try:
        return read_zip(p, d)
    except (IOError, zipfile.BadZipFile, rasterio.errors.RasterioIOError) as e:
        log.warning("%s failed its checks (%s) - downloading it again", os.path.basename(p), e)
        if os.path.exists(p):
            os.remove(p)
        return read_zip(fetch_day(d), d)


def probe_grid():
    """Read PRISM's grid metadata (cached on Drive so restarts never re-download T0 and burn PRISM's 24-h quota)."""
    gridf = os.path.join(run.logs, "prism_grid.json")
    if os.path.exists(gridf):
        with open(gridf) as f:
            g = json.load(f)
        g["transform"] = tuple(g["transform"])
    else:
        _, g, _ = read_day(T0)
        with open(gridf, "w") as f:
            json.dump(dict(g, transform=list(g["transform"])), f)
    GRID.update(g)
    a, b, c, dd, e, f = g["transform"]
    if b or dd or a <= 0 or e >= 0:
        raise E.DataIntegrityError(f"PRISM grid is not north-up: {g['transform']}")
    lon = c + a * (np.arange(g["width"]) + 0.5)
    lat = f + e * (np.arange(g["height"]) + 0.5)
    log.info("PRISM %s grid: %d x %d cells, %.6f deg, nodata %s", RESOLUTION, g["height"], g["width"], a, g["nodata"])
    return lat, lon


def load_block(block, need):
    s = block.sl("time")
    days = [day_of(i) for i in range(s.start, s.stop)]
    for old in os.listdir(run.raw):                            # zips of blocks written two blocks ago
        m = re.search(r"_(\d{8})\.zip$", old)
        if m and datetime.strptime(m.group(1), "%Y%m%d").date() < days[0] - timedelta(days=BLOCK_DAYS):
            os.remove(os.path.join(run.raw, old))
    rel = release_info(days[0], days[-1])
    out = np.empty((len(days), GRID["height"], GRID["width"]), GRID["dtype"])

    def one(k):
        out[k] = read_day(days[k])[0]

    with ThreadPoolExecutor(N_THREADS) as ex:
        list(ex.map(one, range(len(days))))
    gc = np.array([rel.get(d, (None, -1))[1] for d in days], "int8")
    arrays = {ELEMENT: out, "grid_count": gc}
    meta = dict(grid_count={d.isoformat(): int(c) for d, c in zip(days, gc)},
                release_date={d.isoformat(): rel.get(d, (None, -1))[0] for d in days})
    return {n: arrays[n] for n in need}, meta

# %%
# CELL 5: which re-released blocks to write again


def should_rewrite(stored, current):
    """Decide whether a block written earlier must be written again because PRISM re-released its days.

    stored  - {date ISO string: grid count when the block was written}  (from the ledger)
    current - {date ISO string: grid count PRISM reports now}           (from the release-date service)
    Grid counts run 1..8; PRISM revises a daily grid up to 8 times over six months, then it is final.
    Return True to rewrite the block.

    Policy: rewrite as soon as any day has a newer release than the one stored, so the store always holds PRISM's
    latest grids. A day PRISM does not report now (missing or -1) never triggers a rewrite; a day stored without a
    release number but reported now does, since what was stored cannot be shown to be current.
    """
    return any(c >= 1 and c > stored.get(d, -1) for d, c in current.items())


assert should_rewrite({"2026-11-01": 3, "2026-11-02": 8}, {"2026-11-01": 4, "2026-11-02": 8})        # newer release
assert not should_rewrite({"2026-11-01": 3}, {"2026-11-01": 3})                                     # unchanged
assert not should_rewrite({"2026-11-01": 3, "2026-11-02": 8}, {"2026-11-01": -1})                   # unknowns only
assert should_rewrite({"2026-11-01": -1}, {"2026-11-01": 5})                                         # stored unknown


def refresh_recent(store):
    """Ask PRISM about every block that still holds a non-final day and rewrite the ones should_rewrite picks."""
    stale = []
    for b in store.blocks([ELEMENT, "grid_count"]):
        rec = store.record(ELEMENT, b)
        if not rec or not rec.get("meta"):
            continue
        stored = rec["meta"].get("grid_count", {})
        if all(c >= 8 for c in stored.values()):
            continue
        s = b.sl("time")
        cur = release_info(day_of(s.start), day_of(s.stop - 1))
        current = {d.isoformat(): c for d, (_, c) in cur.items()}
        if should_rewrite(stored, current):
            stale += [store.vkey(ELEMENT, b), store.vkey("grid_count", b)]
    store.invalidate(stale, "PRISM re-released days of these blocks")

# %%
# CELL 6: build or resume the store, write every block
lat, lon = probe_grid()
end = date.fromisoformat(END) if END else latest_available()
n_days = (end - T0).days + 1
log.info("Record: %s to %s (%d days)", T0, end, n_days)

coords = {
    "time": (("time",), np.arange(n_days, dtype="int32"),
             dict(units=f"days since {T0} 00:00:00", calendar="standard", standard_name="time", axis="T",
                  long_name="PRISM day: the 24 h ending at 12:00 UTC on this date")),
    "lat": (("lat",), lat, dict(units="degrees_north", standard_name="latitude", axis="Y",
                                long_name="cell centre latitude (NAD83)")),
    "lon": (("lon",), lon, dict(units="degrees_east", standard_name="longitude", axis="X",
                                long_name="cell centre longitude (NAD83)")),
}
units = {"ppt": "mm", "tmin": "degC", "tmax": "degC", "tmean": "degC", "tdmean": "degC", "vpdmin": "hPa", "vpdmax": "hPa"}
variables = {
    ELEMENT: E.Var(("time", "lat", "lon"), GRID["dtype"], np.dtype(GRID["dtype"]).type(GRID["nodata"]),
                   shards=(BLOCK_DAYS, len(lat), len(lon)), chunks=(BLOCK_DAYS, 256, 256),
                   attrs=dict(units=units[ELEMENT], long_name=f"PRISM daily {ELEMENT} (AN, all networks)",
                              source="PRISM Climate Group, Oregon State University; values as distributed")),
    "grid_count": E.Var(("time",), "int8", np.int8(-1), shards=(BLOCK_DAYS,), chunks=(BLOCK_DAYS,),
                        attrs=dict(long_name="PRISM release number of the day's grid when it was stored (1-8; "
                                             "8 = final, after about six months); -1 = not reported")),
}
root_attrs = dict(
    title=f"PRISM daily {ELEMENT}, {RESOLUTION}, conterminous US",
    source=f"{BASE}/us/{RESOLUTION}/{ELEMENT}/<YYYYMMDD> (COG); release dates from {BASE}/releaseDate",
    institution="PRISM Climate Group, Oregon State University (producer); stored by the MSU GWR project",
    references="https://prism.oregonstate.edu ; Daly et al. 2008, Int. J. Climatol. 28, 2031-2064",
    crs_wkt=GRID["crs"], geotransform=list(GRID["transform"]), resolution=RESOLUTION,
    comment="Values as PRISM distributes them; nodata kept as stored. grid_count < 8 marks days PRISM may revise.",
    Conventions="CF-1.10",
)
store = E.ZarrStore(run, STORE)
store.define(coords, variables, root_attrs, rebuild=REBUILD)
if REFRESH_RECENT:
    refresh_recent(store)
store.run_phase([ELEMENT, "grid_count"], load_block, select="test" if TEST_MODE else None)

# %%
# CELL 7: audit (read back from Drive), completeness, status
problems = store.audit([[ELEMENT, "grid_count"]], sample=AUDIT_SAMPLE, full=FULL_AUDIT)
newest = latest_available()
if newest > end:
    problems.append(f"PRISM has released days up to {newest}; run the notebook again to extend the store")
store.set_attrs(processing_status="complete" if not problems else "partial",
                time_coverage_start=str(T0), time_coverage_end=str(end), audit_problems="; ".join(problems))
run.event("finished", problems=problems, totals=run.totals)
print("STATUS:", "complete" if not problems else "partial", *problems, sep="\n  ")

import xarray as xr
ds = xr.open_zarr(f"{OUT_DIR}/{STORE}", consolidated=False)
print(ds)
