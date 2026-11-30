# Whole-High-Plains extension: data to add (Nov27 plan, Task 1 extension; Step 4.3)

Started 2026-11-29. Nothing on this list is downloaded or exported without the analyst's yes, given per item with
the exact file, source and size. Sizes marked "measured" come from files already on disk or Drive; the others are
checked (HTTP HEAD or the provider's listing) right before the download and written here.

## What is already there (measured 2026-11-29)

| Data | Where | Coverage |
|---|---|---|
| OpenET v2.1 monthly 30 m, pilot exports | `H:/MSU_GWB/drive_local/MSUGWB/OPENET_v2_1_monthly_30m_tiles_{KS_pilot,NE_rep,TX_rep}` | 34 of 56 tiles, 2016-2024 (May-Sep for NE/TX; full year for KS) |
| OpenET v2.1 monthly 30 m, aquifer-wide export | Google Drive `MSUGWB/OPENET_v2_1_monthly_30m_tiles` (94.6 GB) | 54 tiles: 2015 and 2016 complete (full year), 2017 only 4 tiles; export stopped |
| OpenET v2.0 (Kansas) | `drive_local/.../OPENET_v2_0_monthly_30m_tiles` (71.7 GB) | 11 Kansas tiles, 2011-2022 |
| CDL 30 m tiles | Google Drive `MSUGWB/USDA_NASS_CDL_30m_tiles` (local copy 8.6 GB) | all 56 tiles, 2008-2025 |
| LANID 30 m irrigation | `merged_datasets/LANID_30m_1997-2020_Ogallala.nc` | whole aquifer, 1997-2020 |
| AIM-HPA irrigation | `pilot_downloads_2026-11-13/aim_hpa_hydroshare` | whole aquifer, 2011-2017 |
| Haacker base and water table | `pilot_downloads_2026-11-13/haacker_hydroshare` | whole aquifer, base + 2011-2016 water tables |
| gridMET | `merged_datasets/GRIDMET_Ogallala_lab_latest.nc` | whole aquifer |
| Wells (merged file) | `merged_datasets/HPA_wells_water_level_timeseries.nc` | all states; Kansas = USGS only; CO, NM, OK, WY, SD = USGS only (thin) |
| ECOSTRESS JET 70 m (not part of this plan) | Google Drive `MSUGWB/ECOSTRESS_ECO_L3T_JET_v002` (89 tile files, 129.3 GB) | time span not yet checked |

## The 22 tiles without 2017-2024 OpenET

Mostly the northern and western edge: Nebraska Sandhills north and panhandle, south-west South Dakota and eastern
Wyoming (42-43.3 N, 102-105.7 W), north-east Colorado (41.2 N 104.5 W), eastern Nebraska (97 W), and small edge
tiles in New Mexico. Two large ones, z13e05n27 and z13e05n28 (38-39.5 N, 101 W), are UTM zone 13 tiles over ground
that the zone 14 tiles z14e01/e02 n27/n28 may already cover: check the overlap before exporting them.
The 34 tiles on disk already reach well beyond the study counties: central Nebraska, the rest of western Kansas,
the Oklahoma panhandle, eastern Colorado along the Kansas line and eastern New Mexico.

## Download / export list

| # | Item | Source | Size | Why | Status |
|---|---|---|---|---|---|
| 1 | OpenET v2.1 monthly 30 m, **19 tiles** (overlap check done 2026-11-29: z13e05n27, z13e05n28, z13e04n27 add no aquifer ground), **May-September 2016-2024** | Earth Engine export with `Colab notebooks/OpenET_v2_1_HP_extension.ipynb` (built by `make_openet_rep_nb.py`) into its own Drive folder `MSUGWB/OPENET_v2_1_monthly_30m_tiles_EXT_rep` | about 31 GB (measured: 8.27 GB per full year for these 19 tiles in the 2016 export, x 5/12 x 9 years) | ET coverage outside the pilot regions | analyst said yes (May-Sep) on 2026-11-29; notebook ready, to be run by the analyst in Colab (rehearsal first) |
| 2 | (dropped) copying the 2016 full-year aquifer-wide files | - | - | item 1 re-exports 2016 May-Sep into the same folder as the other years, so the extension has one consistent export | - |
| 3 | PLSS sections (CadNSDI) for Colorado, Wyoming, South Dakota, New Mexico, Oklahoma | BLM national PLSS CadNSDI, per-state downloads (BLM Navigator) | check before download | quarter-section cells outside KS/NE/TX (Texas uses its own grid) | not started |
| 4 | Kansas water levels (KGS WIZARD) | Kansas Geological Survey, WIZARD water-level database | check before download | deep wells and thickness validation in Kansas (the merged file has USGS wells only) | not started |
| 5 | Colorado groundwater levels | Colorado DWR, CDSS groundwater levels (REST API) | check before download | thickness validation in eastern Colorado | not started |
| 6 | Oklahoma groundwater levels | OWRB groundwater monitoring (mass measurement) data | check before download | Oklahoma panhandle | not started |
| 7 | New Mexico, Wyoming, South Dakota groundwater levels | NMBGMR/OSE, Wyoming SEO, SD DANR observation wells | check before download | edge regions; may stay too thin to validate thickness | not started |
| 8 | Irrigation source (groundwater vs surface water) | CO DWR CDSS irrigated parcels (has supply source); Nebraska DNR / NRD surface-water irrigation and canal layers; Kansas WIMAS source of supply (on disk) | CO 128.5 MB, OK 15.9 MB (measured) | separate groundwater from surface-water irrigation | **Colorado and Oklahoma done 2026-11-30** (`merged_datasets/extension_downloads_2026-11-30/`, see its SOURCES.md); Nebraska blocked from this network (*.ne.gov refuses connections): fetch from a US network |
| 9 | Pumping-limit layers | Nebraska NRD allocation rules, Colorado designated basins (CGWC), Oklahoma OWRB, Texas GCD rules (Texas R13 on disk) | small | the limit terms of models a-d | not started |

## Order

1. Overlap check for z13e05n27/n28 (no download). 2. Items 1-2 (largest, slowest; run on Earth Engine while the
rest proceeds). 3. Items 3-9 by region, starting where the 34 on-disk tiles already give ET coverage (central
Nebraska, western Kansas, Oklahoma panhandle, eastern Colorado, eastern New Mexico). Each region is screened against
the four requirements of the Nov27 plan before its ET-thickness results are examined.
