"""Open every NetCDF in OUT, read each variable completely in bounded-RAM slices (proves every compressed chunk
decodes without OOM on multi-GB files like PRISM), check that well count and order match wells.nc, and write
OUT/README.md: one section per file with its dimensions, variables, time coverage, source and comment."""
import glob
import os

import netCDF4 as nc4
import numpy as np

import ptx

log, run, _ = ptx.start("inventory")
w = ptx.wells()
order = list(w["site_no"])
n_malakar = int(np.sum(w["in_malakar"] == 1))
SLICE_BUDGET = 128 << 20                                      # read at most ~128 MB per slice so PRISM never OOMs


def verify_var_decodes(v):
    if v.ndim == 0 or v.size == 0:
        np.asarray(v[:])
        return
    itemsize = v.dtype.itemsize if hasattr(v.dtype, "itemsize") and v.dtype.itemsize else 8
    total_bytes = int(v.size) * itemsize
    if total_bytes <= SLICE_BUDGET:
        np.asarray(v[:])
        return
    row_bytes = max(1, (int(v.size) // v.shape[0]) * itemsize)
    step = max(1, SLICE_BUDGET // row_bytes)
    for i0 in range(0, v.shape[0], step):
        np.asarray(v[i0:min(v.shape[0], i0 + step)])


lines = ["# Plan-scope data at the study wells", "",
         "Data for *Storm Size, Storm Spacing and Soil Moisture as Controls on Aquifer Recharge* (research plan, "
         "27 Nov 2026): the 485 RpSy wells of Malakar et al. (2025) and the Stage 4 USGS wells with daily water "
         "levels in the conterminous US. Every file lists the wells in the order of `wells.nc` (`site_no`); "
         "`recharge_rpsy_malakar2025.nc` holds only the 485 RpSy wells, which come first.", "",
         "Open with `xarray.open_dataset(path)`: fill values decode to NaN and packed integers are scaled; "
         "`mask_and_scale=False` gives the values exactly as stored.", ""]
problems = []
for path in sorted(glob.glob(os.path.join(ptx.OUT, "*.nc"))):
    name = os.path.basename(path)
    try:
        with nc4.Dataset(path) as ds:
            ds.set_auto_maskandscale(False)
            for v in ds.variables.values():
                verify_var_decodes(v)                         # decode every compressed chunk cleanly
            if "site_no" in ds.variables:
                s = list(ds["site_no"][:])
                want_n = n_malakar if name == "recharge_rpsy_malakar2025.nc" else len(order)
                if len(s) != want_n:
                    problems.append(f"{name}: expected {want_n} wells, found {len(s)}")
                elif s != order[:want_n]:
                    problems.append(f"{name}: wells are not in the order of wells.nc")
            dims = ", ".join(f"{d} {len(ds.dimensions[d])}" for d in ds.dimensions)
            lines += [f"## `{name}` ({ptx.E.human(os.path.getsize(path))})", "", f"**{getattr(ds, 'title', '')}**", "",
                      f"Dimensions: {dims}."]
            if "time" in ds.variables:
                t = nc4.num2date(ds["time"][[0, -1]], ds["time"].units, getattr(ds["time"], "calendar", "standard"))
                lines.append(f"Time: {t[0]} to {t[1]}.")
            lines += ["", "| variable | dims | units | description |", "|---|---|---|---|"]
            for k, v in ds.variables.items():
                if k in ds.dimensions or k in ("site_no", "lat", "lon"):
                    continue
                lines.append(f"| `{k}` | {', '.join(v.dimensions)} | {getattr(v, 'units', '')} | "
                             f"{getattr(v, 'long_name', '')} |")
            lines += ["", f"Source: {getattr(ds, 'source', '')}"]
            if getattr(ds, "comment", ""):
                lines.append(f"Note: {ds.comment}")
            lines.append("")
        log.info("%s read completely", name)
    except Exception as e:                                    # noqa: BLE001
        problems.append(f"{name}: unreadable or corrupt ({e})")
        log.error("%s FAILED decode: %s", name, e)

expected_local = ("prism_ppt_800m_daily_wells.nc", "annual_nlcd_landcover_wells.nc", "setting_derived_wells.nc")
absent_local = [f for f in expected_local if not os.path.exists(os.path.join(ptx.OUT, f))]
smap = ("smap_l3e_spl3smp_e_daily_wells.nc", "smap_smos_l3_nsidc0800_daily_wells.nc", "smap_l4_spl4smgp_3hourly_wells.nc")
absent_smap = [f for f in smap if not os.path.exists(os.path.join(ptx.OUT, f))]
lines += ["## Not here", ""]
if absent_local:
    lines.append("* Pulls not yet in `plan_scope_nc` (run `10_plan_scope_pulls_runner.ipynb` or `scope_pull/` scripts): "
                 + ", ".join(f"`{f}`" for f in absent_local) + ".")
if absent_smap:
    lines.append("* SMAP soil moisture is produced in Colab by `colab_conus/09_SMAP_at_study_wells.ipynb` (PRODUCT = "
                 "\"l3e\", \"smapsmos\", \"l4\") into `MyDrive/MSUGWR/plan_scope_nc/`; copy the files here, then run "
                 "11_inventory.py again. Missing now: " + ", ".join(f"`{f}`" for f in absent_smap) + ".")
lines += [
    "* GRACE total water storage: context only in the plan, not used in any estimate.",
    "* GROW wells: optional in the plan (Stage 4 'can be added').", ""]
if problems:
    lines += ["## Problems found", ""] + [f"* {p}" for p in problems]
with open(os.path.join(ptx.OUT, "README.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
log.info("README.md written; %s", "no problem" if not problems else problems)
