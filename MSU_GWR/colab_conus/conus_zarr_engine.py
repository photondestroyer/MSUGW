"""Shared engine for the CONUS zarr notebooks (MSU GWR rainfall-recharge project).

One notebook per product writes ONE zarr v3 store on Google Drive, holding the product on its native grid for its
whole record. This module is the part every notebook shares:

* Run            paths, logging, a free-disk floor, JSON-lines logs on Drive (fsync'd, survive a dead runtime).
* Run.download   resumable HTTP download, verified by size (Content-Length / Content-Range), unchanged ETag
                 (If-Range), optional MD5 and leading magic bytes; atomic rename into place.
* verified_copy  copy to Drive under a temporary name, re-read after the FUSE mount settles, compare size + MD5,
                 then rename over the target. A runtime that dies mid-copy leaves the previous good file.
* ZarrStore      a zarr v3 store whose arrays are sharded so that ONE SHARD = ONE BLOCK (e.g. 32 days x the whole
                 grid). A block is written to a local copy of the store, its shard files are copied to Drive
                 (verified) and deleted locally, and only then is it entered in the ledger together with a CRC32
                 of every array as read from the source. Scratch therefore never holds more than one block, and
                 re-running skips every block whose ledger entry and Drive file agree.
* ZarrStore.audit  reads blocks back FROM DRIVE and recomputes the CRC32s: a match proves the bytes on Drive
                 decode to exactly what was read from the source.

Values are never converted: native dtype, the provider's fill / nodata value, and scale_factor / add_offset kept
as attributes for packed integers. Open a finished store with
    xr.open_zarr(path, consolidated=False)
"""
from __future__ import annotations

import hashlib
import itertools
import json
import logging
import math
import os
import random
import shutil
import threading
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np
import requests
import zarr
from zarr.codecs import BloscCodec

log = logging.getLogger("conus")
ENGINE_VERSION = "2026-12-06"


class PipelineStop(RuntimeError):
    """Clean stop: everything on Drive is consistent; run the notebook again to resume."""


class DataIntegrityError(RuntimeError):
    """Something that must never reach the store was detected."""


def setup_logging(name):
    # force=True: Colab installs its own root handler, so a plain basicConfig() would show nothing.
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s",
                        datefmt="%H:%M:%S", force=True)
    for n in ("urllib3", "rasterio", "earthaccess", "fsspec", "h5py", "asyncio", "numcodecs", "zarr", "aiohttp"):
        logging.getLogger(n).setLevel(logging.WARNING)
    return logging.getLogger(name)


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)      # naive UTC everywhere


def iso(dt=None):
    return (dt or utcnow()).strftime("%Y-%m-%dT%H:%M:%SZ")


def human(n):
    n = float(n)
    for u in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} PB"


