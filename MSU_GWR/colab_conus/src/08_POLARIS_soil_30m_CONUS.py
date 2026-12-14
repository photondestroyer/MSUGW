# %% [markdown]
# # POLARIS soil properties (sand, silt, clay), 1 arc-second (~30 m), CONUS, 6 depths → one zarr store on Drive
#
# POLARIS v1.0 (Chaney et al. 2019), the probabilistic remapping of SSURGO used for the van Genuchten parameters
# behind RpSyu. Default: `sand`, `silt`, `clay` (%) `mean` at all six depths (0–5, 5–15, 15–30, 30–60, 60–100,
# 100–200 cm). Other variables (`bd`, `theta_s`, `theta_r`, `ksat`, `om`, `ph`, `lambda`, `hb`, `n`, `alpha`) and
# statistics (`mode`, `p50`, `p5`, `p95`) can be added; `hb`, `alpha`, `ksat`, `om` are log10 values in the source.
#
# **Grid.** POLARIS is served as 1°×1° GeoTIFF tiles (3600 × 3600, float32, nodata −9999, EPSG:4326) whose edges
# sit on whole degrees, so the tiles are placed side by side on one 1-arc-second lattice: no resampling. Cells
# without a tile (ocean, outside CONUS) are nodata.
#
# **Fail-safes.** Each tile is size-checked against the server (resumable, ETag-protected) and must have exactly
# the expected size, transform, CRS, dtype and nodata. Blocks (one depth × 1800 rows) go to Drive verified, enter
# the ledger with a CRC32, and the audit re-reads blocks from Drive.
#
# **Size.** About 97,000 × 212,000 cells per layer, 18 layers by default; roughly 680 GB of tiles to download and a
# store of several hundred GB. Restrict `VARS` / `DEPTHS` if Drive space is short.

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
VARS         = ["sand", "silt", "clay"]
STATS        = ["mean"]
DEPTHS       = ["0_5", "5_15", "15_30", "30_60", "60_100", "100_200"]
BLOCK_ROWS   = 1800            # half a tile row per block (3600 must be a multiple)
N_THREADS    = 6               # tiles downloaded at a time
REBUILD      = False
AUDIT_SAMPLE = 40
FULL_AUDIT   = False
MIN_FREE_GB  = 20.0

