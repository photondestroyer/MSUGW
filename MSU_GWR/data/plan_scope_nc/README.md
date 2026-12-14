# Plan-scope data at the study wells

Data for *Storm Size, Storm Spacing and Soil Moisture as Controls on Aquifer Recharge* (research plan, 27 Nov 2026): the 485 RpSy wells of Malakar et al. (2025) and the Stage 4 USGS wells with daily water levels in the conterminous US. Every file lists the wells in the order of `wells.nc` (`site_no`); `recharge_rpsy_malakar2025.nc` holds only the 485 RpSy wells, which come first.

Open with `xarray.open_dataset(path)`: fill values decode to NaN and packed integers are scaled; `mask_and_scale=False` gives the values exactly as stored.

## `annual_nlcd_landcover_wells.nc` (14.8 MB)

**Annual NLCD land cover at the study wells**

Dimensions: well 6912, year 41, lc_class 16.

| variable | dims | units | description |
|---|---|---|---|
| `lndcov` | well, year |  | Annual NLCD land cover class of the 30 m cell containing the well |
| `frac_1km` | well, year, lc_class | 1 | fraction of mapped 30 m cells of each class within 1 km |
| `frac_5km` | well, year, lc_class | 1 | fraction of mapped 30 m cells of each class within 5 km |

Source: https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/data-bundles/ (Annual NLCD C1V2 LndCov)
Note: Wells located from NAD83 lat/lon; circles drawn on the 30 m grid.

## `gridmet_pet_daily_wells.nc` (50.3 MB)

**gridMET daily grass reference ET (ETo) at the study wells**

Dimensions: well 6912, time 16773.
Time: 1981-01-01 00:00:00 to 2026-12-03 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `cell_lat` | well | degrees_north | gridMET cell centre |
| `cell_lon` | well | degrees_east | gridMET cell centre |
| `pet` | well, time | mm | pet |
| `status` | time |  |  |

Source: https://www.northwestknowledge.net/metdata/data/pet_<year>.nc (Climatology Lab)

## `lanid_irrigation_wells.nc` (880.6 KB)

**LANID-US v3.0 irrigation at the study wells**

Dimensions: well 6912, year 21.

| variable | dims | units | description |
|---|---|---|---|
| `irrigated` | well, year |  | LANID annual map at the well's 30 m cell: 1 irrigated, 0 not |
| `irr_frac_1km` | well, year | 1 | irrigated fraction of 30 m cells within 1 km |
| `irr_frac_5km` | well, year | 1 | irrigated fraction of 30 m cells within 5 km |
| `formerIrr` | well |  | LANID derived layer formerIrr at the well's cell (its own 30 m grid) |
| `intermittentIrr` | well |  | LANID derived layer intermittentIrr at the well's cell (its own 30 m grid) |
| `irrAreaGain` | well |  | LANID derived layer irrAreaGain at the well's cell (its own 6000 m grid) |
| `irrFreq` | well |  | LANID derived layer irrFreq at the well's cell (its own 30 m grid) |
| `irrFreqChange` | well |  | LANID derived layer irrFreqChange at the well's cell (its own 30 m grid) |
| `irrFreqPasture_West` | well |  | LANID derived layer irrFreqPasture_West at the well's cell (its own 30 m grid) |
| `irrWholePeriod` | well |  | LANID derived layer irrWholePeriod at the well's cell (its own 30 m grid) |
| `maxIrrExt` | well |  | LANID derived layer maxIrrExt at the well's cell (its own 30 m grid) |

Source: https://doi.org/10.5281/zenodo.5548555
Note: Values as distributed; 255 = the well lies outside the map.

## `polaris_soil_texture_wells.nc` (834.0 KB)

**POLARIS v1.0 soil texture at the study wells**

Dimensions: well 6912, depth 6.

| variable | dims | units | description |
|---|---|---|---|
| `depth_bottom` | depth | cm |  |
| `sand` | well, depth | % | POLARIS sand percentage (mean) |
| `silt` | well, depth | % | POLARIS silt percentage (mean) |
| `clay` | well, depth | % | POLARIS clay percentage (mean) |

Source: http://hydrology.cee.duke.edu/POLARIS/PROPERTIES/v1.0

## `prism_ppt_800m_daily_wells.nc` (1.9 GB)

**PRISM daily precipitation (800 m) around the study wells**

