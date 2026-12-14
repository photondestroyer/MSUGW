# %% [markdown]
# # SMAP/SMOS L3 radiometer soil moisture (NSIDC-0800 v2), CONUS, 2015-03-31 – present → one zarr store on Drive
#
# The combined SMAP/SMOS daily product on the 9 km EASE-Grid 2.0 (doi:10.5067/T94XZ6D4SFBF). SMOS overpasses
# add retrievals between SMAP's, so the last retrieval before a storm is closer in time (plan, Stage 2 repeat).
#
# `LAYERS = "ALL"` (default) takes every layer of the file on the 9 km global grid, as NASA stores it, because
# this product's layout is read from the file rather than assumed. In `TEST_MODE` the log lists the layers found;
# replace `"ALL"` with a `{zarr name: NASA layer}` dict to keep fewer. If NASA's file has no layer on the global
# 9 km grid the run stops and prints the file's layout.
#
# Reading, fail-safes and Earthdata login as in notebook 03.

# %%
# CELL 1: install
!pip -q install "zarr>=3.1" earthaccess h5py pyproj requests 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS
import os, sys, shutil
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

TEST_MODE    = True
LAYERS       = "ALL"        # or {zarr name: NASA layer path}
BLOCK_DAYS   = 32
N_THREADS    = 8
READ_MODE    = "stream"
REBUILD      = False
AUDIT_SAMPLE = 40
FULL_AUDIT   = False
MIN_FREE_GB  = 20.0

DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/smap_smos_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine
for f in ("conus_zarr_engine.py", "conus_ease2.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
sys.path.insert(0, "/content")
import importlib
from datetime import datetime, timedelta
import conus_zarr_engine as E, conus_ease2 as G
importlib.reload(E); importlib.reload(G)
log = E.setup_logging("smap_smos")
run = E.Run("SMAP_SMOS_L3_NSIDC0800", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)

# %%
# CELL 4: run
prod = G.Product(short_name="NSIDC-0800", version="2", t0=datetime(2015, 3, 31), step=timedelta(days=1),
                 time_units="days since 2015-03-31 00:00:00",
                 time_long_name="UTC day of the daily granule (00:00-23:59:59)",
                 layers=LAYERS, n_threads=N_THREADS, read_mode=READ_MODE)
store = G.run_product(prod, run=run, store_name="SMAP_SMOS_L3_NSIDC0800_v2_9km_daily_CONUS.zarr", block=BLOCK_DAYS,
                      test_mode=TEST_MODE, rebuild=REBUILD, audit_sample=AUDIT_SAMPLE, full_audit=FULL_AUDIT,
                      root_attrs=dict(title="SMAP/SMOS L3 radiometer 9 km EASE-Grid soil moisture (NSIDC-0800 v2), "
                                            "CONUS window",
                                      references="https://doi.org/10.5067/T94XZ6D4SFBF",
                                      comment="Values and fill as NASA stores them; every 9 km gridded layer of the "
                                              "file unless LAYERS was restricted."))
print("Layers stored:", *prod.layers.items(), sep="\n  ")

# %%
# CELL 5: look at it
import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/SMAP_SMOS_L3_NSIDC0800_v2_9km_daily_CONUS.zarr", consolidated=False))
