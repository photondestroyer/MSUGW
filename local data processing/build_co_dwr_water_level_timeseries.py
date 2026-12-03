"""Colorado DWR depth-to-water measurements -> merged_datasets/CO_DWR_wells_water_level_timeseries.nc (2026-12-01).

Source: merged_datasets/extension_downloads_2026-11-30/raw/co_dwr_measurements.json, written by
pilot.replication.fetch_extension.co_dwr_measurements (every measurement of the 1,538 DWR wells in 12 eastern
Colorado counties whose record overlaps 2011-2024; owner and contact names never stored). Same layout as
HPA_wells_water_level_timeseries.nc: CF-1.9 timeSeries, station axis plus an obs axis with station_index.
Values are as DWR gives them; no filter (the Jan-Apr / one-median-per-well-year rules live in rep_thickness)."""
import datetime as dt
import json
import os

import numpy as np
import xarray as xr

ROOT = os.path.join(os.path.dirname(__file__), "..", "merged_datasets")
SRC = os.path.join(ROOT, "extension_downloads_2026-11-30", "raw", "co_dwr_measurements.json")
OUT = os.path.join(ROOT, "CO_DWR_wells_water_level_timeseries.nc")


def main():
    wells = json.load(open(SRC))
    ids = sorted(wells, key=int)
    st = {k: [] for k in ("well_id", "lat", "lon", "usgs_site_no", "aquifer", "county", "elevation")}
    idx, times, years, dtw = [], [], [], []
    for i, k in enumerate(ids):
        w = wells[k]
        st["well_id"].append(f"CODWR:{k}")
        st["lat"].append(np.nan if w["latitude"] is None else w["latitude"])
        st["lon"].append(np.nan if w["longitude"] is None else w["longitude"])
        st["usgs_site_no"].append(w.get("usgsSiteId") or "")
        st["aquifer"].append(w.get("aquifers") or "")
        st["county"].append(w.get("county") or "")
        st["elevation"].append(np.nan if w.get("elevation") is None else w["elevation"])
        for d, v in w["m"]:
            idx.append(i)
            times.append(np.datetime64(d[:10]) if d else np.datetime64("NaT"))   # local date as DWR gives it
            years.append(int(d[:4]) if d else -1)
            dtw.append(np.nan if v is None else float(v))
    ds = xr.Dataset(
        {"well_id": ("station", st["well_id"], dict(long_name="Well identifier: CODWR, colon, DWR wellId",
                                                   cf_role="timeseries_id")),
         "usgs_site_no": ("station", st["usgs_site_no"], dict(long_name="USGS site number where DWR gives one")),
         "aquifer": ("station", st["aquifer"], dict(long_name="Aquifer(s) as given by DWR (blank if none)")),
         "county": ("station", st["county"], dict(long_name="County (Colorado)")),
         "elevation": ("station", np.array(st["elevation"]), dict(long_name="Land-surface elevation as given by DWR",
                                                                  units="ft")),
         "station_index": ("obs", np.array(idx, "int32"), dict(long_name="Row of the station axis of this record",
                                                               instance_dimension="station")),
         "year": ("obs", np.array(years, "int16"), dict(long_name="Calendar year of the measurement (-1: no date)")),
         "depth_to_water": ("obs", np.array(dtw), dict(long_name="Depth to water below land surface", units="ft",
                                                       positive="down", comment="NaN where DWR gives no value."))},
        coords={"lat": ("station", np.array(st["lat"]), dict(long_name="Latitude of well", standard_name="latitude",
                                                            units="degrees_north")),
                "lon": ("station", np.array(st["lon"]), dict(long_name="Longitude of well", standard_name="longitude",
                                                            units="degrees_east")),
                "time": ("obs", np.array(times, "datetime64[ns]"), dict(long_name="Date of the measurement (local)",
                                                                         standard_name="time"))},
        attrs=dict(Conventions="CF-1.9", featureType="timeSeries",
                   title="Colorado DWR wells: depth-to-water measurements (eastern Colorado, High Plains extension)",
                   summary="Every DWR measurement of the 1,538 wells in Adams, Arapahoe, Elbert, Kit Carson, Lincoln, "
                           "Logan, Morgan, Phillips, Sedgwick, Washington, Weld and Yuma counties whose period of "
                           "record overlaps 2011-2024. Owner and contact names were never stored.",
                   institution="Colorado Division of Water Resources (CDSS)",
                   source="https://dwr.state.co.us/Rest/GET/api/v2/groundwater/waterlevels/wellmeasurements/",
                   date_downloaded="2026-11-30",
                   history=f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ} created by "
                           "build_co_dwr_water_level_timeseries.py from co_dwr_measurements.json"))
    # self-check: every well and every measurement carried over
    assert ds.sizes["station"] == len(wells) and ds.sizes["obs"] == sum(len(w["m"]) for w in wells.values())
    tmp = OUT + ".part"
    ds.to_netcdf(tmp)
    os.replace(tmp, OUT)
    print(OUT, ds.sizes["station"], "wells,", ds.sizes["obs"], "measurements")


if __name__ == "__main__":
    main()