Dimensions: well 6912, time 16775, y5 5, x5 5.
Time: 1981-01-01 00:00:00 to 2026-12-05 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `cell_lat` | well, y5 | degrees_north | 800 m cell centre latitude |
| `cell_lon` | well, x5 | degrees_east | 800 m cell centre longitude |
| `prism_row0` | well |  | first 800 m row of the block in PRISM's grid |
| `prism_col0` | well |  | first 800 m column of the block |
| `well_row` | well |  | row of the well's own 800 m cell in the block |
| `well_col` | well |  | column of the well's own 800 m cell |
| `ppt` | well, time, y5, x5 | mm | PRISM daily precipitation, 800 m (AN) |
| `grid_count` | time |  | PRISM release number of the grid when read (8 = final) |

Source: https://services.nacse.org/prism/data/get/us/800m/ppt/<YYYYMMDD> (PRISM Climate Group, Oregon State University)

## `recharge_rpsy_malakar2025.nc` (25.3 MB)

**Daily RpSy and RpSyu at the 485 wells**

Dimensions: well 485, time 14609.
Time: 1982-10-02 00:00:00 to 2022-09-30 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `rpsy` | well, time | m | daily recharge per unit specific yield (RpSy) |
| `rpsyu` | well, time | m | RpSy with specific yield varying with water-table depth |

Source: Malakar et al. 2025, ESSD 17, 1515-1528; data doi:10.5281/zenodo.13323242 (RpSy Data.zip)
Note: Copied value for value from the published CSVs (float64). RpSy is recharge per unit specific yield, not a recharge volume; magnitudes are not comparable between wells.

## `setting_derived_wells.nc` (664.8 KB)

**Derived setting variables at the study wells**

Dimensions: well 6912.

| variable | dims | units | description |
|---|---|---|---|
| `P` | well | mm yr-1 | mean annual PRISM precipitation 1991-2020 (4 km cell = mean of the 800 m block) |
| `ET0` | well | mm yr-1 | mean annual gridMET grass reference ET 1991-2020 |
| `aridity_index` | well | 1 | P / ET0 |
| `aridity_class` | well |  | UNEP aridity class |
| `depth_to_water_median` | well | ft | median daily depth to water below land surface (USGS 72019) |
| `depth_days` | well |  | days with a depth value |

Source: prism_ppt_800m_daily_wells.nc, gridmet_pet_daily_wells.nc, usgs_daily_water_levels_wells.nc
Note: UNEP classes: hyper-arid < 0.05 <= arid < 0.2 <= semi-arid < 0.5 <= dry subhumid < 0.65 <= humid. A year enters the normal only if every calendar day has a value.

## `smap_l3e_spl3smp_e_daily_wells.nc` (165.7 MB)

**SPL3SMP_E v006 soil moisture at the study wells (9 km cell containing each well)**

Dimensions: well 6912, time 4268.
Time: 2015-03-31 00:00:00 to 2026-12-05 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `ease2_row` | well |  | row of the well's cell, EASE-Grid 2.0 global 9 km |
| `ease2_col` | well |  | column of the well's cell, EASE-Grid 2.0 global 9 km |
| `sm_am` | well, time | cm**3/cm**3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `qual_am` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `surf_am` | well, time |  | Bit flags that record ambient surface conditions for the grid cell |
| `time_am` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `sm_pm` | well, time | cm**3/cm**3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `qual_pm` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `surf_pm` | well, time |  | Bit flags that record ambient surface conditions for the grid cell |
| `time_pm` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `granule_present` | time |  | 1 = NASA has a granule for the step, 0 = none (values are fill) |

Source: NASA NSIDC DAAC SPL3SMP_E version 006, read with earthaccess
Note: Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC. SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag bits mark frozen ground, snow/ice and water. SPL4SMGP is model-based (land data assimilation).

## `smap_l3e_spl3smp_e_daily_wells_TEST.nc` (6.5 MB)

**SPL3SMP_E v006 soil moisture at the study wells (9 km cell containing each well)**

Dimensions: well 6912, time 4266.
Time: 2015-03-31 00:00:00 to 2026-12-03 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `ease2_row` | well |  |  |
| `ease2_col` | well |  |  |
| `sm_am` | well, time | cm**3/cm**3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `qual_am` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `surf_am` | well, time |  | Bit flags that record ambient surface conditions for the grid cell |
| `time_am` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `sm_pm` | well, time | cm**3/cm**3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `qual_pm` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `surf_pm` | well, time |  | Bit flags that record ambient surface conditions for the grid cell |
| `time_pm` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `granule_present` | time |  |  |

