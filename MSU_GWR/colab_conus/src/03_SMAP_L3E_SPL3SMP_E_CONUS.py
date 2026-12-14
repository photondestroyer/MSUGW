# %% [markdown]
# # SMAP L3 Enhanced soil moisture (SPL3SMP_E v006), CONUS, 2015-03-31 – present → one zarr store on Drive
#
# NASA's daily 9 km EASE-Grid 2.0 product, every day of the mission, every native cell of the CONUS window,
# values and fill values exactly as NASA stores them. Default layers (as in `SMAP_VOD.ipynb`): DCA soil moisture,
# VOD, retrieval quality flag and surface flag, AM (descending) and PM (ascending). `LAYERS = "ALL"` takes every
# gridded layer of the file. Keep the flags: the plan drops retrievals over frozen or snow-covered ground
# (`surface_flag`) and compares results with and without flagged values (`retrieval_qual_flag` bit 0).
#
# **Reading.** Each granule is 642 MB; only the CONUS window of the chosen layers is streamed (a few MB). If
# streaming fails the granule is downloaded, read and deleted. Blocks of 32 days go to Drive verified, the ledger
# keeps the granule of every day and every day NASA has no granule for, and the audit re-reads blocks from Drive.
#
# **Earthdata login.** Add Colab secrets `EARTHDATA_USERNAME` and `EARTHDATA_PASSWORD` (key icon, left panel),
# or type them when asked.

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
LAYERS       = {                                        # zarr name -> NASA layer; or "ALL"
    "soil_moisture_am":       "Soil_Moisture_Retrieval_Data_AM/soil_moisture_dca",
    "soil_moisture_pm":       "Soil_Moisture_Retrieval_Data_PM/soil_moisture_dca_pm",
    "vod_am":                 "Soil_Moisture_Retrieval_Data_AM/vegetation_opacity_dca",
    "vod_pm":                 "Soil_Moisture_Retrieval_Data_PM/vegetation_opacity_dca_pm",
    "retrieval_qual_flag_am": "Soil_Moisture_Retrieval_Data_AM/retrieval_qual_flag_dca",
    "retrieval_qual_flag_pm": "Soil_Moisture_Retrieval_Data_PM/retrieval_qual_flag_dca_pm",
    "surface_flag_am":        "Soil_Moisture_Retrieval_Data_AM/surface_flag",
    "surface_flag_pm":        "Soil_Moisture_Retrieval_Data_PM/surface_flag_pm",
}
BLOCK_DAYS   = 32
N_THREADS    = 8            # granules read at a time
READ_MODE    = "stream"     # "stream" (CONUS window only; falls back to download) or "download"
REBUILD      = False
AUDIT_SAMPLE = 40
FULL_AUDIT   = False
MIN_FREE_GB  = 20.0

DRIVE_ROOT = "/content/drive/MyDrive/MSUGWR"
CODE_DIR   = f"{DRIVE_ROOT}/colab_conus"
OUT_DIR    = f"{DRIVE_ROOT}/CONUS_zarr" + ("/_test" if TEST_MODE else "")
SCRATCH    = "/content/smap_l3e_scratch" + ("_test" if TEST_MODE else "")

# %%
# CELL 3: engine
for f in ("conus_zarr_engine.py", "conus_ease2.py"):
    shutil.copy(f"{CODE_DIR}/{f}", f"/content/{f}")
sys.path.insert(0, "/content")
import importlib
from datetime import datetime, timedelta
import conus_zarr_engine as E, conus_ease2 as G
importlib.reload(E); importlib.reload(G)
log = E.setup_logging("smap_l3e")
run = E.Run("SMAP_L3E_SPL3SMP_E", OUT_DIR, SCRATCH, min_free_gb=MIN_FREE_GB)

# %%
# CELL 4: run (login, schema from one granule, every block, audit)
prod = G.Product(short_name="SPL3SMP_E", version="006", t0=datetime(2015, 3, 31), step=timedelta(days=1),
                 time_units="days since 2015-03-31 00:00:00",
                 time_long_name="UTC day of the daily granule (00:00-23:59:59)",
                 layers=LAYERS, n_threads=N_THREADS, read_mode=READ_MODE)
store = G.run_product(prod, run=run, store_name="SMAP_L3E_SPL3SMP_E_v006_9km_daily_CONUS.zarr", block=BLOCK_DAYS,
                      test_mode=TEST_MODE, rebuild=REBUILD, audit_sample=AUDIT_SAMPLE, full_audit=FULL_AUDIT,
                      root_attrs=dict(title="SMAP Enhanced L3 radiometer soil moisture (SPL3SMP_E v006), CONUS window",
                                      references="https://nsidc.org/data/spl3smp_e ; O'Neill et al., SMAP L3 enhanced "
                                                 "user guide",
                                      comment="Values and fill as NASA stores them. Recommended quality: "
                                              "retrieval_qual_flag bit 0 == 0. surface_flag bits mark frozen ground, "
                                              "snow/ice, open water and other conditions."))

# %%
# CELL 5: look at it
import xarray as xr
print(xr.open_zarr(f"{OUT_DIR}/SMAP_L3E_SPL3SMP_E_v006_9km_daily_CONUS.zarr", consolidated=False))