def md5sum(path, block=16 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def crc32(arr):
    """CRC32 of an array's values in C order (the fingerprint stored in the ledger and checked by audit)."""
    return zlib.crc32(np.ascontiguousarray(arr).view(np.uint8).reshape(-1))


# =====================================================================================================================
# Run: paths, logs, disk floor, verified copies and downloads
# =====================================================================================================================
class Run:
    def __init__(self, name, drive_dir, scratch, *, min_free_gb=20.0, disk_path=None, max_wait_s=2 * 3600,
                 user_agent="MSU-GWR CONUS zarr notebooks (python-requests; research use)", http_pool=16):
        self.name = name
        self.drive_dir = drive_dir                       # durable: the store and its logs
        self.scratch = scratch                           # fast and disposable
        self.logs = os.path.join(drive_dir, f"{name}_logs")
        self.raw = os.path.join(scratch, "raw")          # downloaded source files, deleted after use
        for d in (drive_dir, self.logs, scratch, self.raw):
            os.makedirs(d, exist_ok=True)
        # scratch, Drive's upload cache and /content share one disk on Colab: watch the scratch filesystem
        self.min_free_gb, self.disk_path, self.max_wait_s = min_free_gb, disk_path or scratch, max_wait_s
        self._log_lock, self._drive_lock = threading.Lock(), threading.Lock()
        self.http = requests.Session()
        self.http.headers["User-Agent"] = user_agent
        ad = requests.adapters.HTTPAdapter(pool_connections=http_pool, pool_maxsize=http_pool)
        self.http.mount("https://", ad)
        self.http.mount("http://", ad)
        self.totals = {}
        self.t0 = time.time()

    # ---------- JSON-lines logs on Drive ----------
    def event(self, kind, **kw):
        line = json.dumps(dict(kind=kind, t=iso(), **kw), default=str) + "\n"
        with self._log_lock, open(os.path.join(self.logs, "events.jsonl"), "a") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())

    def count(self, key, n=1):
        with self._log_lock:
            self.totals[key] = self.totals.get(key, 0) + n

    # ---------- disk floor ----------
    def free_gb(self):
        return shutil.disk_usage(self.disk_path).free / 1024 ** 3

    def ensure_disk(self, context="", extra_gb=0.0):
        """Block until min_free_gb + extra_gb is free. A shortfall normally means Drive's local upload cache is
        still draining, so wait for it rather than fail; give up cleanly (resumable) after max_wait_s."""
        need, t0, warned = self.min_free_gb + max(0.0, extra_gb), time.time(), False
        while True:
            free = self.free_gb()
            if free >= need:
                if warned:
                    log.info("Disk OK again: %.1f GB free", free)
                return free
            if not warned:
                warned = True
                log.warning("LOW DISK %.1f < %.1f GB (%s) - waiting for Drive to upload", free, need, context)
            if time.time() - t0 > self.max_wait_s:
                raise PipelineStop(f"Free space stayed below {need:.1f} GB for {self.max_wait_s // 60} min "
                                   f"({context}). Nothing is lost - re-run to resume.")
            time.sleep(60)

    # ---------- verified copies to / from Drive ----------
    def verified_copy(self, src, dst, tries=3, settle=None):
        """Copy src to dst under a temporary name, re-read it, compare size + MD5, then rename over dst.
        Returns (size, md5)."""
        if os.path.abspath(src) == os.path.abspath(dst):
            raise ValueError(f"verified_copy: source and destination are the same file ({src})")
        on_drive = os.path.abspath(dst).replace("\\", "/").startswith("/content/drive/")
        if settle is None:
            settle = (0.5, 2, 5, 10, 20) if on_drive else (0,)
        size = os.path.getsize(src)
        want = None
        tmp = dst + ".tmp"
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        last = None
        with self._drive_lock:
            self.ensure_disk("Drive copy", extra_gb=size / 1024 ** 3)       # FUSE caches the upload locally
            for attempt in range(1, tries + 1):
                try:
                    h = hashlib.md5()
                    copied = 0
                    with open(src, "rb") as fs, open(tmp, "wb") as fd:
                        for chunk in iter(lambda: fs.read(16 << 20), b""):
                            h.update(chunk)
                            fd.write(chunk)
                            copied += len(chunk)
                        fd.flush()
                        os.fsync(fd.fileno())
                    if copied != size:
                        raise IOError(f"source size changed during copy ({copied} vs {size})")
                    if want is None:
                        want = h.hexdigest()
                    elif h.hexdigest() != want:
                        raise IOError("source MD5 changed during copy")
                    for wait in settle:                 # a just-closed FUSE file can return stale bytes
                        if wait:
                            time.sleep(wait)
                        try:
                            if os.path.getsize(tmp) == size and md5sum(tmp) == want:
                                os.replace(tmp, dst)
                                self.count("bytes_to_drive", size)
                                return size, want
                        except OSError as e:
                            last = e
                    raise IOError("size or MD5 differs after the copy settled")
                except Exception as e:                  # noqa: BLE001 - every failure is retried, then reported
                    last = e
                    log.warning("Drive copy of %s, attempt %d/%d: %s", os.path.basename(src), attempt, tries, e)
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
                    time.sleep(10 * attempt)
        raise PipelineStop(f"Drive copy of {src} failed after {tries} attempts ({last}). Nothing is lost - re-run.")

    def fetch_from_drive(self, src, dst):
        """Bring a Drive file to scratch (size-checked, atomic)."""
        size = os.path.getsize(src)
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        tmp = dst + ".part"
        shutil.copyfile(src, tmp)
        if os.path.getsize(tmp) != size:
            os.remove(tmp)
            raise IOError(f"copy of {src} from Drive is incomplete")
        os.replace(tmp, dst)

    # ---------- verified HTTP download ----------
    def download(self, url, dest, *, tries=5, expect_size=None, expect_md5=None, magic=None, resume=True,
                 polite_s=0.0, timeout=(30, 300), before_request=None):
        """Download url to dest and prove it is complete: size equals the server's Content-Length (or the total of
        Content-Range when resuming) and expect_size if given; a resumed transfer uses If-Range so a file changed
        on the server is sent whole instead of spliced; optional MD5 and leading magic bytes. Returns a dict with
        size, etag and last_modified. before_request(url) is called before every request (PRISM's quota guard)."""
        part, tagf = dest + ".part", dest + ".etag"
        if os.path.exists(dest) and (expect_size is None or os.path.getsize(dest) == expect_size) \
                and (expect_md5 is None or md5sum(dest) == expect_md5):
            return dict(size=os.path.getsize(dest), etag=None, last_modified=None, cached=True)
        last = None
        for attempt in range(1, tries + 1):
            try:
                have = os.path.getsize(part) if (resume and os.path.exists(part)) else 0
                hdr = {}
                if have:
                    hdr["Range"] = f"bytes={have}-"
                    if os.path.exists(tagf):
                        hdr["If-Range"] = open(tagf).read().strip()
                if before_request:
                    before_request(url)
                with self.http.get(url, headers=hdr, stream=True, timeout=timeout) as r:
                    if r.status_code == 200:
                        have = 0
                        total = int(r.headers["Content-Length"]) if "Content-Length" in r.headers else None
                    elif r.status_code == 206:
                        cr = r.headers.get("Content-Range", "")
                        # Expect "bytes <start>-<end>/<total>" with start == have
                        if not cr.startswith("bytes ") or "/" not in cr or "-" not in cr:
                            raise IOError(f"malformed Content-Range: {cr!r}")
                        span, tot_s = cr[6:].split("/", 1)
                        c_start = int(span.split("-", 1)[0])
                        if c_start != have:
                            for fp in (part, tagf):
                                if os.path.exists(fp):
                                    os.remove(fp)
                            raise IOError(f"Content-Range start {c_start} != local offset {have}")
                        total = None if tot_s == "*" else int(tot_s)
                    elif r.status_code == 416 and have:
                        for fp in (part, tagf):
                            if os.path.exists(fp):
                                os.remove(fp)
                        raise IOError("HTTP 416 Range Not Satisfiable (stale .part removed)")
                    else:
                        r.raise_for_status()
                        raise IOError(f"unexpected HTTP {r.status_code}")
                    etag, lm = r.headers.get("ETag", ""), r.headers.get("Last-Modified", "")
                    if etag:
                        with open(tagf, "w") as f:
                            f.write(etag)
                    if total:
                        self.ensure_disk(f"download {os.path.basename(dest)}", extra_gb=(total - have) / 1024 ** 3)
                    with open(part, "ab" if have else "wb") as f:
                        for chunk in r.iter_content(chunk_size=8 << 20):
                            if chunk:
                                f.write(chunk)
                        f.flush()
                        os.fsync(f.fileno())
                size = os.path.getsize(part)
                if total is not None and size != total:
                    raise IOError(f"incomplete: {size} of {total} bytes")
                if expect_size is not None and size != expect_size:
                    for fp in (part, tagf):
                        if os.path.exists(fp):
                            os.remove(fp)
                    raise IOError(f"size {size} differs from the expected {expect_size}")
                if magic:
                    with open(part, "rb") as f:
                        head = f.read(8)
                    if not any(head.startswith(m) for m in magic):
                        for fp in (part, tagf):
                            if os.path.exists(fp):
                                os.remove(fp)
                        raise IOError(f"not the expected file type (starts with {head[:4]!r})")
                if expect_md5 and md5sum(part) != expect_md5:
                    for fp in (part, tagf):
                        if os.path.exists(fp):
                            os.remove(fp)
                    raise IOError("MD5 differs from the published checksum")
                os.replace(part, dest)
                if os.path.exists(tagf):
                    os.remove(tagf)
                self.count("bytes_downloaded", size)
                return dict(size=size, etag=etag, last_modified=lm, cached=False)
            except PipelineStop:
                raise
            except (requests.RequestException, IOError, OSError, KeyError, ValueError) as e:
                last = e
                log.warning("download %s attempt %d/%d: %s", os.path.basename(dest), attempt, tries, str(e)[:200])
                time.sleep(min(120, 5 * 2 ** attempt))
            finally:
                if polite_s:
                    time.sleep(polite_s)
        raise PipelineStop(f"{url} could not be downloaded after {tries} attempts ({last}). "
                           f"Nothing is lost - re-run to resume.")


