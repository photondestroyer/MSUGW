# %% [markdown]
# # Annual NLCD land cover (Collection 1.2), 30 m, CONUS, 1985 – 2025 → one zarr store on Google Drive
#
# USGS Annual NLCD, every year of the collection, on its native 30 m Albers grid, values as distributed
# (`LndCov` uint8 classes 11 … 95, NoData 250). Add other Annual NLCD products to `PRODUCTS` (`LndCnf`
# confidence, `FctImp` impervious %, `ImpDsc`, `LndChg`, `SpcChg`); each becomes its own variable.
#
# **Source.** MRLC data bundles, one zip per product and year:
# `https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/data-bundles/Annual_NLCD_<PRODUCT>_<YYYY>_CU_C1V2.zip`
# (about 1.4 GB each). The USGS S3 copy is requester-pays, so it is not used.
#
# **Fail-safes.** Each zip is size-checked against the server (resumable, ETag-protected); the GeoTIFF is taken out
# with zipfile's CRC check and must have the first year's grid, CRS, dtype and nodata. Each block (one year ×
# 2048 rows) goes to Drive verified and enters the ledger with a CRC32; the audit re-reads blocks from Drive.
#
# **Size.** ~16.8 billion cells per year; LndCov compresses well (categorical) but expect roughly 50–120 GB on
# Drive for 41 years, and about 57 GB of downloads.

# %%
# CELL 1: install
!pip -q install "zarr>=3.1" rasterio requests 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS
import os, sys, shutil
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

TEST_MODE    = True
PRODUCTS     = ["LndCov"]       # LndCov, LndCnf, FctImp, ImpDsc, LndChg, SpcChg
COLLECTION   = "C1V2"           # the version MRLC serves (Collection 1.2, published June 2026)
FIRST_YEAR   = 1985
STRIP_ROWS   = 2048             # rows per block (one year x STRIP_ROWS x the full width)
REBUILD      = False
AUDIT_SAMPLE = 40
FULL_AUDIT   = False
MIN_FREE_GB  = 25.0

