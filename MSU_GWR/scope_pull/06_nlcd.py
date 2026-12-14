"""annual_nlcd_landcover_wells.nc - USGS Annual NLCD land cover (Collection 1.2, 30 m), every year MRLC serves
(1985 onward), at the study wells: the class of the 30 m cell containing the well and the fraction of each class
within 1 km and 5 km of the well (NoData 250 excluded from the denominator).

Each year's MRLC bundle is size-checked against the server (resumable, ETag-protected), the GeoTIFF is taken out
with zipfile's CRC check and must keep the first year's grid, CRS, dtype and nodata; zip and GeoTIFF are deleted
once the year's piece is saved. Wells are read in GeoTIFF tile order with next-year download prefetch."""
import json
import os
import shutil
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import netCDF4 as nc4
import numpy as np
import pyproj
import rasterio
from rasterio.windows import Window

import ptx
from ptx import E

log, run, pieces = ptx.start("nlcd", min_free_gb=8)
URL = "https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/data-bundles/Annual_NLCD_LndCov_{y}_CU_C1V2.zip"
CLASSES = np.array([11, 12, 21, 22, 23, 24, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95], "uint8")
NODATA = 250
RADII = (1000, 5000)
BAD_MASK = np.ones(256, dtype=bool)
BAD_MASK[CLASSES] = False
BAD_MASK[NODATA] = False


def exists(y):
    """True if MRLC serves year y, False ONLY on HTTP 404; retries transient errors so a 503 never truncates years."""
    url = URL.format(y=y)
    last = None
    for attempt in range(1, 6):
        try:
            r = run.http.head(url, allow_redirects=True, timeout=(30, 60))
            if r.status_code == 404:
                return False
            r.raise_for_status()
            return True
        except Exception as e:                                      # noqa: BLE001
            last = e
            time.sleep(5 * attempt)
    raise E.PipelineStop(f"MRLC did not answer for {y} ({last}). Nothing is lost - run again later.")


years, y = [], 1985
while exists(y):
    years.append(y)
    y += 1
if not years:
    raise E.PipelineStop("MRLC serves no Annual NLCD LndCov C1V2 bundle from 1985")
log.info("Annual NLCD LndCov C1V2: %d-%d (%d years, %d done)", years[0], years[-1], len(years),
         sum(pieces.done(f"y{yr}") for yr in years))
w = ptx.wells()

GRIDF = os.path.join(ptx.WORK, "nlcd", "nlcd_grid.json")
REF = {}
if os.path.exists(GRIDF):
    with open(GRIDF) as f:
        saved = json.load(f)
    saved["t"] = tuple(saved["t"])
    REF["saved"] = saved


def _same_grid(a, b, tol=1e-9):
    return (a["w"], a["h"], a["crs"], a["dt"], a["nd"]) == (b["w"], b["h"], b["crs"], b["dt"], b["nd"]) and \
        all(abs(x - y) <= tol * max(1.0, abs(x)) for x, y in zip(a["t"], b["t"]))


