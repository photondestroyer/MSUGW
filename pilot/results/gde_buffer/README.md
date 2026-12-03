# Extra ET from shallow groundwater: GDE map and wells, High Plains aquifer (exploratory)

Run 2026-11-28. Code: `pilot/replication/gde_buffer.py`. Plan record: `pilot/analysis_plan.md` section 10 (the GDE
row, written after the thresholds were set from the map and wells and before any ET result; the cropland row,
written after the GDE results were read).

## The idea (analyst's)

A global map of groundwater-dependent ecosystems (GDEs) shows where vegetation is likely to use groundwater. Take the
parts of it inside the region with ET and gridMET on disk, and use USGS and other well records to see whether shallow
groundwater gives vegetation extra ET, and whether that protects it in drought.

## Two different things

| Word | Meaning here |
|---|---|
| **Extra ET** | land over shallow water uses more water than land over deep water (a level) |
| **Buffering** | land over shallow water loses *less* ET in dry months, so the extra *grows* |

A valley advantage (soils, run-on, vegetation type) can produce extra ET without any buffering.

## Results (mm per month; 95% interval; April-October 2003-2021 at 1 km)

| Natural vegetation, 1 km | Areas | Extra ET | Change of the extra in dry months | Dry-month change of each group (A / B) |
|---|---|---|---|---|
| Shallow minus deep wells | 47 blocks | +5.5 [2.6, 8.5] | +1.1 [-0.4, 2.6] | -24.0 / -25.1 |
| Same, low ground only | 20 blocks | +3.9 [-1.7, 9.4] | +1.8 [-0.3, 3.8] | -25.7 / -27.5 |
| GDE-rich minus GDE-poor (circular) | 147 blocks | +2.7 [1.7, 3.7] | +1.8 [1.3, 2.4] | -29.1 / -31.0 |

| Natural vegetation, OpenET 30 m, May-September 2016-2024 | Extra ET | Change of the extra at 0, 1, 2, 3+ months into a dry spell |
|---|---|---|
| SW Nebraska (11 counties) | +11 [3, 20] | +1, **+9, +12, +15** (from 1 month on, intervals exclude zero) |
| Texas High Plains (11 counties) | +15 [7, 24] | +2, +2, -3, 0 (none differs from zero) |

(30 m dry-spell changes: `../natural_vegetation_buffer/pooled_all_years.csv`.)

**Cropland (rainfed): not testable at 1 km.** With irrigated share at most 1%, cropland pixels holding wells are 8
shallow and **0 deep**; no block holds both. The filter was not loosened: irrigated fields would add pumped water.

GDE map against wells: share of natural-land wells with water 5 m or less rises from 2% (GDE share under 5%) to 26%
(over 50%); 47% of GDE-rich well pixels still have water 20 m or deeper.