BUNDLES    = "https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/data-bundles/"
DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/nlcd_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine
for f in ("conus_zarr_engine.py", "conus_raster.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
sys.path.insert(0, "/content")
import importlib
import conus_zarr_engine as E, conus_raster as R
importlib.reload(E); importlib.reload(R)
log = E.setup_logging("nlcd")
run = E.Run("Annual_NLCD_30m", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)
STORE = f"Annual_NLCD_{COLLECTION}_30m_CONUS.zarr"

# %%
# CELL 4: which years MRLC serves, verified bundles
import json, re, time, zipfile
import numpy as np

def url_of(product, year):
    return f"{BUNDLES}Annual_NLCD_{product}_{year}_CU_{COLLECTION}.zip"


def exists(url):
    for attempt in range(1, 5):
        try:
            r = run.http.head(url, allow_redirects=True, timeout=(30, 60))
            if r.status_code == 404:
                return False
            r.raise_for_status()
            return True
        except Exception as e:                               # noqa: BLE001
            last = e
            time.sleep(5 * attempt)
    raise E.PipelineStop(f"MRLC did not answer for {url} ({last}). Nothing is lost - run again later.")


def years_of(product):
    """Every year MRLC serves for the product, from FIRST_YEAR up to the first missing year."""
    ys, y = [], FIRST_YEAR
    while exists(url_of(product, y)):
        ys.append(y)
        y += 1
    if not ys:
        raise E.PipelineStop(f"MRLC serves no {product} {COLLECTION} bundle from {FIRST_YEAR}; check COLLECTION.")
    return ys


def tif_of(product, year):
    """The year's GeoTIFF in scratch: verified zip -> CRC-checked member (retries once on corrupt zip)."""
    name = f"Annual_NLCD_{product}_{year}_CU_{COLLECTION}"
    tif = os.path.join(run.raw, name + ".tif")
    if os.path.exists(tif):
        return tif
    z = os.path.join(run.raw, name + ".zip")
    last = None
    for attempt in (1, 2):
        try:
            run.download(url_of(product, year), z, magic=[b"PK\x03\x04"])
            with zipfile.ZipFile(z) as zz:
                members = [m for m in zz.namelist() if m.lower().endswith(".tif")]
            if len(members) != 1:
                raise E.DataIntegrityError(f"{name}.zip holds {members}, expected one GeoTIFF")
            R.extract(z, members[0], run.raw)
            extracted = os.path.join(run.raw, os.path.basename(members[0]))
            if extracted != tif:
                os.replace(extracted, tif)
            os.remove(z)
            return tif
        except E.DataIntegrityError:
            if os.path.exists(z):
                os.remove(z)
            raise
        except (IOError, OSError, zipfile.BadZipFile) as e:
            last = e
            log.warning("%s failed checks (%s)%s", name, e, " - re-downloading" if attempt == 1 else "")
            for fp in (z, tif):
                if os.path.exists(fp):
                    os.remove(fp)
    raise E.PipelineStop(f"{name}.zip unreadable twice ({last}); run again")


def drop_years_before(product, year):
    for f in os.listdir(run.raw):
        m = re.fullmatch(rf"Annual_NLCD_{product}_(\d{{4}})_CU_{COLLECTION}\.(tif|zip)", f)
        if m and int(m.group(1)) < year:
            os.remove(os.path.join(run.raw, f))

# %%
# CELL 5: schema from the first year, then every block
YEARS = {p: years_of(p) for p in PRODUCTS}
common = sorted(set.intersection(*(set(v) for v in YEARS.values())))
if any(YEARS[p] != common for p in PRODUCTS):
    log.warning("Products cover different years %s; the store uses the years all of them have: %d-%d",
                {p: (v[0], v[-1]) for p, v in YEARS.items()}, common[0], common[-1])
log.info("Years %d-%d (%d)", common[0], common[-1], len(common))

GRIDS_FILE = os.path.join(run.logs, "nlcd_grids.json")
GRIDS = {}
if os.path.exists(GRIDS_FILE):
    with open(GRIDS_FILE) as f:
        GRIDS = {k: dict(v, transform=tuple(v["transform"])) for k, v in json.load(f).items()}
missing_grids = [p for p in PRODUCTS if p not in GRIDS]
if missing_grids:
    for p in missing_grids:
        GRIDS[p] = R.grid_of(tif_of(p, common[0]))
    with open(GRIDS_FILE, "w") as f:
        json.dump({k: dict(v, transform=list(v["transform"])) for k, v in GRIDS.items()}, f)
ref = GRIDS[PRODUCTS[0]]
for p in PRODUCTS[1:]:
    if not R.same_grid(GRIDS[p], ref):
        raise E.DataIntegrityError(f"{p} is not on the {PRODUCTS[0]} grid")
y, x = R.centres(ref)
log.info("Grid %d x %d cells, %.1f m", ref["height"], ref["width"], ref["transform"][0])

coords = {
    "year": (("year",), np.array(common, "int16"), dict(long_name="map year")),
    "y": (("y",), y, dict(units="m", standard_name="projection_y_coordinate", long_name="cell centre (Albers, see crs_wkt)")),
    "x": (("x",), x, dict(units="m", standard_name="projection_x_coordinate", long_name="cell centre (Albers, see crs_wkt)")),
}
variables = {p: E.Var(("year", "y", "x"), GRIDS[p]["dtype"], np.dtype(GRIDS[p]["dtype"]).type(GRIDS[p]["nodata"]),
                      shards=(1, STRIP_ROWS, len(x)), chunks=(1, 1024, 1024),
                      attrs=dict(long_name=f"Annual NLCD {p}", source_file_pattern=url_of(p, "YYYY")))
             for p in PRODUCTS}
store = E.ZarrStore(run, STORE, extendable=("year",))
store.define(coords, variables, dict(
    title=f"Annual NLCD {COLLECTION} ({', '.join(PRODUCTS)}), 30 m, conterminous US",
    source=f"{BUNDLES} (MRLC data bundles)", institution="USGS EROS / MRLC (producer); stored by the MSU GWR project",
    references="https://www.mrlc.gov/data/project/annual-nlcd ; USGS 2024, Annual NLCD Collection 1 Science Products, "
               "doi:10.5066/P94UXNTS",
    crs_wkt=ref["crs"], geotransform=list(ref["transform"]),
    comment="Values as distributed. LndCov classes: 11 water, 12 ice/snow, 21-24 developed, 31 barren, 41-43 forest, "
            "52 shrub, 71 grassland, 81 pasture/hay, 82 cultivated crops, 90 woody wetlands, 95 emergent wetlands; "
            "250 NoData.",
    Conventions="CF-1.10"), rebuild=REBUILD)


def make_loader(product):
    def load(block, need):
        i = block.sl("year").start
        yr = common[i]
        rows = block.sl("y")
        drop_years_before(product, yr)
        tif = tif_of(product, yr)
        R.check_grid(tif, GRIDS[product], f"{product} {yr}")
        return {product: R.read_rows(tif, rows.start, rows.stop)[None]}, dict(year=yr, rows=[rows.start, rows.stop])
    return load


for p in PRODUCTS:
    store.run_phase([p], make_loader(p), select="test" if TEST_MODE else None)

# %%
# CELL 6: audit, completeness, status
problems = store.audit([[p] for p in PRODUCTS], sample=AUDIT_SAMPLE, full=FULL_AUDIT)
newer = [p for p in PRODUCTS if exists(url_of(p, common[-1] + 1))]
if newer:
    problems.append(f"MRLC has {common[-1] + 1} for {newer}; run the notebook again to extend the store")
store.set_attrs(processing_status="complete" if not problems else "partial", years=f"{common[0]}-{common[-1]}",
                audit_problems="; ".join(problems))
run.event("finished", problems=problems, totals=run.totals)
print("STATUS:", "complete" if not problems else "partial", *problems, sep="\n  ")
import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/{STORE}", consolidated=False))
