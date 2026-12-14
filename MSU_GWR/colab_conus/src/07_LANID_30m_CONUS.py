# %% [markdown]
# # LANID-US irrigated land, 30 m, CONUS, 1997 – 2017 → one zarr store on Google Drive
#
# Landsat-based Irrigation Dataset v3.0 (Xie, Gibbs and Lark 2021), Zenodo record 5548555: the 21 annual
# irrigation maps (`irrigated`: 1 irrigated, 0 not) on their native 30 m grid, plus every derived layer of the
# record (`irrFreq`, `maxIrrExt`, `irrFreqChange`, `formerIrr`, `irrWholePeriod`, `intermittentIrr`,
# `irrFreqPasture_West`, `irrAreaGain`). A derived layer on the annual maps' grid shares its `y`/`x`; a layer on
# another grid (e.g. `irrAreaGain`, 6 km) keeps its own native grid as `<layer>_y` / `<layer>_x`.
#
# The 2018–2020 maps used in the Ogallala work are not part of this Zenodo record (and lie on a lattice offset by
# ~5 m), so they are not added here: nothing in this store is resampled.
#
# **Fail-safes.** Every Zenodo file is checked against Zenodo's size and MD5; GeoTIFFs come out of the zips with
# zipfile's CRC check and must share the reference grid, dtype and nodata. Blocks (one year × 2048 rows) go to
# Drive verified, enter the ledger with a CRC32, and the audit re-reads blocks from Drive.

# %%
# CELL 1: install
!pip -q install "zarr>=3.1" rasterio requests 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS
import os, sys, shutil
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

TEST_MODE     = True
ZENODO_RECORD = "5548555"      # LANID-US v3.0 (CC-BY-4.0)
STRIP_ROWS    = 2048
REBUILD       = False
AUDIT_SAMPLE  = 40
FULL_AUDIT    = False
MIN_FREE_GB   = 20.0

DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/lanid_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine
for f in ("conus_zarr_engine.py", "conus_raster.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
sys.path.insert(0, "/content")
import importlib
import conus_zarr_engine as E, conus_raster as R
importlib.reload(E); importlib.reload(R)
log = E.setup_logging("lanid")
run = E.Run("LANID_v3_30m", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)
STORE = "LANID_v3_30m_1997-2017_CONUS.zarr"

# %%
# CELL 4: Zenodo files (size + MD5 verified) and where each layer is
import re, time, zipfile
import numpy as np

r = None
for attempt in range(1, 6):
    try:
        r = run.http.get(f"https://zenodo.org/api/records/{ZENODO_RECORD}", timeout=60)
        r.raise_for_status()
        break
    except Exception as e:                                   # noqa: BLE001
        log.warning("Zenodo attempt %d: %s", attempt, e)
        time.sleep(20 * attempt)
else:
    raise E.PipelineStop("Zenodo could not be reached. Nothing is lost - run again later.")
rec = r.json()
FILES = {f["key"]: dict(url=f["links"]["self"], size=int(f["size"]), md5=f["checksum"].split(":", 1)[1])
         for f in rec["files"]}
VERSION = rec["metadata"].get("version")
log.info("Zenodo %s (LANID-US %s): %s", ZENODO_RECORD, VERSION, ", ".join(FILES))


def get(name):
    info = FILES[name]
    path = os.path.join(run.raw, name)
    run.download(info["url"], path, expect_size=info["size"], expect_md5=info["md5"])
    return path


LAYERS = {}                                   # layer -> (zenodo file, zip member or None)
for name in FILES:
    if name.lower().endswith(".zip") and not name.startswith("groundReference"):
        with zipfile.ZipFile(get(name)) as z:
            for m in z.namelist():
                if m.lower().endswith(".tif"):
                    LAYERS[os.path.splitext(os.path.basename(m))[0]] = (name, m)
    elif name.lower().endswith(".tif"):
        LAYERS[name[:-4]] = (name, None)
ANNUAL = sorted((int(re.fullmatch(r"lanid(\d{4})", k).group(1)), k) for k in LAYERS if re.fullmatch(r"lanid\d{4}", k))
DERIVED = sorted(k for k in LAYERS if not re.fullmatch(r"lanid\d{4}", k))
log.info("Annual maps %d-%d (%d), derived layers: %s", ANNUAL[0][0], ANNUAL[-1][0], len(ANNUAL), DERIVED)


def tif(layer):
    zname, member = LAYERS[layer]
    return R.extract(get(zname), member, os.path.join(run.raw, "tif")) if member else get(zname)

# %%
# CELL 5: schema, then every block
ref = R.grid_of(tif(ANNUAL[0][1]))
y, x = R.centres(ref)
coords = {"year": (("year",), np.array([a for a, _ in ANNUAL], "int16"), dict(long_name="map year")),
          "y": (("y",), y, dict(units="m", standard_name="projection_y_coordinate")),
          "x": (("x",), x, dict(units="m", standard_name="projection_x_coordinate"))}
variables = {"irrigated": E.Var(("year", "y", "x"), ref["dtype"], np.dtype(ref["dtype"]).type(ref["nodata"])
                                if ref["nodata"] is not None else None,
                                shards=(1, STRIP_ROWS, len(x)), chunks=(1, 1024, 1024),
                                attrs=dict(long_name="LANID annual irrigation map (lanidYYYY): 1 irrigated, 0 not irrigated",
                                           source_layers="lanid1997 ... lanid2017"))}
DGRID = {}
for d in DERIVED:
    g = R.grid_of(tif(d))
    DGRID[d] = g
    if R.same_grid(g, ref):
        dims = ("y", "x")
    else:                                            # its own native grid
        dy, dx = R.centres(g)
        coords[f"{d}_y"] = ((f"{d}_y",), dy, dict(units="m", long_name=f"cell centre of {d}'s own grid"))
        coords[f"{d}_x"] = ((f"{d}_x",), dx, dict(units="m", long_name=f"cell centre of {d}'s own grid"))
        dims = (f"{d}_y", f"{d}_x")
        log.info("%s is on its own grid (%d x %d, %.0f m)", d, g["height"], g["width"], g["transform"][0])
    variables[d] = E.Var(dims, g["dtype"], None if g["nodata"] is None else np.dtype(g["dtype"]).type(g["nodata"]),
                         shards=(STRIP_ROWS, g["width"]), chunks=(1024, 1024),
                         attrs=dict(long_name=f"LANID derived layer {d}", crs_wkt=g["crs"],
                                    geotransform=list(g["transform"])))
store = E.ZarrStore(run, STORE, extendable=())
store.define(coords, variables, dict(
    title="LANID-US v3.0 annual irrigation maps and derived layers, 30 m, conterminous US",
    source=f"https://doi.org/10.5281/zenodo.{ZENODO_RECORD} (LANID-US version {VERSION})",
    references="Xie, Gibbs and Lark 2021, ESSD 13, 5689, doi:10.5194/essd-13-5689-2021; Xie and Lark 2021, RSE 260, "
               "112445, doi:10.1016/j.rse.2021.112445",
    crs_wkt=ref["crs"], geotransform=list(ref["transform"]),
    comment="Values and nodata as distributed; no resampling.", Conventions="CF-1.10"), rebuild=REBUILD)


def load_annual(block, need):
    i, rows = block.sl("year").start, block.sl("y")
    yr, layer = ANNUAL[i]
    path = tif(layer)
    R.check_grid(path, ref, layer)
    for f in os.listdir(os.path.join(run.raw, "tif")):      # maps of earlier years are done
        m = re.fullmatch(r"lanid(\d{4})\.tif", f)
        if m and int(m.group(1)) < yr:
            os.remove(os.path.join(run.raw, "tif", f))
    return {"irrigated": R.read_rows(path, rows.start, rows.stop)[None]}, dict(layer=layer)


def derived_loader(d):
    def load(block, need):
        rows = store.full_slices(d, block)[0]            # a small layer is a single block with no block dim
        path = tif(d)
        R.check_grid(path, DGRID[d], d)
        return {d: R.read_rows(path, rows.start, rows.stop)}, dict(layer=d)
    return load


store.run_phase(["irrigated"], load_annual, select="test" if TEST_MODE else None)
for d in DERIVED:
    store.run_phase([d], derived_loader(d), select="test" if TEST_MODE else None)

# %%
# CELL 6: audit, status
problems = store.audit([["irrigated"]] + [[d] for d in DERIVED], sample=AUDIT_SAMPLE, full=FULL_AUDIT)
store.set_attrs(processing_status="complete" if not problems else "partial", audit_problems="; ".join(problems))
run.event("finished", problems=problems, totals=run.totals)
print("STATUS:", "complete" if not problems else "partial", *problems, sep="\n  ")
import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/{STORE}", consolidated=False))
