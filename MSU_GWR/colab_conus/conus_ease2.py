"""NASA EASE-Grid 2.0 9 km HDF5 products (SMAP L3E, SMAP/SMOS L3 NSIDC-0800, SMAP L4) -> one CONUS zarr store each.

Used by notebooks 03-05 together with conus_zarr_engine. The CONUS window is the rectangle of native EASE-Grid 2.0
cells whose centres fall in CONUS_BOX: cells are NASA's own, values as NASA stores them, nothing outside the
window is kept, nothing inside is masked.

Reading a granule: only the CONUS window of the chosen layers is streamed over HTTPS (earthaccess.open + h5py),
which moves a few MB instead of the whole file (642 MB a day for SPL3SMP_E, 144 MB per 3 h for SPL4SMGP). If
streaming fails the whole granule is downloaded, read and deleted. A granule unreadable both ways stops the run
(PipelineStop) rather than leaving a silent gap; a step for which NASA lists no granule is kept as fill and
reported in the ledger and the audit.
"""
from __future__ import annotations

import contextlib
import logging
import math
import os
import re
import shutil
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import h5py
import numpy as np
import pyproj

import conus_zarr_engine as E

log = logging.getLogger("conus")

NCOLS, NROWS = 3856, 1624                                   # EASE-Grid 2.0 Global 9 km (NSIDC)
X0, Y0, CELL = -17367530.44516137, 7314540.830638504, 9008.055210146
CONUS_BOX = (-125.0, 24.0, -66.5, 49.6)                     # lon_min, lat_min, lon_max, lat_max (cell centres)


def _close_fsspec_file(f):
    """Break fsspec BlockCache's self-referential lru_cache cycle before closing."""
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
            except Exception:                                   # noqa: BLE001
                pass
    except Exception:                                           # noqa: BLE001
        pass
    try:
        f.close()
    except Exception:                                           # noqa: BLE001
        pass


def login(force=False):
    """Earthdata Login. Colab secrets EARTHDATA_USERNAME / EARTHDATA_PASSWORD are used if set (left panel, key icon);
    otherwise earthaccess tries ~/.netrc and then asks for them. Pass force=True to refresh an expired session."""
    import earthaccess
    try:
        from google.colab import userdata
        for k in ("EARTHDATA_USERNAME", "EARTHDATA_PASSWORD"):
            try:
                v = userdata.get(k)
                if v:
                    os.environ.setdefault(k, v)
            except Exception:                                   # noqa: BLE001 - secret not set
                pass
    except ImportError:
        pass
    if force:
        for attr in ("_auth", "__auth__"):
            a = getattr(earthaccess, attr, None)
            if a is not None:
                a.authenticated = False
                a.token = None
    auth = earthaccess.login()
    if not getattr(auth, "authenticated", False):
        raise E.PipelineStop("Earthdata login failed; set the Colab secrets or enter the credentials when asked.")
    if getattr(auth, "username", None) and getattr(auth, "password", None):
        os.environ.setdefault("EARTHDATA_USERNAME", auth.username)
        os.environ.setdefault("EARTHDATA_PASSWORD", auth.password)
    return auth


def window(box=CONUS_BOX):
    x = X0 + (np.arange(NCOLS) + 0.5) * CELL
    y = Y0 - (np.arange(NROWS) + 0.5) * CELL
    lon, lat = pyproj.Transformer.from_crs(6933, 4326, always_xy=True).transform(*np.meshgrid(x, y))
    inbox = (lon >= box[0]) & (lon <= box[2]) & (lat >= box[1]) & (lat <= box[3])
    rows, cols = np.where(inbox.any(axis=1))[0], np.where(inbox.any(axis=0))[0]
    r0, r1, c0, c1 = int(rows[0]), int(rows[-1]) + 1, int(cols[0]), int(cols[-1]) + 1
    log.info("CONUS window of the EASE-Grid 2.0 9 km grid: rows %d:%d, cols %d:%d (%d x %d cells)",
             r0, r1, c0, c1, r1 - r0, c1 - c0)
    return dict(rows=slice(r0, r1), cols=slice(c0, c1), x=x[c0:c1], y=y[r0:r1],
                lat=lat[r0:r1, c0:c1], lon=lon[r0:r1, c0:c1])


