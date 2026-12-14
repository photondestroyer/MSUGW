# %% [markdown]
# # SMAP L4 surface and root-zone soil moisture (SPL4SMGP v008), CONUS, 2015-03-31 – present, 3-hourly
#
# NASA's model-assimilated 9 km EASE-Grid 2.0 product (the plan's optional comparison), every 3-hourly step of the
# record, every native cell of the CONUS window, values as NASA stores them. The time label is the centre of the
# 3-hour window (01:30, 04:30, … UTC), as in NASA's file names.
#
# Default layers: `sm_surface` (0–5 cm), `sm_rootzone` (0–100 cm), `sm_profile` (surface to bedrock). Add any other
# `Geophysical_Data/...` layer, or set `LAYERS = "ALL"` (about 40 layers; large).
#
# **Reading.** Each granule is 144 MB and there are about 34,000; only the CONUS window of the chosen layers is
# streamed. Blocks of 64 steps (8 days). Fail-safes and Earthdata login as in notebook 03.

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
LAYERS       = {"sm_surface":  "Geophysical_Data/sm_surface",
                "sm_rootzone": "Geophysical_Data/sm_rootzone",
                "sm_profile":  "Geophysical_Data/sm_profile"}
BLOCK_STEPS  = 64           # 3-hourly steps per shard (8 days)
N_THREADS    = 8
READ_MODE    = "stream"
REBUILD      = False
AUDIT_SAMPLE = 40
FULL_AUDIT   = False
MIN_FREE_GB  = 20.0

DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/smap_l4_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine
for f in ("conus_zarr_engine.py", "conus_ease2.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
sys.path.insert(0, "/content")
import importlib
from datetime import datetime, timedelta
import conus_zarr_engine as E, conus_ease2 as G
importlib.reload(E); importlib.reload(G)
log = E.setup_logging("smap_l4")
run = E.Run("SMAP_L4_SPL4SMGP", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)

# %%
# CELL 4: run
prod = G.Product(short_name="SPL4SMGP", version="008", t0=datetime(2015, 3, 31, 1, 30), step=timedelta(hours=3),
                 label_offset=timedelta(hours=1, minutes=30),
                 time_units="minutes since 2015-03-31 01:30:00",
                 time_long_name="centre of the 3-hour window of the granule (UTC)",
                 layers=LAYERS, n_threads=N_THREADS, read_mode=READ_MODE)
store = G.run_product(prod, run=run, store_name="SMAP_L4_SPL4SMGP_v008_9km_3hourly_CONUS.zarr", block=BLOCK_STEPS,
                      test_mode=TEST_MODE, rebuild=REBUILD, audit_sample=AUDIT_SAMPLE, full_audit=FULL_AUDIT,
                      root_attrs=dict(title="SMAP L4 global 3-hourly 9 km soil moisture (SPL4SMGP v008), CONUS window",
                                      references="https://nsidc.org/data/spl4smgp ; Reichle et al., SMAP L4 product "
                                                 "specification",
                                      comment="Model-based (land data assimilation); values and fill as NASA stores "
                                              "them."))

# %%
# CELL 5: look at it
import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/SMAP_L4_SPL4SMGP_v008_9km_3hourly_CONUS.zarr", consolidated=False))
