"""setting_derived_wells.nc - the plan's derived setting variables, computed from the files already in OUT:

* aridity index = mean annual precipitation / mean annual reference ET over 1991-2020 (the WMO normal period), with
  P = PRISM 800 m averaged over the 5 x 5 block (= PRISM's 4 km cell, the product RpSy was built with) and
  ET0 = gridMET grass reference ET (pet), plus the UNEP class; a year counts only if every calendar day has a value;
* depth to water = median of each well's daily depth below land surface (USGS 72019; daily mean where USGS computes
  it, else the median, else the midpoint of max and min) and the number of days behind it.
Run after 02, 03 and 04 have written their files."""
import calendar
import os

import numpy as np
import xarray as xr

import ptx

log, run, pieces = ptx.start("setting_derived")
P0, P1 = "1991-01-01", "2020-12-31"
w = ptx.wells()
want_sites = list(w["site_no"])


def annual_mean(daily):
    d = daily.sel(time=slice(P0, P1))
    counts = d.groupby("time.year").count("time")
    yrs = [int(y) for y in counts["year"].values]
    expected = xr.DataArray([366 if calendar.isleap(y) else 365 for y in yrs], coords={"year": yrs}, dims=("year",))
    full = counts == expected
    return d.groupby("time.year").sum("time").where(full).mean("year").compute()


with (xr.open_dataset(os.path.join(ptx.OUT, "prism_ppt_800m_daily_wells.nc"), chunks={"well": 256}) as ds_p,
      xr.open_dataset(os.path.join(ptx.OUT, "gridmet_pet_daily_wells.nc"), chunks={"well": 256}) as ds_e,
      xr.open_dataset(os.path.join(ptx.OUT, "usgs_daily_water_levels_wells.nc"), chunks={"well": 256}) as lv):
    for ds, label in ((ds_p, "PRISM"), (ds_e, "gridMET"), (lv, "USGS levels")):
        if list(ds["site_no"].values) != want_sites:
            raise ptx.E.DataIntegrityError(f"{label} file lists the wells in another order than wells.nc")
    P = annual_mean(ds_p["ppt"].mean(("y5", "x5")))           # 4 km cell = mean of the 5 x 5 block (NaN-aware)
    ET0 = annual_mean(ds_e["pet"])                            # decoded with the lab's scale_factor
    p_val, e_val = P.values.astype("float64"), ET0.values.astype("float64")
    with np.errstate(divide="ignore", invalid="ignore"):
        AI = np.where((e_val > 0) & np.isfinite(p_val) & np.isfinite(e_val), p_val / e_val, np.nan)
    cls = np.select([(AI >= 0) & (AI < 0.05), (AI >= 0.05) & (AI < 0.2), (AI >= 0.2) & (AI < 0.5),
                     (AI >= 0.5) & (AI < 0.65), AI >= 0.65], [1, 2, 3, 4, 5], 0).astype("int8")

    depth = lv["depth_mean"].fillna(lv["depth_median"]).fillna((lv["depth_max"] + lv["depth_min"]) / 2)
    dtw = depth.median("time").compute().values.astype("float64")
    ndays = depth.count("time").compute().values.astype("int32")

pieces.save("all", dict(P=p_val, ET0=e_val, aridity_index=AI.astype("float64"),
                        aridity_class=cls, depth_to_water_median=dtw, depth_days=ndays))
V = lambda dt, fill, **a: dict(dims=("well",), dtype=dt, fill=fill, attrs=a)  # noqa: E731
ptx.write_nc(os.path.join(ptx.OUT, "setting_derived_wells.nc"), dict(well=len(w["lat"])), ptx.well_coords(w),
             {"P": V("float64", np.nan, units="mm yr-1", long_name=f"mean annual PRISM precipitation {P0[:4]}-{P1[:4]} "
                                                                       "(4 km cell = mean of the 800 m block)"),
              "ET0": V("float64", np.nan, units="mm yr-1", long_name=f"mean annual gridMET grass reference ET {P0[:4]}-{P1[:4]}"),
              "aridity_index": V("float64", np.nan, units="1", long_name="P / ET0"),
              "aridity_class": V("int8", None, long_name="UNEP aridity class", flag_values=np.arange(6, dtype="i1"),
                                 flag_meanings="no_data hyper_arid arid semi_arid dry_subhumid humid"),
              "depth_to_water_median": V("float64", np.nan, units="ft",
                                         long_name="median daily depth to water below land surface (USGS 72019)"),
              "depth_days": V("int32", None, long_name="days with a depth value")},
             [("all", {k: (slice(None),) for k in ("P", "ET0", "aridity_index", "aridity_class",
                                                    "depth_to_water_median", "depth_days")})],
             pieces,
             dict(title="Derived setting variables at the study wells",
                  source="prism_ppt_800m_daily_wells.nc, gridmet_pet_daily_wells.nc, usgs_daily_water_levels_wells.nc",
                  comment="UNEP classes: hyper-arid < 0.05 <= arid < 0.2 <= semi-arid < 0.5 <= dry subhumid < 0.65 <= humid. "
                          "A year enters the normal only if every calendar day has a value."))
log.info("aridity classes: %s", np.bincount(cls, minlength=6).tolist())