BASE       = "http://hydrology.cee.duke.edu/POLARIS/PROPERTIES/v1.0"   # the site's https certificate does not verify
DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/polaris_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine
for f in ("conus_zarr_engine.py", "conus_raster.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
sys.path.insert(0, "/content")
import importlib
import conus_zarr_engine as E, conus_raster as R
importlib.reload(E); importlib.reload(R)
log = E.setup_logging("polaris")
run = E.Run("POLARIS_v1_soil", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)
STORE = "POLARIS_v1_soil_1arcsec_CONUS.zarr"

# %%
# CELL 4: tile listings, verified tiles
import re, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import rasterio

TILE = 3600
STEP = 1.0 / TILE
# lat2324_lon-81-80.tif: two-digit latitudes run together, longitudes carry their own minus signs
TILE_RE = re.compile(r'href="(lat(\d{2})(\d{2})_lon(-?\d{1,3})(-?\d{1,3})\.tif)"')


def listing(var, stat, depth):
    """{(lat_bottom, lon_left): file name} from the folder's Apache index."""
    url = f"{BASE}/{var}/{stat}/{depth}/"
    for attempt in range(1, 6):
        try:
            r = run.http.get(url, timeout=(30, 120))
            r.raise_for_status()
            tiles = {}
            for name, la0, la1, lo0, lo1 in TILE_RE.findall(r.text):
                la0, la1, lo0, lo1 = int(la0), int(la1), int(lo0), int(lo1)
                if la1 - la0 != 1 or lo1 - lo0 != 1:
                    raise E.DataIntegrityError(f"{name} is not a 1x1 degree tile")
                tiles[(la0, lo0)] = name
            if tiles:
                return tiles
        except E.DataIntegrityError:
            raise
        except Exception as e:                               # noqa: BLE001
            log.warning("listing %s attempt %d: %s", url, attempt, e)
        time.sleep(10 * attempt)
    raise E.PipelineStop(f"Cannot list {url}. Nothing is lost - run again later.")


LAYERS = [(v, s, d) for v in VARS for s in STATS for d in DEPTHS]
TILES = {}
with ThreadPoolExecutor(6) as ex:
    for key, t in zip(LAYERS, ex.map(lambda k: listing(*k), LAYERS)):
        TILES[key] = t
allkeys = set().union(*TILES.values())
LAT_MIN, LAT_MAX = min(k[0] for k in allkeys), max(k[0] for k in allkeys) + 1
LON_MIN, LON_MAX = min(k[1] for k in allkeys), max(k[1] for k in allkeys) + 1
NY, NX = (LAT_MAX - LAT_MIN) * TILE, (LON_MAX - LON_MIN) * TILE
log.info("%d layers; tiles span lat %d..%d, lon %d..%d -> %d x %d cells", len(LAYERS), LAT_MIN, LAT_MAX,
         LON_MIN, LON_MAX, NY, NX)


def tile_path(layer, key):
    v, s, d = layer
    name = TILES[layer][key]
    path = os.path.join(run.raw, f"{v}_{s}_{d}_{name}")
    la0, lo0 = key
    for attempt in (1, 2):
        run.download(f"{BASE}/{v}/{s}/{d}/{name}", path, magic=[b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"])
        try:
            with rasterio.open(path) as r:
                t = tuple(r.transform)[:6]
                ok = (r.width, r.height, r.count, r.dtypes[0], r.nodata, r.crs.to_epsg()) == (TILE, TILE, 1, "float32", -9999.0, 4326) \
                    and abs(t[0] - STEP) < 1e-12 and abs(t[4] + STEP) < 1e-12 and t[1] == 0 and t[3] == 0 \
                    and abs(t[2] - lo0) < 1e-9 and abs(t[5] - (la0 + 1)) < 1e-9
            break
        except rasterio.errors.RasterioIOError as e:
            log.warning("%s unreadable (%s)%s", name, e, " - re-downloading" if attempt == 1 else "")
            if os.path.exists(path):
                os.remove(path)
            if attempt == 2:
                raise E.PipelineStop(f"{name} ({v} {s} {d}) unreadable twice ({e}); run again") from e
    if not ok:
        os.remove(path)
        raise E.DataIntegrityError(f"{name} ({v} {s} {d}) is not the expected 1-arc-second tile")
    return path

# %%
# CELL 5: schema, then every block
lat = LAT_MAX - STEP * (np.arange(NY) + 0.5)
lon = LON_MIN + STEP * (np.arange(NX) + 0.5)
DEPTH_CM = {"0_5": (0, 5), "5_15": (5, 15), "15_30": (15, 30), "30_60": (30, 60), "60_100": (60, 100), "100_200": (100, 200)}
UNITS = {"sand": "%", "silt": "%", "clay": "%", "bd": "g cm-3", "theta_s": "m3 m-3", "theta_r": "m3 m-3",
         "ksat": "log10(cm hr-1)", "ph": "1", "om": "log10(%)", "lambda": "1", "hb": "log10(kPa)", "n": "1",
         "alpha": "log10(kPa-1)"}
coords = {
    "depth": (("depth",), np.array([DEPTH_CM[d][0] for d in DEPTHS], "int16"),
              dict(units="cm", long_name="top of the soil layer", positive="down")),
    "depth_bottom": (("depth",), np.array([DEPTH_CM[d][1] for d in DEPTHS], "int16"),
                     dict(units="cm", long_name="bottom of the soil layer")),
    "lat": (("lat",), lat, dict(units="degrees_north", standard_name="latitude")),
    "lon": (("lon",), lon, dict(units="degrees_east", standard_name="longitude")),
}
variables = {f"{v}_{s}": E.Var(("depth", "lat", "lon"), "float32", np.float32(-9999.0),
                               shards=(1, BLOCK_ROWS, NX), chunks=(1, 900, 900),
                               attrs=dict(units=UNITS.get(v, ""), long_name=f"POLARIS {v} ({s})",
                                          source_path=f"{BASE}/{v}/{s}/<depth>/"))
             for v in VARS for s in STATS}
if TILE % BLOCK_ROWS:
    raise ValueError("BLOCK_ROWS must divide 3600")
store = E.ZarrStore(run, STORE, extendable=())
store.define(coords, variables, dict(
    title="POLARIS v1.0 soil properties, 1 arc-second, conterminous US",
    source=BASE, references="Chaney et al. 2019, Water Resour. Res. 55, 2916-2938, doi:10.1029/2018WR022797",
    crs="EPSG:4326 (WGS84 geographic; cell centres)",
    comment="1x1 degree tiles placed on one 1-arc-second lattice without resampling; -9999 where POLARIS has no "
            "value or no tile.", Conventions="CF-1.10"), rebuild=REBUILD)


def make_loader(v, s):
    def load(block, need):
        d = DEPTHS[block.sl("depth").start]
        layer = (v, s, d)
        rows = block.sl("lat")
        band_top = LAT_MAX - rows.start // TILE                   # this block lies inside one tile row
        r_in = rows.start % TILE
        keys = sorted(k for k in TILES[layer] if k[0] == band_top - 1)
        keep = {f"{v}_{s}_{d}_{TILES[layer][k]}" for k in keys}
        for f in os.listdir(run.raw):                              # tiles of finished bands
            if f.endswith(".tif") and f not in keep:
                os.remove(os.path.join(run.raw, f))
        out = np.full((1, rows.stop - rows.start, NX), -9999.0, "float32")

        def one(k):
            c0 = (k[1] - LON_MIN) * TILE
            out[0, :, c0:c0 + TILE] = R.read_rows(tile_path(layer, k), r_in, r_in + rows.stop - rows.start)

        with ThreadPoolExecutor(N_THREADS) as ex:
            list(ex.map(one, keys))
        return {f"{v}_{s}": out}, dict(depth=d, tiles=len(keys), lat_top=band_top)
    return load


for v in VARS:
    for s in STATS:
        store.run_phase([f"{v}_{s}"], make_loader(v, s), select="test" if TEST_MODE else None)

# %%
# CELL 6: audit, status
problems = store.audit([[n] for n in variables], sample=AUDIT_SAMPLE, full=FULL_AUDIT)
store.set_attrs(processing_status="complete" if not problems else "partial", audit_problems="; ".join(problems))
run.event("finished", problems=problems, totals=run.totals)
print("STATUS:", "complete" if not problems else "partial", *problems, sep="\n  ")
import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/{STORE}", consolidated=False))
