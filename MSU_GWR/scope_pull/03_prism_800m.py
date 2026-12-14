"""prism_ppt_800m_daily_wells.nc - PRISM daily precipitation at 800 m (native) around every study well.

For each well the file holds the 5 x 5 block of 800 m cells that makes up the PRISM 4 km cell containing the well
(PRISM's 4 km grid nests exactly in its 800 m grid: same origin, 5x cell size), so the 4 km value used to build
RpSy is the block mean, and the well's own 800 m cell is marked by well_row / well_col. Every day from 1981-01-01
to the latest day PRISM has released; values as distributed (float32 mm, nodata -9999).

Each daily zip is checked (CRC of every member, one GeoTIFF for the day, the first day's grid/CRS/nodata, no
negative rain) and deleted after its piece is saved. PRISM blocks a file after two downloads in 24 h: every request
is logged before it is sent and a third request within 24 h stops the run instead.
"""
import json
import os
import random
import re
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

import netCDF4 as nc4
import numpy as np
import rasterio
from rasterio.io import MemoryFile

import ptx
from ptx import E

log, run, pieces = ptx.start("prism_800m", min_free_gb=5)
BASE, RES = "https://services.nacse.org/prism/data/get", "800m"
T0, BLOCK, THREADS, POLITE = date(1981, 1, 1), 32, 2, 1.0
QUOTA = os.path.join(ptx.WORK, "prism_800m", "prism_requests.jsonl")
_lock, _req = threading.Lock(), {}
if os.path.exists(QUOTA):
    for line in open(QUOTA):
        try:
            e = json.loads(line)
            if e.get("void"):                         # a request the server closed before answering
                _req.get(e["url"], []).remove(e["ts"])
            else:
                _req.setdefault(e["url"], []).append(e["ts"])
        except (ValueError, KeyError):
            pass
DROPPED = ("Connection aborted", "RemoteDisconnected", "ConnectionResetError", "NameResolutionError",
           "Failed to resolve", "NewConnectionError", "Connection refused", "Temporary failure in name resolution")
TRANSIENT = ("timed out", "Timeout", "Read timed out", "IncompleteRead", "Connection broken", "incomplete:",
             "ChunkedEncodingError", "SSLError", "ProtocolError", "429 Too Many Requests",
             "500 Server", "502 Server", "503 Server", "504 Server")
MAX_WAIT_S = float(os.environ.get("PRISM_MAX_WAIT_H", "14")) * 3600     # longest in-session wait for a quota window


class Deferred(Exception):
    """A day that cannot be fetched now (quota window, refusal page, repeated drops): its piece waits until `until`."""

    def __init__(self, url, until, why):
        super().__init__(f"{url[-8:]}: {why}")
        self.until = until


