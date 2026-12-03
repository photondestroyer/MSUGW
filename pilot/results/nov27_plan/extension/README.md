# Extension screening (steps 4.1-4.2; no ET read)

Whole-High-Plains extension, steps 4.1-4.2 of the Nov27 plan: coverage map (Figure 1) and screening of every
aquifer county against the document's requirements BEFORE any of its ET-thickness results is examined. No ET read.
EXPLORATORY (analysis_plan.md section 10, row of 2026-11-30).

Per county overlapping the High Plains aquifer (Census 2023 counties x hp_bound2010 aquifer polygon, EPSG:5070):
  et_status     OpenET v2.1 2016-2024 tiles on disk / in the extension export (19 tiles, notebook ready) / none,
                by the share of the county's aquifer area inside the tiles (>= 50%)
  wells         wells of the merged well file with >= 2 depth readings in 2016-2024 (validation of thickness);
                Kansas: USGS only in that file (KGS levels not yet added)
  irrigated area by thickness: 1 km grid of gde_buffer (LANID irrigated share, any of 2005-2020 every third year)
                x Haacker 2015 saturated thickness (gde_thickness thk.npz): km2 below 30 m, 30-50 m, above 50 m
  source_info   state-level status of groundwater/surface-water irrigation records
Screen (thresholds chosen by the analyst on 2026-11-30, as proposed): ET on disk or in the export, >= 10 wells, >= 10 km2 irrigated below
30 m and >= 10 km2 above 50 m, irrigation-source records available or obtainable.
Writes pilot/results/nov27_plan/extension/{screen.csv, README.md} and figures/fig1_coverage.png.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.extension_screen


Thresholds (analyst, 2026-11-30): {"min_wells": 10, "min_thin_km2": 10, "min_thick_km2": 10}

## Non-study counties by state and ET status

```
STATEFP    et_status  counties  aquifer_km2  pass_proposed
     08 export ready         3       1129.0              0
     08      on disk        13      33361.0              3
     20      on disk        19      10441.0              0
     31 export ready        34      52897.0             23
     31      on disk        37      77533.0             13
     35 export ready         4        896.0              0
     35      on disk         6      23220.0              0
     40      on disk         9      19164.0              4
     46 export ready         7      12551.0              0
     56 export ready         6      20962.0              0
```

Study counties: 99; aquifer counties in total: 237
