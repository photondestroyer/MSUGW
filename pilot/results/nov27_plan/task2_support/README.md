# Task 2 supporting evidence: audit (exploratory)

Task 2 supporting evidence of 06_Aquifer Thickness and Evapotranspiration_Nov27.docx: audit of the Kansas
retention/prevalence and WIMAS results. EXPLORATORY (analysis_plan.md section 10, row of 2026-11-30).

Document rules checked: explicit populations, endpoints and cell/unit denominators; selected cohort shares are not
cropland-area fractions; WIMAS linkage verified; reported zeros kept in withdrawal/acreage models and missing reports
left missing; applied depth = withdrawal / that year's positive reported acres x 304.8 mm (undefined at zero acres);
diversion-point screening does not verify place of use; pumping-ET associations exploratory.
WIMAS task 11 models refitted (phase3.wimas_models.contrast, unchanged) under two zero rules:
  zeros kept     (Nov27 rule) a reported 0 acre-feet / 0 acres stays in the withdrawal and acres-share models;
                 depth defined only where acres > 0 (0 af on positive acres -> depth 0); depth > 1000 mm screened
  zeros dropped  (the 2026-11-25 run) every flagged unit-year left out
The KGS points-of-diversion table has no blanks (every point-year holds a number), so a reported zero cannot be told
from a missing report there; "zeros kept" assumes every 0 is a reported zero (Kansas requires annual water-use reports).
Linkage: wimas_panel counts, an aquifer-wide check of reported acres against the linked quarter section's area, and
the verdicts of the 50-unit hand check (phase3/wimas_check50.py) when present.
Writes pilot/results/nov27_plan/task2_support/{wimas_zero_rule.csv, linkage.csv, populations.csv, README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.support_audit


## WIMAS task 11 under the two zero rules (uncorrected; contrast 20 m minus 70 m per 200 mm deficit, outcome units)

```
    zero_rule     sample     outcome  outcome_mean  contrast      lo     hi      n  units  counties  zero_unit_years
   zeros kept  all units acres_share         0.840     0.012   0.003  0.021 189410  14570        37            11467
   zeros kept  all units          af       165.389    -8.271 -12.865 -3.677 221234  17018        37            43388
   zeros kept  all units    depth_mm       337.848    -2.639  -8.164  2.886 177719  14568        37              126
   zeros kept corn units acres_share         0.903     0.003  -0.002  0.007  73515   5655        37              919
   zeros kept corn units          af       223.058    -1.988  -7.835  3.859  74906   5762        37             2327
   zeros kept corn units    depth_mm       368.971    -0.698  -6.524  5.127  72545   5655        37               25
zeros dropped  all units acres_share         0.894     0.001  -0.001  0.003 177593  14560        37                0
zeros dropped  all units          af       205.702    -4.924  -8.451 -1.396 177593  14560        37                0
zeros dropped  all units    depth_mm       338.088    -2.709  -8.091  2.674 177593  14560        37                0
zeros dropped corn units acres_share         0.915    -0.001  -0.004  0.002  72520   5654        37                0
zeros dropped corn units          af       230.090    -1.789  -8.002  4.423  72520   5654        37                0
zeros dropped corn units    depth_mm       369.099    -0.818  -6.465  4.829  72520   5654        37                0
```

## Linkage

```
                                                              step         n
                                      link rows, 37 study counties 48783.000
                           IRR, groundwater, A/V right-point pairs 48030.000
                                points serving more than one right  7609.000
                                                             units 21205.000
                     duplicate point records (dropped, all copies)     0.000
                              linked points found in the use table 32565.000
                                linked points NOT in the use table  5615.000
                                  units with a clear one-cell link 14138.000
                                              units with thickness 17018.000
                                                        corn units  5862.000
                                       unit-years flagged: missing     0.000
                                      unit-years flagged: zero_use 50072.000
                                  unit-years flagged: use_no_acres    35.000
                                 unit-years flagged: depth_gt_1000   272.000
                      clear-link units with any reported acres > 0 11728.000
... largest reported acres above the linked quarter section's area  3331.000
                          ... above 2 x the quarter section's area   856.000
            median largest reported acres, active clear-link units   130.000
                               median quarter-section area (acres)   160.429
                                    50-unit hand check: consistent    35.000
                         50-unit hand check: acres differ from map     9.000
                      50-unit hand check: not on mapped irrigation     6.000
```

## Populations and denominators

```
                       result                                                                               population                                   denominator_unit      n                                     endpoint                                                                                                    note
 extensive drought (a), LANID                  cells irrigated (LANID, D04 share) in each of 2011-2013, with thickness                                               cell  11862 irrigated in year t, 2014-2020 (pp of cells)                                                   share of selected cells, not a cropland-area fraction
 extensive drought (b), WIMAS WIMAS units reporting acres > 0 in each of 2011-2013, with thickness and a cell location unit (points of diversion joined by shared rights)  13532 acres > 0 in year t, 2014-2023 (pp of units)           a reported 0 counts as not irrigated; a missing report cannot be told from 0 in the KGS table
extensive margin 2011-2020 S1         baseline cropland cells of the 2016-2020 analysis (cell-years 2011-2020, A bins)                                          cell-year 533731          share of cells irrigated (LANID), % share of selected cells, not a cropland-area fraction; within-county effects relative to the 0-10 m bin
extensive margin 2011-2020 S2  cohort F: cells irrigated in >= 4 of 2006-2010, maps agreeing, not surface-water served                                          cell-year 133985   share of cohort F cells still irrigated, % share of selected cells, not a cropland-area fraction; within-county effects relative to the 0-10 m bin
```