# =====================================================================================================================
# ZarrStore: one sharded zarr v3 store, written block by block, mirrored to Drive with a ledger
# =====================================================================================================================
@dataclass
class Var:
    """One data variable. shards = the block shape (one shard per block); chunks = the inner chunk shape
    (each shard dimension must be a multiple of it). fill = the provider's fill / nodata value as stored."""
    dims: tuple
    dtype: str
    fill: object
    shards: tuple
    chunks: tuple
    attrs: dict = field(default_factory=dict)
    clevel: int = 5


@dataclass(frozen=True)
class Block:
    index: tuple            # shard index along the block dims
    slices: tuple           # ((dim, start, stop), ...) for every block dim

    @property
    def key(self):
        return ",".join(f"{d}={i}" for (d, _, _), i in zip(self.slices, self.index)) or "all"

    def sl(self, dim):
        for d, a, b in self.slices:
            if d == dim:
                return slice(a, b)
        return None


def _codecs(v):
    return [BloscCodec(cname="zstd", clevel=v.clevel, shuffle="bitshuffle")]


class ZarrStore:
    def __init__(self, run, name, extendable=("time",)):
        self.run, self.name = run, name
        self.local = os.path.join(run.scratch, name)
        self.drive = os.path.join(run.drive_dir, name)
        self.ledger_path = os.path.join(run.logs, "ledger.jsonl")
        self.extendable = tuple(extendable)
        self.vars, self.dim_len = {}, {}
        self._index = {}
        self._read_ledger()

    # ---------- ledger ----------
    def _apply_ledger_entry(self, e):
        if e.get("invalidated"):
            for k in e["invalidated"]:
                self._index.pop(k, None)
            return
        for k, rec in e.get("vars", {}).items():
            self._index[k] = dict(rec, meta=e.get("meta"), t=e.get("t"))

    def _read_ledger(self):
        """{var|block-key: record}; a later line wins, an 'invalidated' line removes the key."""
        self._index = {}
        if not os.path.exists(self.ledger_path):
            return
        with open(self.ledger_path) as f:
            for n, line in enumerate(f, 1):
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    log.warning("ledger line %d is unreadable (a runtime died mid-write?) - ignored", n)
                    continue
                self._apply_ledger_entry(e)

    def _append_ledger(self, entry):
        with open(self.ledger_path, "a") as f:
            f.write(json.dumps(entry, default=str) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self._apply_ledger_entry(entry)

    def invalidate(self, keys, reason):
        keys = [k for k in keys if k in self._index]
        if keys:
            self._append_ledger(dict(invalidated=keys, reason=reason, t=iso()))
            log.info("Marked %d block(s) to be written again: %s", len(keys), reason)

    @staticmethod
    def vkey(var, block):
        return f"{var}|{block.key}"

    def record(self, var, block):
        return self._index.get(self.vkey(var, block))

    def done(self, var, block):
        rec = self.record(var, block)
        if rec is None:
            return False
        path = os.path.join(self.drive, rec["file"])
        if rec["size"] == 0:                                  # all-fill block: zarr keeps no shard file
            return not os.path.exists(path)
        return os.path.exists(path) and os.path.getsize(path) == rec["size"]

    # ---------- schema ----------
    def define(self, coords, variables, attrs, rebuild=False):
        """coords: {name: (dims, values, attrs)} - every dimension needs a 1-D coordinate of the same name;
        variables: {name: Var}. Creates the store locally and on Drive, or - if it is already on Drive - checks the
        schema matches, brings its metadata to scratch, grows extendable dims and adds new variables."""
        for d, (dims, vals, _) in coords.items():
            if tuple(dims) == (d,):
                self.dim_len[d] = len(vals)
        for n, v in variables.items():
            missing = [d for d in v.dims if d not in self.dim_len]
            if missing:
                raise DataIntegrityError(f"{n}: dimension(s) {missing} have no 1-D coordinate")
            if len(v.shards) != len(v.dims) or len(v.chunks) != len(v.dims):
                raise DataIntegrityError(f"{n}: shards/chunks must have one entry per dimension")
            v.shape = tuple(self.dim_len[d] for d in v.dims)
            # a shard that spans a whole axis is rounded up to whole chunks (zarr needs shard % chunk == 0)
            v.shards = tuple(math.ceil(m / c) * c if s >= m else s for s, c, m in zip(v.shards, v.chunks, v.shape))
            if any(s % c for s, c in zip(v.shards, v.chunks)):
                raise DataIntegrityError(f"{n}: shard {v.shards} is not a multiple of chunk {v.chunks}")
        self.vars = dict(variables)

        on_drive = os.path.exists(os.path.join(self.drive, "zarr.json"))
        if on_drive and rebuild:
            stamp = utcnow().strftime("%Y%m%dT%H%M%S")
            os.rename(self.drive, f"{self.drive}.old-{stamp}")
            if os.path.exists(self.ledger_path):
                os.rename(self.ledger_path, f"{self.ledger_path}.old-{stamp}")
            self._read_ledger()
            log.warning("REBUILD: the previous store was moved aside to %s.old-%s (nothing deleted)", self.name, stamp)
            on_drive = False
        if os.path.exists(self.local):
            shutil.rmtree(self.local)                         # the scratch copy is rebuilt from Drive every run
        if on_drive:
            self._pull_metadata(coords)
            self._reconcile(coords, attrs)
        else:
            self._create(coords, attrs)
            self._push_all()
        log.info("Store %s: %s", self.name, ", ".join(f"{n}{self.vars[n].shape}" for n in self.vars))

    def _create(self, coords, attrs):
        root = zarr.open_group(self.local, mode="w", zarr_format=3)
        root.attrs.update(dict(attrs, engine_version=ENGINE_VERSION, date_created=iso(), processing_status="partial"))
        for n, (dims, vals, a) in coords.items():
            self._write_coord(root, n, dims, vals, a)
        for n, v in self.vars.items():
            self._create_var(root, n, v)

    @staticmethod
    def _write_coord(root, name, dims, vals, a):
        vals = np.asarray(vals)
        arr = root.create_array(name, shape=vals.shape, dtype=vals.dtype, chunks=vals.shape or None,
                                dimension_names=list(dims), attributes=dict(a), overwrite=True,
                                compressors=[BloscCodec(cname="zstd", clevel=5, shuffle="shuffle")])
        arr[...] = vals

    @staticmethod
    def _create_var(root, name, v):
        a = dict(v.attrs)
        if v.fill is not None:
            a["_FillValue"] = v.fill.item() if isinstance(v.fill, np.generic) else v.fill   # what xarray masks
        root.create_array(name, shape=v.shape, dtype=v.dtype, chunks=v.chunks, shards=v.shards,
                          fill_value=v.fill, dimension_names=list(v.dims), attributes=a,
                          compressors=_codecs(v), overwrite=True)

    def _push_all(self):
        for dirpath, _, files in os.walk(self.local):
            for fn in files:
                src = os.path.join(dirpath, fn)
                self.run.verified_copy(src, os.path.join(self.drive, os.path.relpath(src, self.local)))

    def _push(self, rels):
        for rel in rels:
            self.run.verified_copy(os.path.join(self.local, rel), os.path.join(self.drive, rel))

    def _pull_metadata(self, coords):
        """Every zarr.json, plus the (small) coordinate arrays, from Drive to scratch."""
        for dirpath, _, files in os.walk(self.drive):
            rel_dir = os.path.relpath(dirpath, self.drive)
            top = rel_dir.split(os.sep)[0]
            for fn in files:
                if fn.endswith(".tmp"):
                    continue
                if fn == "zarr.json" or top in coords:
                    rel = os.path.normpath(os.path.join(rel_dir, fn))
                    self.run.fetch_from_drive(os.path.join(dirpath, fn), os.path.join(self.local, rel))

    def _reconcile(self, coords, attrs):
        root = zarr.open_group(self.local, mode="r+", zarr_format=3)
        changed, grow = set(), {}
        for n, (dims, vals, a) in coords.items():
            vals = np.asarray(vals)
            if n not in root:
                self._write_coord(root, n, dims, vals, a)
                changed.add(n)
                continue
            old = root[n][...]
            if old.shape == vals.shape and np.array_equal(old, vals):
                continue
            d = dims[0] if len(dims) == 1 else None
            if d in self.extendable and len(vals) > len(old) and np.array_equal(vals[:len(old)], old):
                grow[d] = (len(old), len(vals))
                self._write_coord(root, n, dims, vals, a)
                changed.add(n)
            else:
                raise DataIntegrityError(f"coordinate '{n}' differs from the store on Drive. The grid or record of the "
                                         f"source changed; set REBUILD = True to start a new store (the old one is "
                                         f"kept), or use another store name.")
        for n, v in self.vars.items():
            if n not in root:
                self._create_var(root, n, v)
                changed.add(n)
                log.info("Added the new variable %s to the store", n)
                continue
            z = root[n]
            same = (tuple(z.metadata.dimension_names) == tuple(v.dims) and np.dtype(z.dtype) == np.dtype(v.dtype)
                    and tuple(z.shards or z.chunks) == tuple(v.shards) and tuple(z.chunks) == tuple(v.chunks))
            if not same:
                raise DataIntegrityError(f"variable '{n}' on Drive has another layout (dims/dtype/shards/chunks) than "
                                         f"this notebook defines; set REBUILD = True or use another store name.")
            if tuple(z.shape) != v.shape:
                ok = all(a == b or (d in grow and a == grow[d][0] and b == grow[d][1])
                         for d, a, b in zip(v.dims, z.shape, v.shape))
                if not ok:
                    raise DataIntegrityError(f"variable '{n}' has shape {z.shape} on Drive, {v.shape} here")
                z.resize(v.shape)
                changed.add(n)
        for d, (old_n, _) in grow.items():
            log.info("Record grew along '%s': %d -> %d steps", d, old_n, self.dim_len[d])
            stale = []
            for n, v in self.vars.items():                    # the old edge block was short: write it again
                if d in v.dims:
                    s = v.shards[v.dims.index(d)]
                    if old_n % s:
                        tag = f"{d}={old_n // s}"
                        stale += [k for k in self._index if k.startswith(f"{n}|") and tag in k.split("|", 1)[1].split(",")]
            self.invalidate(stale, f"record extended along {d}")
        root.attrs.update(dict(attrs, engine_version=ENGINE_VERSION))
        rels = {"zarr.json"}
        for n in changed:                                     # metadata of changed arrays + coordinate data
            for dirpath, _, files in os.walk(os.path.join(self.local, n)):
                for fn in files:
                    if fn == "zarr.json" or n in coords:
                        rels.add(os.path.relpath(os.path.join(dirpath, fn), self.local))
        self._push(sorted(rels))

    # ---------- blocks ----------
    def blocks(self, names):
        """The blocks of a set of variables that share dims and shards. Variables whose dims are exactly the
        block dims of the first one (e.g. a per-day status flag) can ride along."""
        main = self.vars[names[0]]
        nsh = [math.ceil(n / s) for n, s in zip(main.shape, main.shards)]
        bdims = [d for d, k in zip(main.dims, nsh) if k > 1]
        for n in names[1:]:
            v = self.vars[n]
            if v.dims == main.dims:
                if v.shards != main.shards:
                    raise DataIntegrityError(f"{n} and {names[0]} have different shards")
            elif list(v.dims) != bdims or any(v.shards[i] != main.shards[main.dims.index(d)]
                                              for i, d in enumerate(v.dims)):
                raise DataIntegrityError(f"{n} cannot ride along with {names[0]} (dims {v.dims}, block dims {bdims})")
        size = {d: (main.shape[i], main.shards[i]) for i, d in enumerate(main.dims)}
        out = []
        for idx in itertools.product(*[range(math.ceil(size[d][0] / size[d][1])) for d in bdims]):
            sl = tuple((d, i * size[d][1], min((i + 1) * size[d][1], size[d][0])) for d, i in zip(bdims, idx))
            out.append(Block(tuple(idx), sl))
        return out

    def shard_rel(self, name, block):
        v = self.vars[name]
        idx = [0 if block.sl(d) is None else block.sl(d).start // s for d, s in zip(v.dims, v.shards)]
        return "/".join([name, "c"] + [str(i) for i in idx])

    def full_slices(self, name, block):
        v = self.vars[name]
        return tuple(block.sl(d) or slice(0, n) for d, n in zip(v.dims, v.shape))

    def pending(self, names, select=None):
        todo = []
        for b in self.blocks(names):
            need = [n for n in names if not self.done(n, b)]
            if need:
                todo.append((b, need))
        if select == "test" and len(todo) > 3:
            todo = todo[:2] + todo[-1:]                     # rehearsal: first two blocks and the last (short) one
        return todo

    # ---------- writing ----------
    def write_block(self, block, arrays, meta=None):
        recs, root = {}, zarr.open_group(self.local, mode="r+", zarr_format=3)
        for n, arr in arrays.items():
            v = self.vars[n]
            sl = self.full_slices(n, block)
            want = tuple(s.stop - s.start for s in sl)
            if arr.shape != want:
                raise DataIntegrityError(f"{n} {block.key}: shape {arr.shape}, expected {want}")
            if arr.dtype != np.dtype(v.dtype):
                raise DataIntegrityError(f"{n} {block.key}: dtype {arr.dtype}, expected {v.dtype} (no silent casts)")
            recs[n] = dict(crc=crc32(arr), slices=[[s.start, s.stop] for s in sl])
            root[n][sl] = arr
        for n in arrays:
            rel = self.shard_rel(n, block)
            src, dst = os.path.join(self.local, rel), os.path.join(self.drive, rel)
            if os.path.exists(src):
                size, md5 = self.run.verified_copy(src, dst)
                os.remove(src)
            else:                                           # every value is the fill value: zarr wrote no shard
                size, md5 = 0, None
                if os.path.exists(dst):
                    os.remove(dst)                          # left by an earlier attempt
            recs[n].update(file=rel, size=size, md5=md5)
        self._append_ledger(dict(vars={self.vkey(n, block): r for n, r in recs.items()}, meta=meta or {}, t=iso()))

    def run_phase(self, names, loader, *, select=None, prefetch=True, label=None):
        """Write every pending block of `names`. loader(block, need) -> (arrays dict, meta dict) for the
        variables in `need`. With prefetch the next block is loaded while the current one is being written."""
        todo = self.pending(names, select)
        label = label or "+".join(names)
        log.info("%s: %d of %d block(s) to write%s", label, len(todo), len(self.blocks(names)),
                 " (TEST selection)" if select else "")
        if not todo:
            return 0
        t0 = time.time()
        with ThreadPoolExecutor(1) as ex:
            fut = ex.submit(loader, *todo[0])
            for i, (b, _) in enumerate(todo):
                arrays, meta = fut.result()
                fut = ex.submit(loader, *todo[i + 1]) if (prefetch and i + 1 < len(todo)) else None
                self.write_block(b, arrays, meta)
                del arrays
                if fut is None and i + 1 < len(todo):
                    fut = ex.submit(loader, *todo[i + 1])
                dt = time.time() - t0
                log.info("%s: block %s written (%d/%d) - %.0f s/block, about %.1f h left", label, b.key, i + 1,
                         len(todo), dt / (i + 1), dt / (i + 1) * (len(todo) - i - 1) / 3600)
        return len(todo)

    # ---------- attributes, audit ----------
    def set_attrs(self, **attrs):
        root = zarr.open_group(self.local, mode="r+", zarr_format=3)
        root.attrs.update(dict(attrs, date_modified=iso()))
        self._push(["zarr.json"])

    def audit(self, phases, sample=25, full=False, seed=None):
        """Re-read blocks FROM DRIVE and compare their CRC32 with the ledger; check every ledger file's size;
        count blocks still to write. Returns a list of problems (empty = clean)."""
        problems, root = [], zarr.open_group(self.drive, mode="r", zarr_format=3)
        recs, missing = [], 0
        for names in phases:
            for b in self.blocks(names):
                for n in names:
                    if self.done(n, b):
                        recs.append((n, b))
                    else:
                        missing += 1
        if missing:
            problems.append(f"{missing} variable-block(s) are not written yet")
        pick = recs if full else random.Random(seed).sample(recs, min(sample, len(recs)))
        log.info("Audit: reading %d of %d written variable-blocks back from Drive", len(pick), len(recs))
        for n, b in pick:
            rec = self.record(n, b)
            sl = tuple(slice(a, z) for a, z in rec["slices"])
            try:
                got = crc32(np.asarray(root[n][sl]))
            except Exception as e:                                  # noqa: BLE001
                problems.append(f"{n} {b.key}: unreadable on Drive ({e})")
                continue
            if got != rec["crc"]:
                problems.append(f"{n} {b.key}: CRC32 on Drive {got} != {rec['crc']} recorded from the source")
        for p in problems:
            log.warning("AUDIT: %s", p)
        log.info("Audit: %s", "no problem found" if not problems else f"{len(problems)} problem(s)")
        return problems