Source: NASA NSIDC DAAC SPL3SMP_E version 006, read with earthaccess
Note: Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC. SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag bits mark frozen ground, snow/ice and water. SPL4SMGP is model-based (land data assimilation).

## `smap_l4_spl4smgp_3hourly_wells.nc` (188.7 MB)

**SPL4SMGP v008 soil moisture at the study wells (9 km cell containing each well)**

Dimensions: well 6912, time 34136.
Time: 2015-03-31 01:30:00 to 2026-12-04 22:30:00.

| variable | dims | units | description |
|---|---|---|---|
| `ease2_row` | well |  | row of the well's cell, EASE-Grid 2.0 global 9 km |
| `ease2_col` | well |  | column of the well's cell, EASE-Grid 2.0 global 9 km |
| `sm_rootzone` | well, time | m3 m-3 | Root zone soil moisture (0-100 cm) |
| `granule_present` | time |  | 1 = NASA has a granule for the step, 0 = none (values are fill) |

Source: NASA NSIDC DAAC SPL4SMGP version 008, read with earthaccess
Note: Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC. SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag bits mark frozen ground, snow/ice and water. SPL4SMGP is model-based (land data assimilation).

## `smap_l4_spl4smgp_3hourly_wells_TEST.nc` (1.9 MB)

**SPL4SMGP v008 soil moisture at the study wells (9 km cell containing each well)**

Dimensions: well 6912, time 34120.
Time: 2015-03-31 01:30:00 to 2026-12-02 22:30:00.

| variable | dims | units | description |
|---|---|---|---|
| `ease2_row` | well |  |  |
| `ease2_col` | well |  |  |
| `sm_rootzone` | well, time | m3 m-3 | Root zone soil moisture (0-100 cm) |
| `granule_present` | time |  |  |

Source: NASA NSIDC DAAC SPL4SMGP version 008, read with earthaccess
Note: Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC. SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag bits mark frozen ground, snow/ice and water. SPL4SMGP is model-based (land data assimilation).

## `smap_smos_l3_nsidc0800_daily_wells.nc` (242.7 MB)

**NSIDC-0800 v2 soil moisture at the study wells (9 km cell containing each well)**

Dimensions: well 6912, time 4211.
Time: 2015-03-31 00:00:00 to 2026-10-09 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `ease2_row` | well |  | row of the well's cell, EASE-Grid 2.0 global 9 km |
| `ease2_col` | well |  | column of the well's cell, EASE-Grid 2.0 global 9 km |
| `smap_sm_am` | well, time | cm^3/cm^3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `smap_qual_am` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `smap_time_am` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `smap_sm_pm` | well, time | cm^3/cm^3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `smap_qual_pm` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `smap_time_pm` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `smos_sm_am` | well, time | cm^3/cm^3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `smos_qual_am` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `smos_time_am` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `smos_sm_pm` | well, time | cm^3/cm^3 | Representative DCA soil moisture measurement for the Earth based grid cell. |
| `smos_qual_pm` | well, time |  | Bit flags that record the conditions and the quality of the DCA retrieval algorithms that generate soil moisture for the grid cell. |
| `smos_time_pm` | well, time | seconds | Arithmetic average of the acquisition time of all of the brightness temperature footprints with a center that falls within the EASE grid cell in seconds since noon on January 1, 2000 UTC. |
| `granule_present` | time |  | 1 = NASA has a granule for the step, 0 = none (values are fill) |

Source: NASA NSIDC DAAC NSIDC-0800 version 2, read with earthaccess
Note: Values and fill as NASA stores them. tb_time_seconds: seconds since 2000-01-01 12:00 UTC. SPL3SMP_E retrieval_qual_flag bit 0 == 0 is recommended quality; surface_flag bits mark frozen ground, snow/ice and water. SPL4SMGP is model-based (land data assimilation).

## `stream_distance_wells.nc` (1.4 MB)

**Distance from the study wells to the nearest NHDPlus V2 flowline**

Dimensions: well 6912.

| variable | dims | units | description |
|---|---|---|---|
| `flowline_name` | well |  |  |
| `flowline_ftype` | well |  |  |
| `dist_to_flowline` | well | m | distance to the nearest NHDPlus V2 network flowline (EPSG:5070) |
| `flowline_comid` | well |  | NHDPlus COMID |
| `flowline_streamorder` | well |  | Strahler stream order (NHDPlus streamorde) |

