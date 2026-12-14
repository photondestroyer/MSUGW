# %% [markdown]
# # Plan-scope pulls on Colab: PRISM 800 m and Annual NLCD at the study wells, then the derived settings
#
# Runs the same tested scripts as on the local machine (`MyDrive/MSUGWR/scope_pull/*.py`), with their work on Drive:
# saved pieces and ledgers in `MyDrive/MSUGWR/plan_scope_work/<job>/`, finished files in `MyDrive/MSUGWR/plan_scope_nc/`,
# raw downloads and temporary NetCDF builds on Colab's local SSD (copied to Drive with size + MD5 verification). Each
# script resumes from its pieces, so the local machine's progress carries over (PRISM's request log too, so PRISM's
# 2-downloads-per-24-h rule is still respected).
#
# **PRISM fallbacks.** Connection dropped before any reply (or DNS/connect failure): not counted, retried with backoff.
# Stall / broken or partial transfer / bad zip / 429 / 5xx: counted, retried once (never a third request in 24 h).
# Refusal page, or a day whose two requests are used up: that piece is set aside and the run continues; set-aside
# pieces are retried when their window opens (waiting in-session up to `MAX_WAIT_H`). 20 failures in a row: 10-min
# pause, up to 6.
#
# **This notebook's fallbacks.** Each script runs in its own process; an unexpected crash or a stalled process (no log
# output for `STALL_MIN` minutes outside a PRISM quota wait) restarts it from its saved pieces (up to `RESTARTS`
# times); a clean stop (`PipelineStop` / `DataIntegrityError`) is reported, and running the notebook again later
# resumes. If Colab disconnects, Run all again.

# %%
# CELL 1: install
!pip -q install netCDF4 rasterio pyproj shapely h5py "zarr>=3.1" dask xarray 2>&1 | tail -2

# %%
# CELL 2: Drive and SETTINGS
import os, sys, shutil, glob
if not os.path.ismount("/content/drive"):
    from google.colab import drive
    drive.mount("/content/drive")

PARALLEL   = ["03_prism_800m.py", "06_nlcd.py"]          # run side by side
AFTER      = ["10_setting_derived.py", "11_inventory.py"]  # run once all inputs are in plan_scope_nc
RESTARTS   = 3                                             # automatic restarts after an unexpected crash or stall
STALL_MIN  = 45                                            # restart if log has no update for this long (outside PRISM wait)
MAX_WAIT_H = 10                                            # PRISM: longest in-session wait for a 24-h window

DRIVE = "/content/drive/MyDrive/MSUGWR"
os.environ.update(
    PTX_CODE="/content/code",
    PTX_OUT=f"{DRIVE}/plan_scope_nc",
    PTX_WORK=f"{DRIVE}/plan_scope_work",
    PTX_SCRATCH="/content/ptx_scratch",
    PTX_MALAKAR=f"{DRIVE}/malakar_2025_zenodo_13323242/extracted",
    PRISM_MAX_WAIT_H=str(MAX_WAIT_H),
)
for d in ("/content/code", "/content/scope_pull", "/content/ptx_scratch", "/content/logs"):
    os.makedirs(d, exist_ok=True)
for f in ("conus_zarr_engine.py", "conus_ease2.py", "conus_raster.py"):
    shutil.copy(f"{DRIVE}/colab_conus/{f}", "/content/code/")
for f in glob.glob(f"{DRIVE}/scope_pull/*.py"):
    shutil.copy(f, "/content/scope_pull/")
print("scripts:", sorted(os.listdir("/content/scope_pull")))

# %%
# CELL 3: run PARALLEL side by side, restart crashes/stalls, report clean stops
import subprocess, time

_handles = {}


def start(script):
    if script in _handles:
        try:
            _handles[script].close()
        except OSError:
            pass
    out = open(f"/content/logs/{script}.out", "a")
    _handles[script] = out
    return subprocess.Popen([sys.executable, "-u", script], cwd="/content/scope_pull", stdout=out,
                            stderr=subprocess.STDOUT)


