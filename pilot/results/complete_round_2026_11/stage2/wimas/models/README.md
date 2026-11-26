# Kansas pumping check (EXPLORATORY; uncorrected)

Kansas pumping check (analysis_plan.md section 10, row of 2026-11-25): does the thickness effect seen in ET also
appear in reported pumping? EXPLORATORY (Kansas); reported alone, never pooled. Uncorrected estimates only.

(a) Task 11 of Next stpes.docx: WIMAS clean unit-years 2011-2023 (wimas_panel.py; no flag), unit and county-by-year
    effects, Abar x D, LEMA (D36) alone and x D, county clusters, t(G-1). Contrast beta x (20 - 70) x 200 mm in the
    outcome's units. Outcomes: acres share, withdrawal (acre-feet), applied depth (mm). All units; corn units.
(b) The same model on clear-link units in cohort cells, 2016-2023, with applied depth and with July-August ET
    (ensemble, baseline-irrigated pixels) on the identical unit-years.
(c) After Ott et al. (2024): applied depth against Net ET = June-August ET minus June-August county precipitation on
    the units of (b); pooled OLS and with unit and year effects.
(d) Dry-minus-normal change in applied depth beside the change in July-August ET, by thickness class (units of (b)).
D = May-September gridMET grass reference ET minus rain (D01); dry = D20 over the 2011-2023 county-years.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.phase3.wimas_models


## Counts

| step | n |
|---|---|
| unit-years in the panel | 238121 |
| clean (no flag), with thickness | 177593 |
| ... whose cell is in the pilot cell table (LEMA location known) | 177593 |
| ... with the county deficit | 177593 |
| (b)-(d) clear-link units in cohort cells with ET, 2016-2023 unit-years | 30380 |

## Contrasts: 20 m minus 70 m per 200 mm more seasonal deficit (outcome units)

| test | sample | outcome | contrast | lo | hi | outcome_mean | n | units | counties | years | dry_county_years | lema_unit_years |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) task 11 | all units | acres_share | 0.001 | -0.001 | 0.003 | 0.894 | 177593 | 14560 | 37 | 2011-2023 | 144 | 16645 |
| (a) task 11 | all units | af | -4.92 | -8.61 | -1.24 | 206 | 177593 | 14560 | 37 | 2011-2023 | 144 | 16645 |
| (a) task 11 | all units | depth_mm | -2.71 | -8.34 | 2.92 | 338 | 177593 | 14560 | 37 | 2011-2023 | 144 | 16645 |
| (a) task 11 | corn units | acres_share | -0.001 | -0.004 | 0.003 | 0.915 | 72520 | 5654 | 37 | 2011-2023 | 144 | 8342 |
| (a) task 11 | corn units | af | -1.79 | -8.28 | 4.7 | 230 | 72520 | 5654 | 37 | 2011-2023 | 144 | 8342 |
| (a) task 11 | corn units | depth_mm | -0.818 | -6.72 | 5.08 | 369 | 72520 | 5654 | 37 | 2011-2023 | 144 | 8342 |
| (b) same unit-years | clear-link cohort units | depth_mm | -5.35 | -16.5 | 5.81 | 352 | 30380 | 3935 | 37 | 2016-2023 | 53 | 5879 |
| (b) same unit-years | clear-link cohort units | et_julaug_mm | -5.48 | -10.1 | -0.82 | 354 | 30380 | 3935 | 37 | 2016-2023 | 53 | 5879 |

Outcome units: acres_share = fraction of the unit's largest reported acres; af = acre-feet per unit-year; depth_mm and et_julaug_mm = mm.

## (c) Applied depth against Net ET (June-August ET minus June-August precipitation)

| fit | slope_mm_per_mm | lo | hi | intercept_mm | r2 | n | units | counties |
|---|---|---|---|---|---|---|---|---|
| pooled OLS | 0.557 | 0.512 | 0.602 | 226 | 0.21 | 30380 | 3935 | 37 |
| unit and year effects | 0.369 | 0.294 | 0.444 |  | 0.115 | 30380 | 3935 | 37 |

## (d) Dry minus normal years, by thickness class (units of (b))

| thickness_class | measure | dry_minus_normal_mm | lo | hi | units |
|---|---|---|---|---|---|
| < 30 m | depth_mm | 116 | 111 | 121 | 1198 |
| < 30 m | et_julaug_mm | 16 | 12.7 | 19.2 | 1198 |
| 30-50 m | depth_mm | 124 | 119 | 128 | 1284 |
| 30-50 m | et_julaug_mm | 19.5 | 16.8 | 22.2 | 1284 |
| >= 50 m | depth_mm | 112 | 107 | 117 | 1059 |
| >= 50 m | et_julaug_mm | 16.5 | 13.7 | 19.3 | 1059 |

Pumping is the annual reported total; ET and precipitation are June-August (or July-August) only, so the Net ET slope is not an irrigation efficiency. The 50-unit hand check of task 11 is not done.