def _init_ref_from_dataset(r, g):
    if "saved" in REF:
        if not _same_grid(g, REF["saved"]):
            raise E.DataIntegrityError(f"grid differs from saved reference ({g} vs {REF['saved']})")
    else:
        REF["saved"] = g
        with open(GRIDF, "w") as f:
            json.dump(dict(g, t=list(g["t"])), f)
    if "rc" not in REF:
        xs, ys = pyproj.Transformer.from_crs(4269, r.crs, always_xy=True).transform(w["lon"], w["lat"])
        rc = [r.index(a, b) for a, b in zip(xs, ys)]
        # Sort read order by 512x512 GeoTIFF tile blocks so nearby wells hit warm GDAL cache
        order = sorted(range(len(rc)), key=lambda i: (rc[i][0] // 512, rc[i][1] // 512, rc[i][0], rc[i][1]))
        px = r.transform.a
        h_max = int(np.ceil(max(RADII) / px))
        masks = []
        for rad in RADII:
            hk = int(np.ceil(rad / px))
            off = h_max - hk
            yy, xx = np.mgrid[-hk:hk + 1, -hk:hk + 1] * px
            masks.append((slice(off, off + 2 * hk + 1), np.hypot(yy, xx) <= rad))
        REF.update(rc=rc, order=order, h=h_max, masks=masks)


def tif_of(yr):
    z = os.path.join(run.raw, f"nlcd_{yr}.zip")
    out = os.path.join(run.raw, f"nlcd_{yr}.tif")
    if os.path.exists(out):
        return out
    last = None
    for attempt in (1, 2):
        tmp = out + ".part"
        try:
            run.ensure_disk(f"NLCD {yr}", extra_gb=3.5)
            run.download(URL.format(y=yr), z, magic=[b"PK\x03\x04"])
            with zipfile.ZipFile(z) as zz:
                m = [n for n in zz.namelist() if n.lower().endswith(".tif")]
                if len(m) != 1:
                    raise E.DataIntegrityError(f"{yr}: zip holds {m}")
                with zz.open(m[0]) as src, open(tmp, "wb") as dst:
                    shutil.copyfileobj(src, dst, length=16 << 20)    # checks member CRC32 while streaming
            os.replace(tmp, out)
            if os.path.exists(z):
                os.remove(z)
            return out
        except E.DataIntegrityError:
            if os.path.exists(z):
                os.remove(z)
            raise
        except (IOError, OSError, zipfile.BadZipFile) as e:
            last = e
            log.warning("NLCD %d bundle failed checks (%s)%s", yr, e, " - re-downloading" if attempt == 1 else "")
            for fp in (z, tmp, out):
                if os.path.exists(fp):
                    os.remove(fp)
    raise E.PipelineStop(f"NLCD {yr} bundle unreadable twice ({last}); run again")


def process_year(yr, tif):
    key = f"y{yr}"
    try:
        with rasterio.Env(GDAL_CACHEMAX=512), rasterio.open(tif) as r:
            g = dict(w=r.width, h=r.height, t=tuple(r.transform)[:6], crs=r.crs.to_wkt(), dt=r.dtypes[0], nd=r.nodata)
            _init_ref_from_dataset(r, g)
            h = REF["h"]
            rc = REF["rc"]
            masks = REF["masks"]
            at = np.full(len(w["lat"]), NODATA, "uint8")
            frac = np.full((len(RADII), len(w["lat"]), len(CLASSES)), np.nan, "float32")
            win_sz = 2 * h + 1
            for i in REF["order"]:
                rr, cc = rc[i]
                a = r.read(1, window=Window(cc - h, rr - h, win_sz, win_sz), boundless=True, fill_value=NODATA)
                at[i] = a[h, h]
                for k, (sl, m) in enumerate(masks):
                    cnt = np.bincount(a[sl, sl][m], minlength=256)
                    if cnt[BAD_MASK].any():
                        raise E.DataIntegrityError(f"{yr}: unexpected class {np.flatnonzero((cnt > 0) & BAD_MASK)}")
                    c = cnt[CLASSES]
                    tot = int(c.sum())
                    if tot:
                        frac[k, i] = c / tot
    finally:
        if os.path.exists(tif):
            os.remove(tif)
    pieces.save(key, dict(lndcov=at, frac_1km=frac[0], frac_5km=frac[1]), dict(year=yr))
    log.info("%d saved (%d wells on mapped land)", yr, int((at != NODATA).sum()))


todo = [yr for yr in years if not pieces.done(f"y{yr}")]
did_work = bool(todo)
if todo:
    with ThreadPoolExecutor(1) as prefetch_ex:
        fut = prefetch_ex.submit(tif_of, todo[0])
        for idx, yr in enumerate(todo):
            tif = fut.result()
            fut = prefetch_ex.submit(tif_of, todo[idx + 1]) if idx + 1 < len(todo) else None
            try:
                process_year(yr, tif)
            except rasterio.errors.RasterioIOError as e:
                log.warning("NLCD %d GeoTIFF read error (%s) - re-fetching once", yr, e)
                tif = tif_of(yr)
                process_year(yr, tif)

final = os.path.join(ptx.OUT, "annual_nlcd_landcover_wells.nc")
if not did_work and os.path.exists(final):
    try:
        with nc4.Dataset(final) as ds:
            if (len(ds.dimensions["well"]) == len(w["lat"]) and len(ds.dimensions["year"]) == len(years)
                    and np.array_equal(np.asarray(ds["year"][:]), np.array(years, "int16"))
                    and bool(getattr(ds, "crs_wkt", ""))):
                log.info("%s is already up to date (%d-%d); skipping rewrite", final, years[0], years[-1])
                raise SystemExit(0)
    except SystemExit:
        raise
    except Exception:                                               # noqa: BLE001
        pass

crs_wkt = (REF.get("saved") or {}).get("crs", "")
if not crs_wkt and os.path.exists(final):
    try:
        with nc4.Dataset(final) as ds:
            crs_wkt = getattr(ds, "crs_wkt", "")
    except Exception:                                               # noqa: BLE001
        pass

ny = len(years)
variables = {"lndcov": dict(dims=("well", "year"), dtype="uint8", fill=np.uint8(NODATA),
                            attrs=dict(long_name="Annual NLCD land cover class of the 30 m cell containing the well",
                                       flag_values=CLASSES, flag_meanings="open_water perennial_ice_snow developed_open "
                                       "developed_low developed_medium developed_high barren deciduous_forest "
                                       "evergreen_forest mixed_forest shrub_scrub grassland pasture_hay "
                                       "cultivated_crops woody_wetlands emergent_wetlands")),
             "frac_1km": dict(dims=("well", "year", "lc_class"), dtype="float32", fill=np.float32(np.nan),
                              attrs=dict(units="1", long_name="fraction of mapped 30 m cells of each class within 1 km")),
             "frac_5km": dict(dims=("well", "year", "lc_class"), dtype="float32", fill=np.float32(np.nan),
                              attrs=dict(units="1", long_name="fraction of mapped 30 m cells of each class within 5 km"))}
placements = [(f"y{yr}", {"lndcov": (slice(None), j), "frac_1km": (slice(None), j, slice(None)),
                          "frac_5km": (slice(None), j, slice(None))}) for j, yr in enumerate(years)]
ptx.write_nc(final,
             dict(well=len(w["lat"]), year=ny, lc_class=len(CLASSES)),
             dict(ptx.well_coords(w), year=(("year",), np.array(years, "int16"), dict(long_name="map year")),
                  lc_class=(("lc_class",), CLASSES, dict(long_name="Annual NLCD land cover class code"))),
             variables, placements, pieces,
             dict(title="Annual NLCD land cover at the study wells",
                  source="https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/data-bundles/ (Annual NLCD C1V2 LndCov)",
                  references="USGS 2024, Annual NLCD Collection 1 Science Products, doi:10.5066/P94UXNTS",
                  crs_wkt=crs_wkt, comment="Wells located from NAD83 lat/lon; circles drawn on the 30 m grid."))