Source: https://api.water.usgs.gov/geoserver/wmadata/ows
Note: RpSy wells with both distances: 475; median |difference| 1 m; Spearman-like rank agreement 0.881

## `usgs_daily_water_levels_wells.nc` (81.9 MB)

**USGS daily water levels (72019) at the study wells**

Dimensions: well 6912, time 39213.
Time: 1919-07-28 00:00:00 to 2026-12-05 00:00:00.

| variable | dims | units | description |
|---|---|---|---|
| `depth_mean` | well, time | ft | daily mean depth to water below land surface (USGS parameter 72019) |
| `flag_mean` | well, time |  | USGS codes of depth_mean as bits (0 = no value) |
| `depth_max` | well, time | ft | daily max depth to water below land surface (USGS parameter 72019) |
| `flag_max` | well, time |  | USGS codes of depth_max as bits (0 = no value) |
| `depth_min` | well, time | ft | daily min depth to water below land surface (USGS parameter 72019) |
| `flag_min` | well, time |  | USGS codes of depth_min as bits (0 = no value) |
| `depth_median` | well, time | ft | daily median depth to water below land surface (USGS parameter 72019) |
| `flag_median` | well, time |  | USGS codes of depth_median as bits (0 = no value) |

Source: https://waterservices.usgs.gov/nwis/dv/ (NWIS daily values, statCd=all); fallback https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items
Note: Depth below land surface in feet as USGS serves it (larger = deeper). Where USGS has more than one series of a statistic at a site, the longest is kept.

## `wells.nc` (8.5 MB)

**Study wells: RpSy wells and Stage 4 USGS daily water-level wells**

Dimensions: well 6912.

| variable | dims | units | description |
|---|---|---|---|
| `in_malakar` | well |  | 1 = one of the 485 RpSy wells (Malakar et al. 2025); 0 = Stage 4 well |
| `coord_datum` | well |  | datum of lat/lon (NWIS) |
| `station_nm` | well |  |  |
| `state_cd` | well |  | state FIPS code |
| `county_cd` | well |  | county FIPS code |
| `huc_cd` | well |  | hydrologic unit code |
| `alt_va` | well | ft | land-surface altitude |
| `alt_datum_cd` | well |  |  |
| `well_depth_va` | well | ft | well depth below land surface |
| `hole_depth_va` | well | ft | hole depth below land surface |
| `nat_aqfr_cd` | well |  | national aquifer code (USGS principal aquifer) |
| `aqfr_cd` | well |  | local aquifer code |
| `aqfr_type_cd` | well |  | aquifer type: U unconfined single, N unconfined multiple, C confined single, M confined multiple, X mixed |
| `construction_dt` | well |  | construction date (YYYYMMDD, NWIS) |
| `malakar_depth` | well | m | well depth in Malakar's site table |
| `vg_n` | well |  | van Genuchten n (POLARIS 100-200 cm), used for RpSyu |
| `vg_alpha` | well | log10(kPa-1) | van Genuchten alpha (POLARIS) |
| `malakar_stream_dist` | well | m | distance to the nearest NHD flowline (Malakar; -1 none found) |
| `malakar_stream_comid` | well |  | NHDPlus COMID of that flowline |
| `malakar_stream_name` | well |  |  |
| `malakar_stream_ftype` | well |  |  |
| `rpsy_start` | well |  | first RpSy day |
| `rpsy_end` | well |  | last RpSy day |
| `dv_mean_begin` | well |  | first day of the daily Mean 72019 series (Water Data API) |
| `dv_mean_end` | well |  | last day of the daily Mean 72019 series |
| `dv_max_begin` | well |  | first day of the daily Max 72019 series (Water Data API) |
| `dv_max_end` | well |  | last day of the daily Max 72019 series |
| `dv_min_begin` | well |  | first day of the daily Min 72019 series (Water Data API) |
| `dv_min_end` | well |  | last day of the daily Min 72019 series |
| `dv_median_begin` | well |  | first day of the daily Median 72019 series (Water Data API) |
| `dv_median_end` | well |  | last day of the daily Median 72019 series |

Source: USGS NWIS site service (siteOutput=expanded); USGS Water Data API time-series-metadata; Malakar et al. 2025, doi:10.5281/zenodo.13323242

## Not here

* GRACE total water storage: context only in the plan, not used in any estimate.
* GROW wells: optional in the plan (Stage 4 'can be added').