def _plain(v):
    if isinstance(v, bytes):
        return v.decode("utf-8", "replace").strip()
    if isinstance(v, np.ndarray):
        if v.dtype.kind == "S":
            return " ".join(x.decode("utf-8", "replace") for x in v.ravel())
        return v.item() if v.size == 1 else v.tolist()
    if isinstance(v, np.generic):
        return v.item()
    return v


def layer_info(h, path):
    """NASA's attributes of a layer, made JSON-safe and CF-friendly (valid_* kept as source_valid_*, so readers
    do not hide values outside them; flag_masks '1s, 2s' turned into numbers)."""
    d = h[path]
    attrs = {}
    for k, v in d.attrs.items():
        if k in ("DIMENSION_LIST", "DIMENSION_LABELS", "coordinates", "REFERENCE_LIST", "CLASS", "NAME"):
            continue
        v = _plain(v)
        if k in ("valid_min", "valid_max"):
            attrs["source_" + k] = v
        elif k == "flag_masks" and isinstance(v, str):
            attrs[k] = [int(s.strip().rstrip("s")) for s in v.split(",") if s.strip()]
        else:
            attrs[k] = v
    fill = attrs.pop("_FillValue", None)
    if isinstance(fill, list):
        fill = fill[0]
    dt = np.dtype(d.dtype).newbyteorder("=")
    if dt.kind == "i" and fill is not None and not (np.iinfo(dt).min <= fill <= np.iinfo(dt).max):
        # e.g. NSIDC-0800 flags: int16 in older granules, uint16 in newer, fill 65534 in both -> one unsigned field
        dt = np.dtype(f"u{dt.itemsize}")
        attrs["comment"] = (f"stored as {dt}; granules typing this layer as signed hold the same bits and are "
                            f"reinterpreted, not converted (the declared fill {fill} only fits {dt})")
    return dt, fill, dict(attrs, source_layer=path)


def gridded_layers(h):
    out = []
    h.visititems(lambda n, o: out.append(n) if isinstance(o, h5py.Dataset) and o.shape == (NROWS, NCOLS) else None)
    return out


def describe(h):
    rows = []
    h.visititems(lambda n, o: rows.append(f"{n} {o.shape} {o.dtype}") if isinstance(o, h5py.Dataset) else None)
    return "\n".join(rows)