class Breaker:
    """Many failures in a row mean PRISM is down: pause 10 min; stop cleanly after 6 pauses without a success."""

    def __init__(self, limit=20, pause_s=600, max_pauses=6):
        self.limit, self.pause_s, self.max_pauses = limit, pause_s, max_pauses
        self.fails = self.pauses = 0
        self.lock = threading.Lock()

    def ok(self):
        with self.lock:
            self.fails = self.pauses = 0

    def fail(self):
        with self.lock:
            self.fails += 1
            if self.fails < self.limit:
                return
            self.fails, self.pauses = 0, self.pauses + 1
            if self.pauses > self.max_pauses:
                raise E.PipelineStop(f"PRISM failed {self.limit} times in a row {self.max_pauses} times; it seems down "
                                     f"- run again later (nothing is lost)")
            log.warning("PRISM failed %d times in a row - pausing %d min (pause %d of %d)", self.limit,
                        self.pause_s // 60, self.pauses, self.max_pauses)
            time.sleep(self.pause_s)


BREAKER = Breaker()


def void(url):
    """The server closed the connection before sending anything: not a download, so it does not count."""
    with _lock:
        if not _req.get(url):
            return
        ts = _req[url].pop()
        with open(QUOTA, "a") as f:
            f.write(json.dumps(dict(url=url, ts=ts, void=True)) + "\n")
            f.flush()
            os.fsync(f.fileno())


def fetch(url, path):
    """A complete, verified zip in `path`, or Deferred. Dropped before any reply: not counted, retried with backoff.
    Stalled / broken / partial / 429 / 5xx: counted, retried (guard() never lets a third request through in 24 h). A
    refusal page instead of a zip: PRISM has blocked the file, so the day waits 24 h."""
    for attempt in range(1, 7):
        try:
            got = run.download(url, path, tries=1, resume=False, magic=[b"PK\x03\x04"], polite_s=POLITE,
                               before_request=guard)
            BREAKER.ok()
            return got
        except E.PipelineStop as e:
            msg = str(e)
            if any(s in msg for s in DROPPED):
                void(url)
                log.info("%s: connection dropped before any reply (attempt %d) - not counted, retrying",
                         os.path.basename(path), attempt)
            elif "not the expected file type" in msg:
                raise Deferred(url, time.time() + 86400, "PRISM sent a page instead of the zip (file blocked)")
            elif any(s in msg for s in TRANSIENT):
                log.info("%s: %s (attempt %d) - counted, retrying", os.path.basename(path), msg[-80:], attempt)
            else:
                raise
            BREAKER.fail()
            time.sleep(min(300, 20 * 2 ** attempt) * random.uniform(0.8, 1.2))
    raise Deferred(url, time.time() + 3600, "6 failed attempts")


def guard(url):
    with _lock:
        now = time.time()
        recent = [t for t in _req.get(url, []) if t > now - 86400]
        if len(recent) >= 2:
            raise Deferred(url, min(recent) + 86400 + 60, "requested twice in 24 h")
        _req.setdefault(url, []).append(now)
        with open(QUOTA, "a") as f:
            f.write(json.dumps(dict(url=url, ts=now)) + "\n")
            f.flush()
            os.fsync(f.fileno())


def release(d0, d1):
    # PRISM releaseDate metadata starts April 2014; earlier days are final (grid_count = 8).
    if d1 < date(2014, 4, 1):
        return {d0 + timedelta(days=i): 8 for i in range((d1 - d0).days + 1)}
    last_err = None
    for attempt in range(1, 5):
        r = ptx.get(run, f"{BASE}/releaseDate/us/{RES}/ppt/{d0:%Y%m%d}/{d1:%Y%m%d}", dict(json="true"))
        if r is not None:
            try:
                rows = r.json()
                out = {}
                for row in rows:
                    if row and row[0]:
                        d = date.fromisoformat(row[0])
                        out[d] = int(row[3]) if len(row) > 3 and str(row[3]).strip().isdigit() else (8 if d < date(2014, 4, 1) else -1)
                return out
            except (ValueError, KeyError, TypeError) as e:
                last_err = f"{e} ({r.text[:120]!r})"
        else:
            last_err = "HTTP 404"
        time.sleep(10 * attempt)
    raise E.PipelineStop(f"PRISM releaseDate failed for {d0}..{d1}: {last_err}")


def latest():
    d = E.utcnow().date()
    for _ in range(40):
        r = ptx.get(run, f"{BASE}/releaseDate/us/{RES}/ppt/{d:%Y%m%d}", dict(json="true"))
        if r is None:
            d -= timedelta(days=1)
            continue
        t = r.text
        m = re.search(r"Valid day ranges for the given month are 1 to (\d+)", t)
        if m:
            d = d.replace(day=int(m.group(1)))
            continue
        try:
            rows = json.loads(t)
            if rows and rows[0] and rows[0][1]:
                return d
        except ValueError:
            pass
        d -= timedelta(days=1)
    raise E.PipelineStop("PRISM's latest released day not found")


GRID = {}


def _same_grid(a, b, tol=1e-9):
    return (a["w"], a["h"], a["crs"], a["dt"], a["nd"]) == (b["w"], b["h"], b["crs"], b["dt"], b["nd"]) and \
        all(abs(x - y) <= tol * max(1.0, abs(x)) for x, y in zip(a["t"], b["t"]))


def read_day(d):
    path = os.path.join(run.raw, f"prism_ppt_us_30s_{d:%Y%m%d}.zip")
    for attempt in (1, 2):
        fetch(f"{BASE}/us/{RES}/ppt/{d:%Y%m%d}", path)
        try:
            # Single-pass CRC check of all zip members + read GeoTIFF straight from RAM (no double unzip / temp files)
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                tifs = [n for n in names if n.lower().endswith(".tif")]
                if len(tifs) != 1 or f"{d:%Y%m%d}" not in tifs[0]:
                    raise IOError(f"unexpected members {tifs}")
                tif_bytes = None
                for member in names:
                    data = z.read(member)                       # verifies each member's CRC32 once
                    if member == tifs[0]:
                        tif_bytes = data
            with MemoryFile(tif_bytes) as mf, mf.open() as r:
                g = dict(w=r.width, h=r.height, t=tuple(r.transform)[:6], crs=r.crs.to_wkt(), dt=r.dtypes[0], nd=r.nodata)
                a = r.read(1)
            del tif_bytes
            break
        except (IOError, zipfile.BadZipFile, rasterio.errors.RasterioIOError) as e:
            log.warning("%s failed its checks (%s)%s", os.path.basename(path), e, " - fetching again" if attempt == 1 else "")
            if os.path.exists(path):
                os.remove(path)
            if attempt == 2:
                raise Deferred(path, time.time() + 86400, "zip unreadable twice")
    if GRID and not _same_grid(g, GRID):
        raise E.DataIntegrityError(f"{d}: grid differs from the first day's ({g} vs {GRID})")
    valid = a != g["nd"]
    if not valid.any() or not np.isfinite(a[valid]).all() or float(a[valid].min()) < 0:
        raise E.DataIntegrityError(f"{d}: empty grid, non-finite values, or negative precipitation")
    return a, g, path


def piece_done(key, i0, i1):
    if not pieces.done(key):
        return False
    meta = pieces.index[key].get("meta") or {}
    want_first, want_last = str(T0 + timedelta(days=i0)), str(T0 + timedelta(days=i1 - 1))
    return meta.get("first") == want_first and meta.get("last") == want_last


# ---- grid and the 5x5 blocks ------------------------------------------------------------------------------------
w = ptx.wells()
end = latest()
n = (end - T0).days + 1
keys = [(f"d{k:05d}", k * BLOCK, min(n, (k + 1) * BLOCK)) for k in range((n + BLOCK - 1) // BLOCK)]
GRIDF = os.path.join(ptx.WORK, "prism_800m", "prism_grid.json")
if os.path.exists(GRIDF):                                 # never re-download a day just to learn the grid
    with open(GRIDF) as f:
        GRID.update(json.load(f))
    GRID["t"] = tuple(GRID["t"])
else:                                                     # the first day still needed: its zip is reused by its piece
    first = next((i0 for k, i0, i1 in keys if not piece_done(k, i0, i1)), 0)
    _, g0, _ = read_day(T0 + timedelta(days=first))
    GRID.update(g0)
    with open(GRIDF, "w") as f:
        json.dump(dict(g0, t=list(g0["t"])), f)
g0 = GRID
dx, _, x0, _, dy, y0 = g0["t"]
if abs(dx * 5 - 1 / 24) > 1e-9 or abs(-dy * 5 - 1 / 24) > 1e-9:
    raise E.DataIntegrityError(f"800 m grid step {dx} is not 1/120 degree")
r8 = np.floor((y0 - w["lat"]) / -dy).astype(int)
c8 = np.floor((w["lon"] - x0) / dx).astype(int)
r0, c0 = (r8 // 5) * 5, (c8 // 5) * 5                    # first 800 m row/col of the enclosing 4 km cell
if (r0 < 0).any() or (c0 < 0).any() or (r0 + 5 > g0["h"]).any() or (c0 + 5 > g0["w"]).any():
    raise E.DataIntegrityError("a well's 4 km block falls outside the PRISM grid")
RR = r0[:, None] + np.arange(5)[None, :]                  # (well, 5)
CC = c0[:, None] + np.arange(5)[None, :]
log.info("%d wells, %s to %s (%d days, %d pieces), %d pieces done", len(r8), T0, end, n, len(keys),
         sum(piece_done(*k) for k in keys))

def do_piece(key, i0, i1):
    days = [T0 + timedelta(days=i) for i in range(i0, i1)]
    rel = release(days[0], days[-1])
    out = np.empty((len(r8), len(days), 5, 5), "float32")

    def one(k):
        a, _, p = read_day(days[k])
        out[:, k] = a[RR[:, :, None], CC[:, None, :]]
        return p

    with ThreadPoolExecutor(THREADS) as ex:           # a Deferred day is raised here after the other days finish,
        paths = list(ex.map(one, range(len(days))))   # so their zips stay cached for the retry
    gc = np.array([rel.get(d, -1) for d in days], "int8")
    pieces.save(key, dict(ppt=out, grid_count=gc), dict(first=str(days[0]), last=str(days[-1])))
    for p in paths:
        if os.path.exists(p):
            os.remove(p)
    log.info("piece %s (%s..%s) saved; min grid_count %d", key, days[0], days[-1], gc.min())


todo = [k for k in keys if not piece_done(*k)]
did_work = bool(todo)
waiting = {}                                           # piece -> time its blocked day may be fetched again
while todo or waiting:
    if todo:
        k = todo.pop(0)
    else:
        k = min(waiting, key=waiting.get)
        wait = waiting.pop(k) - time.time()
        if wait > MAX_WAIT_S:
            waiting[k] = time.time() + wait
            raise E.PipelineStop(f"{len(waiting)} piece(s) wait for PRISM's 24-h window (next at "
                                 f"{datetime.fromtimestamp(min(waiting.values())):%Y-%m-%d %H:%M}); run again then")
        if wait > 0:
            log.info("waiting %.1f h for PRISM's window on piece %s (%d piece(s) set aside)", wait / 3600, k[0],
                     len(waiting) + 1)
            time.sleep(wait)
    try:
        do_piece(*k)
    except Deferred as d:
        waiting[k] = d.until
        log.warning("piece %s set aside until %s: %s", k[0], datetime.fromtimestamp(d.until).strftime("%m-%d %H:%M"), d)

# ---- the NetCDF ----------------------------------------------------------------------------------------------------
final = os.path.join(ptx.OUT, "prism_ppt_800m_daily_wells.nc")
if not did_work and os.path.exists(final):
    try:
        with nc4.Dataset(final) as ds:
            if (len(ds.dimensions["well"]) == len(r8) and len(ds.dimensions["time"]) == n
                    and getattr(ds, "time_coverage_end", "") == str(end)):
                log.info("%s is already up to date through %s; skipping rewrite", final, end)
                raise SystemExit(0)
    except SystemExit:
        raise
    except Exception:                                     # noqa: BLE001 - unreadable/old file, rebuild it
        pass

lat5 = y0 + dy * (RR + 0.5)
lon5 = x0 + dx * (CC + 0.5)
coords = dict(ptx.well_coords(w),
              time=(("time",), np.arange(n, dtype="int32"),
                    dict(units=f"days since {T0} 00:00:00", calendar="standard", standard_name="time",
                         long_name="PRISM day: the 24 h ending at 12:00 UTC on this date")),
              cell_lat=(("well", "y5"), lat5, dict(units="degrees_north", long_name="800 m cell centre latitude")),
              cell_lon=(("well", "x5"), lon5, dict(units="degrees_east", long_name="800 m cell centre longitude")),
              prism_row0=(("well",), r0.astype("int32"), dict(long_name="first 800 m row of the block in PRISM's grid")),
              prism_col0=(("well",), c0.astype("int32"), dict(long_name="first 800 m column of the block")),
              well_row=(("well",), (r8 - r0).astype("int8"), dict(long_name="row of the well's own 800 m cell in the block")),
              well_col=(("well",), (c8 - c0).astype("int8"), dict(long_name="column of the well's own 800 m cell")))
variables = {"ppt": dict(dims=("well", "time", "y5", "x5"), dtype="float32", fill=np.float32(-9999.0),
                         chunks=(64, 366, 5, 5),
                         attrs=dict(units="mm", long_name="PRISM daily precipitation, 800 m (AN)",
                                    comment="5x5 800 m cells = the PRISM 4 km cell containing the well; "
                                            "4 km value = mean over (y5, x5)")),
             "grid_count": dict(dims=("time",), dtype="int8", fill=np.int8(-1),
                                attrs=dict(long_name="PRISM release number of the grid when read (8 = final)"))}
placements = [(k, {"ppt": (slice(None), slice(i0, i1)), "grid_count": (slice(i0, i1),)}) for k, i0, i1 in keys]
ptx.write_nc(final,
             dict(well=len(r8), time=n, y5=5, x5=5), coords, variables, placements, pieces,
             dict(title="PRISM daily precipitation (800 m) around the study wells",
                  source=f"{BASE}/us/800m/ppt/<YYYYMMDD> (PRISM Climate Group, Oregon State University)",
                  crs_wkt=GRID["crs"], time_coverage_start=str(T0), time_coverage_end=str(end)))