By year (1 km, shallow minus deep): about +39 mm per April-October; 2012 +57 mm (21% of the deep group's ET). As a
share it rises with dryness (r = 0.70) mostly because total ET falls; in mm the link is weak (r = 0.37).

## Inference

1. **Natural vegetation over shallow water uses more water.** Seen at both scales, smaller at 1 km, and not clear at
   1 km when only low ground is compared, so part may be valley position.
2. **Buffering in the strict sense is clear only in SW Nebraska at 30 m**, where valley position and possibly
   irrigated pasture are still unchecked (`../natural_vegetation_buffer/README.md`). Aquifer-wide at 1 km the shallow
   group loses almost as much as the deep group (about 1 mm of 25 mm less). Texas shows extra ET but no buffering.
3. **GDEs:** GDE-rich land loses slightly less, but the map was built partly from vegetation staying green, so this
   cannot count as evidence. The GDE-by-well-depth cross has 3 to 6 sites: unreadable.
4. **Croplands: unknown, not "no".** An earlier test on rainfed quarter-section cells, about 800 m across
   (`drought_timing.py` part C, water depth from the pilot's interpolated well levels), found no difference, with wide
   intervals (about +/-5 to +/-20 mm), few counties, and crop roots mostly 1-2 m. (A reply of 2026-11-28 wrongly blamed
   the HRES-WTD map's error there; that test did not use that map, and the interpolated surface's error at shallow
   depth is unchecked.)
5. Irrigated cropland is a different mechanism (pumping): the irrigated-minus-rainfed gap grew about twice as fast
   per mm of deficit in dry seasons as in other seasons in Kansas and SW Nebraska, not in Texas
   (`../complete_round_2026_11/replication/drought_timing/across_seasons.csv`).

## Data on disk used

| Data | Coverage | Used |
|---|---|---|
| MODIS SSEBop v5 ET, about 1 km, every 10 days | whole aquifer, 2003 to May 2022 | April-October 2003-2021 |
| gridMET daily `pet`, `pr` | whole aquifer, 1979 onwards | monthly deficit per 0.25 degree block |
| Rohde et al. (2024) GDE map, 30 arc-seconds | analysed (mostly natural) land: about 125,000 of about 400,000 pixels | GDE share per pixel |
| Merged well file (USGS, TWDB, Nebraska CSD) | Kansas has USGS wells only | median depth 2003-2021 |
| OpenET 30 m | SW Nebraska, Texas High Plains well sites | `natural_well_month.parquet` of `natural_spell.py` |

## Method

Natural, unirrigated 1 km pixels (MCD12Q1 natural classes >= 90%, LANID irrigated <= 1%). Extra ET = group A minus
group B inside the same 0.25 degree block and month; then each block's mean, then the mean over blocks with a t
interval. Groups: GDE share >= 0.5 against <= 0.05; wells <= 5 m against >= 20 m; low ground = 2 m or more below the
surrounding 11 x 11 pixel mean. Dry months: block deficit above its calendar-month mean + 0.5 SD. Dry-month changes:
block-by-calendar-month effects, block clusters. Cropland: MCD12Q1 class 12 >= 90%, same irrigation filter.

## Files

| File | Contents |
|---|---|
| `buffering.csv` | extra ET and its dry-month change, per comparison (with each group) |
| `level.csv` | extra ET by comparison, calendar month and dry / not dry |
| `spell.csv` | change of the extra ET and each group by months since dry-spell onset |
| `yearly.csv` | April-October totals per year with the season deficit |
| `regions.csv`, `blocks.csv` | by latitude band; one row per block with coordinates (for mapping) |
| `map_vs_wells.csv` | shallow and deep wells by GDE share |
| `openet_30m.csv` | 30 m check, shallow wells split by the GDE share around the well |
| `block_month.csv.gz` | the full input panel: comparison, block, year, month, A, B, G, pixels, deficit, z, k |
| `log_static.txt`, `log_run.txt`, `log_cropland.txt` | run logs, with the map-alignment check |

## Resume

```
cd H:\MSU_GWB\datasets
$env:PILOT_RUN_MODE='main'
python -m pilot.replication.gde_buffer static     # only if a layer or the well file changed
python -m pilot.replication.gde_buffer run
python -m pilot.replication.gde_buffer cropland   # needs the run step first
```

Cache: `H:/MSU_GWB/pilot_out/_main/replication/gde_buffer/` (`static.npz`, `panel.parquet`). Delete `panel.parquet`
to read the ET again after changing a group threshold (constants at the top of the analysis part of the script).

## Next steps, in order (none run yet; record each in plan section 10 before running)

1. **Matched cropland test at 30 m** (Nebraska, Texas): `natural_spell.well_months` with CDL crop classes instead of
   natural ones and LANID-irrigated pixels removed. Same wells, ET, months as the natural-vegetation test, so the two
   can be set side by side. Count wells first: it may fail for the same reason as at 1 km.
2. **Valley control at 30 m**: shallow against deep wells on low ground only, for the SW Nebraska result.
3. **Kansas**: add KGS water levels to the well file (a download: ask first), then `static` and `run`.
4. **Fade test**: needs monthly water levels at shallow sites, through multi-season droughts.

## Limits

- The GDE map is built partly from satellite vegetation signals.
- Wells sit in few places: usually one shallow pixel per block; none of the blocks in the 37-40N band; the
  GDE-by-depth cross has 3 to 6 sites.
- Shallow pixels lie lower than deep ones. A 1 km pixel dilutes narrow valley strips.
- One thermal ET product at 1 km; ET model error is not in the intervals. LANID read every third year.
- Many comparisons were looked at; none of this is a registered test.
