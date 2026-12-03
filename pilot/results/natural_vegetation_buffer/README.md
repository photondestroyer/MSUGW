# Groundwater buffer of natural vegetation through dry spells (exploratory)

Started 2026-11-28. Code: `pilot/replication/natural_spell.py` (run mode `REP_BY_YEAR=1`). Plan record:
`pilot/analysis_plan.md` section 10, rows of 2026-11-28.

## Question

Does the extra ET that a shallow water table gives natural vegetation (grass, shrub, forest, wetland) rise at the
start of a dry spell and then fall towards a steady value, as the analyst's hypothesis says?

## Method in one paragraph

Wells from `merged_datasets/HPA_wells_water_level_timeseries.nc` (no duplicates, inside the aquifer polygon) in each
sample's study counties. Each well's median depth to water over the sample years (at least 2 years measured):
**shallow** at 5 m or less, **deep** at 20 m or more. Counties with no shallow well are dropped. Natural pixels are
the CDL forest, shrub, grass/pasture and wetland classes (codes 63, 64, 87, 141-143, 152, 176, 190, 195) in **every**
sample year, within 500 m of the well (at least 10 pixels). Per well and month, May to September: the mean OpenET
ensemble ET over those pixels (at least 80% valid). **G** = county-month mean of shallow wells minus deep wells.
A dry month: the county's monthly deficit (gridMET reference ET minus rain) more than 0.5 SD above its
calendar-month mean; a spell is a run of dry months inside one season. Anomalies are from each county's
calendar-month normal over the months outside spells.

## Files

| File | Contents |
|---|---|
| `samples.csv` | wells and counties per sample, and whether the sample could be used |
| `by_year.csv` | per sample, year and months since spell onset (0, 1, 2, 3+, not_dry): mean anomaly of G, shallow and deep over counties, 95% t interval over county means, counties, county-months, mean monthly deficit |
| `events.csv` | one row per county-year spell: onset month, length, anomaly of G, shallow and deep at each month of the spell |
| `pooled_all_years.csv` | all years together: county-by-calendar-month effects model, county clusters, fixest-type SE |
| `county_month_panel.csv` | the input panel (county, year, month, shallow, deep, G, deficit, z, k, normals, anomalies) |

## Data actually available (2026-11-28)

| Sample | Years with ET | Used | Why not |
|---|---|---|---|
| SW Nebraska | 2016-2024 | yes, 11 counties | |
| Texas High Plains | 2016-2024 | yes, 11 counties (only 31 shallow wells) | |
| Kansas 2011-2015 | 2011-2015 | no | the well file has only USGS wells in Kansas: 21 deep wells, 2 counties with both kinds |
| Kansas 2016-2024 | 2016-2024 | no | no deep well |

The OpenET exports on disk hold May to September only, so spells cannot run across winters.

## How to resume

```
cd H:\MSU_GWB\datasets
$env:PILOT_RUN_MODE='main'; $env:PILOT_LOCAL_DRIVE='H:/MSU_GWB/drive_local/MSUGWB'; $env:REP_BY_YEAR='1'
python -m pilot.replication.natural_spell
```

The per-well ET is cached at `H:/MSU_GWB/pilot_out/_main/replication/<sample>/natural_well_month.parquet` and reused;
delete that file to re-read the tiles (about 20 minutes for the four samples). Without `REP_BY_YEAR` the script
writes only the pooled table to `results/complete_round_2026_11/replication/drought_timing/natural_spell.csv`.

## How to extend to another part of the High Plains aquifer

1. **Region**: add it to `REGIONS` in `pilot/replication/regions.py` (tiles, OpenET folder) and its counties to the
   counties layer read by `rep_monthly.counties()`; add the sample name to `SAMPLES` in `natural_spell.py`, and a
   branch in `tiles_years()` if its OpenET path differs.
2. **OpenET**: monthly 30 m tiles, May-September (or all months, to let spells cross winter), in the same tile
   scheme, under `PILOT_LOCAL_DRIVE`. New exports or downloads need the analyst's yes.
3. **CDL**: the `USDA_NASS_CDL_30m_tiles` files for those tiles and years (the frame must equal the OpenET frame;
   tiles that differ are skipped and printed).
4. **Weather**: the county-month deficit table `<sample>/monthly/weather_county_month.parquet`, built by
   `rep_monthly.weather()` from gridMET.
5. **Wells**: the merged well file covers every aquifer state, but Kansas needs the KGS (WIZARD) water levels added
   to get deep wells; check `samples.csv` after a run.
6. Run as above. A sample is used only when at least 3 counties hold both shallow and deep wells.

## Known weaknesses

- Shallow wells sit in valleys (riparian trees, wetlands, run-on, better soils); deep wells on uplands. The normals
  remove level differences, not differences in drought response (version 3's valley-pair design addresses this).
- CDL grass/pasture can include irrigated valley pasture; not checked against LANID.
- Ensemble ET only; each model alone not run. ET intervals leave out ET model error.
- Monthly ET cannot resolve the first weeks of a spell: a spell's onset month mixes days before and after onset.