@dataclass
class Product:
    short_name: str
    version: str
    t0: datetime                       # time of step 0 (the label stored in `time`)
    step: timedelta                    # daily or 3-hourly
    time_units: str                    # e.g. "days since 2015-03-31 00:00:00"
    time_long_name: str
    layers: dict                       # zarr name -> HDF5 path; filled by resolve_layers() when "ALL"
    label_offset: timedelta = timedelta(0)   # granule begin + offset = the stored time label
    n_threads: int = 8
    read_mode: str = "stream"          # "stream" (window only, falls back to download) or "download"
    info: dict = field(default_factory=dict)

    # ---------- catalogue ----------
    def search(self, t_a, t_b):
        import earthaccess
        last = None
        for attempt in range(1, 6):
            try:
                return earthaccess.search_data(short_name=self.short_name, version=self.version,
                                               temporal=(t_a.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                         t_b.strftime("%Y-%m-%dT%H:%M:%SZ")))
            except Exception as e:                                  # noqa: BLE001
                last = e
                time.sleep(10 * attempt)
        raise E.PipelineStop(f"NASA CMR search failed ({last}). Nothing is lost - run again later.")

    @staticmethod
    def begin(g):
        s = g["umm"]["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"]
        return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")

    def index_of(self, g):
        b = self.begin(g)
        k = (b + self.label_offset - self.t0) / self.step
        if abs(k - round(k)) < 1e-4:
            return int(round(k))
        # Partial recovery-day daily granules (e.g. after a spacecraft safehold) may start after 00:00 UTC;
        # accept them only when the GranuleUR date agrees with BeginningDateTime's UTC date.
        if self.step == timedelta(days=1) and k >= 0:
            m = re.search(r"_(\d{8})_", g["umm"]["GranuleUR"])
            if m and m.group(1) == b.strftime("%Y%m%d"):
                idx = (b.date() - self.t0.date()).days
                if idx >= 0:
                    log.info("partial-day granule %s assigned to step %d (%s)", g["umm"]["GranuleUR"], idx, b.date())
                    return idx
        return None

    @staticmethod
    def rank(g):
        return (g["umm"]["GranuleUR"], g["meta"].get("revision-date", ""))

    def pick(self, results, i0, i1):
        """One granule per step (the highest GranuleUR / revision if NASA lists more than one)."""
        best = {}
        for g in results:
            i = self.index_of(g)
            if i is None:
                log.warning("granule %s does not fall on a step - skipped", g["umm"]["GranuleUR"])
                continue
            if i0 <= i < i1 and (i not in best or self.rank(g) > self.rank(best[i])):
                best[i] = g
        return best

    def latest_index(self):
        now = E.utcnow()
        for days in (20, 60, 400):
            res = self.search(now - timedelta(days=days), now)
            idx = [self.index_of(g) for g in res]
            idx = [i for i in idx if i is not None]
            if idx:
                return max(idx)
        raise E.PipelineStop(f"NASA lists no recent {self.short_name} granule")

    # ---------- reading ----------
    @staticmethod
    def h5_url(g):
        urls = [u for u in g.data_links() if u.endswith(".h5")]
        if len(urls) != 1:
            raise IOError(f"expected one .h5 link, got {g.data_links()}")
        return urls[0]

    def read(self, g, paths, win, raw_dir, tries=3):
        """{HDF5 path: CONUS window} of one granule; stream first, then download; returns (data, how)."""
        import earthaccess
        last = None
        reauthed = False
        if self.read_mode == "stream":
            for attempt in range(1, tries + 1):
                f = None
                try:
                    f = earthaccess.open([g], show_progress=False)[0]
                    with h5py.File(f, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
                        return self._window(h, paths, win), "stream"
                except E.DataIntegrityError:
                    raise
                except Exception as e:                              # noqa: BLE001
                    last = e
                    if not reauthed and any(c in str(e) for c in ("401", "403", "Unauthorized")):
                        reauthed = True
                        try:
                            login(force=True)
                        except Exception:                           # noqa: BLE001
                            pass
                    time.sleep(5 * attempt)
                finally:
                    if f is not None:
                        _close_fsspec_file(f)
            log.warning("%s: streaming failed (%s) - downloading the whole granule", g["umm"]["GranuleUR"], last)
        for attempt in range(1, tries + 1):
            td = None
            try:
                td = tempfile.mkdtemp(prefix="ease2_", dir=raw_dir)
                files = earthaccess.download([self.h5_url(g)], local_path=td, threads=1, show_progress=False)
                p = str(files[0])
                with h5py.File(p, "r", rdcc_nbytes=0, rdcc_nslots=1) as h:
                    return self._window(h, paths, win), "download"
            except E.DataIntegrityError:
                raise
            except Exception as e:                                  # noqa: BLE001
                last = e
                if not reauthed and any(c in str(e) for c in ("401", "403", "Unauthorized")):
                    reauthed = True
                    try:
                        login(force=True)
                    except Exception:                               # noqa: BLE001
                        pass
                time.sleep(10 * attempt)
            finally:
                if td and os.path.exists(td):
                    shutil.rmtree(td, ignore_errors=True)
        raise E.PipelineStop(f"{g['umm']['GranuleUR']} could not be read by streaming or by download ({last}). "
                             f"Nothing is lost - re-run to resume.")

    def _window(self, h, paths, win):
        out = {}
        for p in paths:
            d = h[p]
            if d.shape != (NROWS, NCOLS):
                raise E.DataIntegrityError(f"{p}: shape {d.shape}, expected the 9 km global grid {(NROWS, NCOLS)}")
            want = self.info[p][0]
            a = np.asarray(d[win["rows"], win["cols"]])
            a = np.asarray(a, dtype=a.dtype.newbyteorder("="))
            if a.dtype != want:
                if a.dtype.kind in "iu" and want.kind in "iu" and a.dtype.itemsize == want.itemsize:
                    a = a.view(want)                         # same bits under the other signedness (see layer_info)
                else:
                    raise E.DataIntegrityError(f"{p}: dtype {a.dtype}, expected {want}")
            out[p] = a.astype(want, copy=False)
        return out

    # ---------- schema ----------
    def _inspect_hdf5(self, h):
        if self.layers == "ALL":
            found = gridded_layers(h)
            if not found:
                raise E.DataIntegrityError("no layer on the 9 km EASE-Grid 2.0 global grid; the file holds:\n"
                                           + describe(h))
            leaf = [x.split("/")[-1] for x in found]
            self.layers = {(lf if leaf.count(lf) == 1 else x.replace("/", "__")): x for lf, x in zip(leaf, found)}
        for name, path in self.layers.items():
            if path not in h:
                raise E.DataIntegrityError(f"{name}: {path} is not in the granule; it holds:\n" + describe(h))
            self.info[path] = layer_info(h, path)
            if h[path].shape != (NROWS, NCOLS):
                raise E.DataIntegrityError(f"{path}: shape {h[path].shape}")

    def resolve_layers(self, sample_granule, raw_dir):
        """Read NASA's layout from one granule (streamed first, downloaded if streaming fails): dtype, fill,
        attributes of every chosen layer; with layers == "ALL" every (1624, 3856) layer of the file is taken."""
        import earthaccess
        try:
            f = earthaccess.open([sample_granule], show_progress=False)[0]
            with contextlib.closing(f), h5py.File(f, "r") as h:
                self._inspect_hdf5(h)
        except E.DataIntegrityError:
            raise
        except Exception as e:                                      # noqa: BLE001
            log.warning("resolve_layers stream failed (%s) - downloading sample granule", e)
            td = tempfile.mkdtemp(prefix="ease2_meta_", dir=raw_dir)
            try:
                p = str(earthaccess.download([self.h5_url(sample_granule)], local_path=td, threads=1)[0])
                with h5py.File(p, "r") as h:
                    self._inspect_hdf5(h)
            finally:
                shutil.rmtree(td, ignore_errors=True)
        log.info("%s layers: %s", self.short_name, ", ".join(self.layers))

    def variables(self, block, ny, nx, chunk_xy=128):
        out = {}
        for name, path in self.layers.items():
            dt, fill, attrs = self.info[path]
            out[name] = E.Var(("time", "y", "x"), dt.str, None if fill is None else dt.type(fill),
                              shards=(block, ny, nx), chunks=(block, chunk_xy, chunk_xy),
                              attrs=dict(attrs, coordinates="lat lon"))
        return out

    def coords(self, n, win):
        return {
            "time": (("time",), np.arange(n, dtype="int32") * int(self.step / self._unit()),
                     dict(units=self.time_units, calendar="standard", standard_name="time", axis="T",
                          long_name=self.time_long_name)),
            "y": (("y",), win["y"], dict(units="m", standard_name="projection_y_coordinate", axis="Y",
                                         long_name="EASE-Grid 2.0 9 km cell centre (EPSG:6933)")),
            "x": (("x",), win["x"], dict(units="m", standard_name="projection_x_coordinate", axis="X",
                                         long_name="EASE-Grid 2.0 9 km cell centre (EPSG:6933)")),
            "lat": (("y", "x"), win["lat"], dict(units="degrees_north", standard_name="latitude")),
            "lon": (("y", "x"), win["lon"], dict(units="degrees_east", standard_name="longitude")),
        }

    def _unit(self):
        u = self.time_units.split()[0]
        return {"days": timedelta(days=1), "hours": timedelta(hours=1), "minutes": timedelta(minutes=1)}[u]

    # ---------- blocks ----------
    def loader(self, win, raw_dir):
        def load(block, need):
            s = block.sl("time")
            i0, i1 = s.start, s.stop
            t_a = self.t0 + i0 * self.step - self.label_offset
            t_b = self.t0 + i1 * self.step - self.label_offset - timedelta(seconds=1)
            chosen = self.pick(self.search(t_a, t_b), i0, i1)
            ny, nx = win["lat"].shape
            arrays = {}
            for n in need:
                dt, fill, _ = self.info[self.layers[n]]
                arrays[n] = np.full((i1 - i0, ny, nx), 0 if fill is None else fill, dt)
            paths = [self.layers[n] for n in need]

            def one(item):
                i, g = item
                data, how = self.read(g, paths, win, raw_dir)
                return i, g["umm"]["GranuleUR"], data, how

            granules, hows = {}, {}
            with ThreadPoolExecutor(self.n_threads) as ex:
                for i, gid, data, how in ex.map(one, sorted(chosen.items())):
                    for n in need:
                        arrays[n][i - i0] = data[self.layers[n]]
                    granules[str(i)] = gid
                    hows[how] = hows.get(how, 0) + 1
            missing = [i for i in range(i0, i1) if i not in chosen]
            if missing:
                log.warning("%s: NASA lists no granule for %d step(s) of block %s - kept as fill",
                            self.short_name, len(missing), block.key)
            return arrays, dict(granules=granules, missing=missing, read=hows)
        return load


def run_product(prod, *, run, store_name, block, test_mode, rebuild, audit_sample, full_audit, root_attrs):
    """Everything a notebook does after its settings: login, window, schema, blocks, audit, status."""
    login()
    win = window()
    last = prod.latest_index()
    sample = prod.pick(prod.search(prod.t0 + last * prod.step - prod.label_offset,
                                   prod.t0 + (last + 1) * prod.step - prod.label_offset - timedelta(seconds=1)),
                       last, last + 1)[last]
    prod.resolve_layers(sample, run.raw)
    n = last + 1
    log.info("%s v%s: %d steps, %s to %s", prod.short_name, prod.version, n, prod.t0, prod.t0 + last * prod.step)
    ny, nx = win["lat"].shape
    store = E.ZarrStore(run, store_name)
    store.define(prod.coords(n, win), prod.variables(block, ny, nx),
                 dict(root_attrs, crs="EPSG:6933 (EASE-Grid 2.0 Global, 9 km)", window_rows=[win["rows"].start,
                      win["rows"].stop], window_cols=[win["cols"].start, win["cols"].stop],
                      source=f"NASA Earthdata {prod.short_name} version {prod.version}, read with earthaccess",
                      Conventions="CF-1.10"),
                 rebuild=rebuild)
    names = list(prod.layers)
    store.run_phase(names, prod.loader(win, run.raw), select="test" if test_mode else None)
    problems = store.audit([names], sample=audit_sample, full=full_audit)
    gaps = sorted({i for b in store.blocks(names) for i in ((store.record(names[0], b) or {}).get("meta") or {})
                   .get("missing", [])})
    newest = prod.latest_index()
    if newest > last:
        problems.append(f"NASA has {newest - last} newer step(s); run the notebook again to extend the store")
    store.set_attrs(processing_status="complete" if not problems else "partial",
                    time_coverage_start=str(prod.t0), time_coverage_end=str(prod.t0 + last * prod.step),
                    steps_without_granule=len(gaps), audit_problems="; ".join(problems))
    run.event("finished", problems=problems, gaps=len(gaps), totals=run.totals)
    print("STATUS:", "complete" if not problems else "partial", *problems, sep="\n  ")
    print(f"{len(gaps)} step(s) have no NASA granule (stored as fill; listed in the ledger).")
    return store
