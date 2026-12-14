"""Shared helpers for the plan-scope pulls: data at the study wells only, saved as NetCDF in OUT.

Every dataset script follows one pattern. Work is cut into pieces (e.g. 32 days for all wells); each piece is saved
to the work folder as a compressed .npz with a CRC32 of every array and entered in a ledger (fsync'd). Re-running
skips pieces already in the ledger whose file is intact. When every piece is done, write_nc() writes the NetCDF
under a temporary name, reads it back, checks every piece's CRC32 against the ledger, and only then renames it
into OUT. Source files are downloaded with the verified, resumable download of conus_zarr_engine.Run.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import zipfile
import zlib

import numpy as np
import netCDF4 as nc4

# Paths: this machine by default; Colab sets them (outputs, pieces and logs on Drive; raw downloads on local disk).
sys.path.insert(0, os.environ.get("PTX_CODE", r"H:\MSU_GWR\colab_conus"))
import conus_zarr_engine as E                     # noqa: E402  Run, PipelineStop, DataIntegrityError, iso

OUT = os.environ.get("PTX_OUT", r"H:\MSU_GWR\data\plan_scope_nc")
WORK = os.environ.get("PTX_WORK", r"D:\msu_gwr_scratch")                 # pieces, ledgers, logs (durable)
SCRATCH = os.environ.get("PTX_SCRATCH", WORK)                            # raw downloads (fast, disposable)
MALAKAR = os.environ.get("PTX_MALAKAR", r"H:\MSU_GWR\data\malakar_2025_zenodo_13323242\extracted")
STUDY = ("Storm size, storm spacing and soil moisture as controls on aquifer recharge "
         "(research plan, 27 Nov 2026); data at the 485 RpSy wells (Malakar et al. 2025) and the Stage 4 USGS wells")


def crc32(a):
    return zlib.crc32(np.ascontiguousarray(a).view(np.uint8).reshape(-1))


def start(name, min_free_gb=10.0):
    os.makedirs(os.path.join(WORK, name), exist_ok=True)
    log = E.setup_logging(name)
    fh = logging.FileHandler(os.path.join(WORK, f"{name}.log"))
    fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s", "%Y-%m-%d %H:%M:%S"))
    logging.getLogger().addHandler(fh)
    run = E.Run(name, os.path.join(WORK, name), os.path.join(SCRATCH, name, "scratch"), min_free_gb=min_free_gb)
    return log, run, Pieces(os.path.join(WORK, name), run=run)


def _is_remote_path(path):
    p = os.path.abspath(path).replace("\\", "/")
    return p.startswith("/content/drive/")


class Pieces:
    """Resumable pieces of a pull: <folder>/pieces/<key>.npz + ledger.jsonl with size, MD5 and per-array CRC32."""

    def __init__(self, folder, run=None):
        self.folder = folder
        self.run = run
        self.dir = os.path.join(folder, "pieces")
        os.makedirs(self.dir, exist_ok=True)
        self.ledger = os.path.join(folder, "pieces_ledger.jsonl")
        self.index = {}
        if os.path.exists(self.ledger):
            with open(self.ledger) as f:
                for line in f:
                    try:
                        e = json.loads(line)
                        self.index[e["key"]] = e
                    except (ValueError, KeyError):
                        pass                                     # a line cut by a dead process

    def path(self, key):
        return os.path.join(self.dir, f"{key}.npz")

    def done(self, key):
        e = self.index.get(key)
        return bool(e) and os.path.exists(self.path(key)) and os.path.getsize(self.path(key)) == e["size"]

    def save(self, key, arrays, meta=None):
        dst = self.path(key)
        use_remote = self.run is not None and (_is_remote_path(dst) or os.path.abspath(SCRATCH) != os.path.abspath(WORK))
        if use_remote:
            local = os.path.join(self.run.scratch, f"piece_{key}_{os.getpid()}.npz.tmp")
            with open(local, "wb") as f:
                np.savez_compressed(f, **arrays)
                f.flush()
                os.fsync(f.fileno())
            try:
                size, md5 = self.run.verified_copy(local, dst)
            finally:
                if os.path.exists(local):
                    os.remove(local)
        else:
            tmp = dst + ".tmp"
            with open(tmp, "wb") as f:
                np.savez_compressed(f, **arrays)
                f.flush()
                os.fsync(f.fileno())
            size, md5 = os.path.getsize(tmp), E.md5sum(tmp)
            os.replace(tmp, dst)
        e = dict(key=key, size=size, md5=md5, crc={k: crc32(v) for k, v in arrays.items()},
                 meta=meta or {}, t=E.iso())
        with open(self.ledger, "a") as f:
            f.write(json.dumps(e, default=str) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.index[key] = e

    def load(self, key):
        import time
        p = self.path(key)
        entry = self.index[key]
        last = None
        for attempt in range(1, 4):
            try:
                if os.path.getsize(p) != entry["size"]:
                    raise E.DataIntegrityError(f"piece {key}: file size differs from ledger (damaged) - "
                                               f"delete {p} and run again")
                with np.load(p) as z:
                    arrays = {k: z[k] for k in z.files}
                break
            except E.DataIntegrityError:
                raise
            except (OSError, ValueError, zipfile.BadZipFile, zlib.error) as e:
                last = e
                if attempt == 3:
                    raise E.DataIntegrityError(f"piece {key}: unreadable ({last}) - delete {p} and run again") from e
                time.sleep(2 * attempt)
        for k, want_crc in entry["crc"].items():
            if k not in arrays:
                raise E.DataIntegrityError(f"piece {key}/{k}: missing from {p} - delete {p} and run again")
            if crc32(arrays[k]) != want_crc:
                raise E.DataIntegrityError(f"piece {key}/{k}: CRC32 differs from the ledger (file damaged) - "
                                           f"delete {p} and run again")
        return arrays


def _batch_placements(placements, dims, variables, max_bytes=256 << 20):
    """Group consecutive placements that are contiguous along one shared slice/int axis into batches <= max_bytes,
    so NetCDF chunks are written and read back once instead of being re-compressed per piece."""
    if len(placements) <= 1:
        return None
    var_names = list(placements[0][1])
    def norm_sl(sl, ndim):
        sl = sl if isinstance(sl, tuple) else (sl,)
        return sl + (slice(None),) * (ndim - len(sl))

    # Determine the single varying axis per variable across placements
    axes = {}
    for var in var_names:
        vdims = variables[var]["dims"]
        sl0 = norm_sl(placements[0][1][var], len(vdims))
        if len(sl0) != len(vdims):
            return None
        vary = [i for i, s in enumerate(sl0) if s != slice(None)]
        if len(vary) != 1:
            return None
        axes[var] = vary[0]

    def bounds(sl, ndim, ax):
        nsl = norm_sl(sl, ndim)
        if len(nsl) != ndim or any(nsl[i] != slice(None) for i in range(ndim) if i != ax):
            return None
        s = nsl[ax]
        if isinstance(s, slice):
            if s.step not in (None, 1) or s.start is None or s.stop is None:
                return None
            return s.start, s.stop, False
        if isinstance(s, (int, np.integer)):
            return int(s), int(s) + 1, True
        return None

    # Verify contiguity & group into memory-bounded batches
    batches, cur, cur_bytes, prev_end = [], [], 0, None
    for key, where in placements:
        if list(where) != var_names:
            return None
        bmap = {}
        item_bytes = 0
        contiguous = prev_end is not None
        for var in var_names:
            ax = axes[var]
            v = variables[var]
            b = bounds(where[var], len(v["dims"]), ax)
            if b is None:
                return None
            bmap[var] = b
            if prev_end is not None and b[0] != prev_end[var]:
                contiguous = False
            elems = (b[1] - b[0])
            for i, d in enumerate(v["dims"]):
                if i != ax:
                    elems *= dims[d]
            item_bytes += elems * np.dtype(v["dtype"]).itemsize
        if cur and (not contiguous or cur_bytes + item_bytes > max_bytes):
            batches.append((axes, cur))
            cur, cur_bytes = [], 0
        cur.append((key, where, bmap))
        cur_bytes += item_bytes
        prev_end = {var: bmap[var][1] for var in var_names}
    if cur:
        batches.append((axes, cur))
    return batches


def write_nc(final, dims, coords, variables, placements, pieces, attrs):
    """dims {name: length}; coords {name: (dims, values, attrs)} written directly (strings allowed);
    variables {name: dict(dims, dtype, fill, attrs, chunks)}; placements [(piece key, {var: slices})].
    Writes to a local temporary file, verifies every placed piece by CRC32, then atomically places it at `final`
    (using verified_copy when `final` is on Drive or another filesystem)."""
    use_local_tmp = pieces.run is not None and (_is_remote_path(final) or os.path.abspath(SCRATCH) != os.path.abspath(WORK))
    tmp = os.path.join(pieces.run.scratch, f"{os.path.basename(final)}.{os.getpid()}.tmp") if use_local_tmp else final + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    os.makedirs(os.path.dirname(final) or ".", exist_ok=True)
    batches = _batch_placements(placements, dims, variables)
    try:
        with nc4.Dataset(tmp, "w", format="NETCDF4") as ds:
            for d, n in dims.items():
                ds.createDimension(d, n)
            for name, (dd, vals, a) in coords.items():
                vals = np.asarray(vals)
                if vals.dtype.kind in "OUS":
                    v = ds.createVariable(name, str, dd)
                    v[:] = vals.astype(object)
                else:
                    v = ds.createVariable(name, vals.dtype, dd, zlib=True, complevel=4)
                    v[:] = vals
                v.setncatts({k: x for k, x in a.items() if x is not None})
            for name, s in variables.items():
                ch = s.get("chunks")
                if ch is not None:
                    ch = tuple(min(int(c), int(dims[d])) for c, d in zip(ch, s["dims"]))
                v = ds.createVariable(name, s["dtype"], s["dims"], zlib=True, complevel=4, shuffle=True,
                                      chunksizes=ch, fill_value=s.get("fill"))
                v.set_auto_maskandscale(False)
                v.setncatts({k: x for k, x in (s.get("attrs") or {}).items() if x is not None})
            if batches:
                log = logging.getLogger()
                nb = len(batches)
                step_log = max(1, nb // 8)
                for bi, (axes, items) in enumerate(batches, 1):
                    bufs = {}
                    for var, ax in axes.items():
                        b0, b1 = items[0][2][var][0], items[-1][2][var][1]
                        shape = tuple((b1 - b0) if i == ax else dims[d] for i, d in enumerate(variables[var]["dims"]))
                        bufs[var] = np.empty(shape, dtype=variables[var]["dtype"])
                    for key, _, bmap in items:
                        arrays = pieces.load(key)
                        for var, ax in axes.items():
                            b0 = items[0][2][var][0]
                            s0, s1, is_int = bmap[var]
                            idx = [slice(None)] * len(variables[var]["dims"])
                            idx[ax] = (s0 - b0) if is_int else slice(s0 - b0, s1 - b0)
                            bufs[var][tuple(idx)] = arrays[var]
                    for var, ax in axes.items():
                        b0, b1 = items[0][2][var][0], items[-1][2][var][1]
                        sl = [slice(None)] * len(variables[var]["dims"])
                        sl[ax] = slice(b0, b1)
                        ds[var].set_auto_maskandscale(False)
                        ds[var][tuple(sl)] = bufs[var]
                    del bufs
                    if nb > 1 and (bi % step_log == 0 or bi == nb):
                        log.info("write_nc %s: wrote batch %d/%d", os.path.basename(final), bi, nb)
            else:
                for key, where in placements:
                    arrays = pieces.load(key)
                    for var, sl in where.items():
                        ds[var].set_auto_maskandscale(False)
                        ds[var][sl] = arrays[var]
            ds.setncatts(dict(attrs, date_created=E.iso(), study=STUDY, Conventions="CF-1.10"))
        with nc4.Dataset(tmp) as ds:                              # read back, compare every piece with the ledger
            ds.set_auto_maskandscale(False)
            if batches:
                log = logging.getLogger()
                nb = len(batches)
                step_log = max(1, nb // 8)
                for bi, (axes, items) in enumerate(batches, 1):
                    for var, ax in axes.items():
                        b0, b1 = items[0][2][var][0], items[-1][2][var][1]
                        sl = [slice(None)] * len(variables[var]["dims"])
                        sl[ax] = slice(b0, b1)
                        buf = np.asarray(ds[var][tuple(sl)])
                        for key, _, bmap in items:
                            s0, s1, is_int = bmap[var]
                            idx = [slice(None)] * len(variables[var]["dims"])
                            idx[ax] = (s0 - b0) if is_int else slice(s0 - b0, s1 - b0)
                            if crc32(buf[tuple(idx)]) != pieces.index[key]["crc"][var]:
                                raise E.DataIntegrityError(f"{os.path.basename(final)}: {var} of piece {key} reads back differently")
                        del buf
                    if nb > 1 and (bi % step_log == 0 or bi == nb):
                        log.info("write_nc %s: verified batch %d/%d", os.path.basename(final), bi, nb)
            else:
                for key, where in placements:
                    for var, sl in where.items():
                        if crc32(np.asarray(ds[var][sl])) != pieces.index[key]["crc"][var]:
                            raise E.DataIntegrityError(f"{os.path.basename(final)}: {var} of piece {key} reads back differently")
        if use_local_tmp:
            logging.getLogger().info("write_nc %s: copying verified file (%s) to %s",
                                     os.path.basename(final), E.human(os.path.getsize(tmp)), os.path.dirname(final))
            size, _ = pieces.run.verified_copy(tmp, final)
            os.remove(tmp)
        else:
            os.replace(tmp, final)
            size = os.path.getsize(final)
    except Exception:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        raise
    logging.getLogger().info("Wrote and verified %s (%s)", final, E.human(size))


def get(run, url, params=None, tries=6, timeout=(30, 300)):
    """GET with retries and backoff; a 404 returns None (no data), anything else that keeps failing stops cleanly."""
    import random
    import time
    last = None
    for attempt in range(1, tries + 1):
        try:
            r = run.http.get(url, params=params, timeout=timeout)
            if r.status_code == 404:
                return None
            if 400 <= r.status_code < 500 and r.status_code not in (408, 429):
                r.raise_for_status()
            r.raise_for_status()
            return r
        except Exception as e:                                   # noqa: BLE001
            resp = getattr(e, "response", None)
            if resp is not None and 400 <= resp.status_code < 500 and resp.status_code not in (408, 429):
                raise E.PipelineStop(f"{url} returned HTTP {resp.status_code} ({e}).") from e
            last = e
            time.sleep(min(300, 10 * 2 ** attempt) * random.uniform(0.8, 1.2))
    raise E.PipelineStop(f"{url} failed {tries} times ({last}). Nothing is lost - run again to resume.")


def rdb(text):
    """USGS RDB (tab-separated, '#' comments, a header line, then a field-width line) -> (header, rows)."""
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    if len(lines) < 2:
        return [], []
    return lines[0].split("\t"), [ln.split("\t") for ln in lines[2:]]


def wells():
    """The study wells from wells.nc: dict of numpy arrays (site_no, lat, lon, in_malakar, ...)."""
    with nc4.Dataset(os.path.join(OUT, "wells.nc")) as ds:
        return {k: np.asarray(ds[k][:]) for k in ("site_no", "lat", "lon", "in_malakar")}


def well_coords(w):
    return {"site_no": (("well",), w["site_no"], dict(long_name="USGS site number (see wells.nc)")),
            "lat": (("well",), w["lat"], dict(units="degrees_north", long_name="well latitude (NAD83, USGS)")),
            "lon": (("well",), w["lon"], dict(units="degrees_east", long_name="well longitude (NAD83, USGS)"))}