def status_of(script):
    """Return (last_nonempty_line, latest_mtime) across the Drive log and local stdout."""
    job = script.split("_", 1)[1][:-3]                       # 03_prism_800m.py -> prism_800m (its log on Drive)
    best_line, best_mtime = "(starting)", 0.0
    for path in (f"{os.environ['PTX_WORK']}/{job}.log", f"/content/logs/{script}.out"):
        try:
            mt = os.path.getmtime(path)
            with open(path, errors="replace") as f:
                f.seek(0, os.SEEK_END)
                f.seek(max(0, f.tell() - 8192))
                lines = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
            if mt > best_mtime:
                best_mtime = mt
                if lines:
                    best_line = lines[-1][-160:]
            elif lines and best_line == "(starting)":
                best_line = lines[-1][-160:]
        except OSError:
            pass
    return best_line, best_mtime


t0 = time.time()
procs = {s: start(s) for s in PARALLEL}
last_act = {s: time.time() for s in PARALLEL}
restarts = {s: 0 for s in PARALLEL}
result = {}
try:
    while procs:
        time.sleep(60)
        now = time.time()
        elapsed = f"{(now - t0) / 60:5.1f}m"
        for s, p in list(procs.items()):
            line, mtime = status_of(s)
            if mtime > last_act[s]:
                last_act[s] = mtime
            print(f"{time.strftime('%H:%M')} [{elapsed}] {s:22s} {line}")
            code = p.poll()
            if code is None:
                waiting_prism = "waiting" in line.lower() and "prism" in line.lower()
                stalled_min = (now - last_act[s]) / 60.0
                if not waiting_prism and stalled_min >= STALL_MIN:
                    print(f"   {s} stalled for {stalled_min:.0f} min with no log update; terminating to restart")
                    p.terminate()
                    try:
                        p.wait(timeout=30)
                    except subprocess.TimeoutExpired:
                        p.kill()
                        p.wait(timeout=15)
                    code = -99
                else:
                    continue
            with open(f"/content/logs/{s}.out", errors="replace") as f:
                f.seek(0, os.SEEK_END)
                f.seek(max(0, f.tell() - 4096))
                tail = f.read()
            if code == 0:
                result[s] = "finished"
            elif "DataIntegrityError" in tail:
                result[s] = "DATA INTEGRITY STOP: " + tail.strip().splitlines()[-1][-300:]
            elif "PipelineStop" in tail:
                result[s] = "stopped cleanly: " + tail.strip().splitlines()[-1][-300:]
            elif restarts[s] < RESTARTS:
                restarts[s] += 1
                why = "stalled" if code == -99 else f"crashed (exit {code})"
                print(f"   {s} {why}; restart {restarts[s]} of {RESTARTS} from its saved pieces")
                time.sleep(60)
                procs[s] = start(s)
                last_act[s] = time.time()
                continue
            else:
                result[s] = f"failed after {RESTARTS + 1} attempts; last output:\n" + tail[-1500:]
            del procs[s]
        print()
finally:
    for h in _handles.values():
        try:
            h.close()
        except OSError:
            pass
for s, r in result.items():
    print(f"{s}: {r}\n")

# %%
# CELL 4: derived settings and the folder inventory (needs PRISM, gridMET and USGS files in plan_scope_nc)
need = ["prism_ppt_800m_daily_wells.nc", "gridmet_pet_daily_wells.nc", "usgs_daily_water_levels_wells.nc"]
missing = [f for f in need if not os.path.exists(f"{os.environ['PTX_OUT']}/{f}")]
if missing:
    print("Not yet - missing required inputs for 10_setting_derived.py:", missing,
          "\nRun cell 3 again (it resumes), then this cell.")
else:
    if not os.path.exists(f"{os.environ['PTX_OUT']}/annual_nlcd_landcover_wells.nc"):
        print("Note: annual_nlcd_landcover_wells.nc is not in plan_scope_nc yet (10_setting_derived does not need it).")
    for s in AFTER:
        r = subprocess.run([sys.executable, "-u", s], cwd="/content/scope_pull", capture_output=True, text=True)
        print(s, "->", "ok" if r.returncode == 0 else "FAILED", "\n", (r.stdout + r.stderr)[-1500:])
        if r.returncode != 0:
            break
    readme = f"{os.environ['PTX_OUT']}/README.md"
    if os.path.exists(readme):
        print(open(readme, encoding="utf-8").read()[:3500])
