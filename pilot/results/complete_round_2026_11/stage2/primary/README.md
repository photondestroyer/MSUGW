# Round 2 primary test, Kansas 2016-2024 (EXPLORATORY)

Round 2, Stage 2: the PRIMARY TEST on Kansas 2016-2024 (Next steps.docx; D34, D36). EXPLORATORY in Kansas (the
Kansas result was seen on 17 November); the same test is the confirmatory one in Texas and Nebraska.

Outcome: July + August OpenET ensemble ET (mm) over each cohort cell's baseline-irrigated pixels (pixel_et.py).
Model: cell effects and county-by-year effects; Abar x D; root-zone storage x D; baseline corn years x D; pumping
limit in force (LEMA, D36 provisional), alone and x D; errors clustered by county. D = seasonal deficit (May-Sep
gridMET reference ET minus rain, Task 1.1); Abar = the cell's mean thickness over 2016-2024 (Check 2.4, poor
cell-years left out), capped at 70 m.
Contrast: beta[Abar x D] x (20 - 70) x 200: the July-August ET of a field over 20 m minus one over 70 m, per 200 mm
more seasonal deficit. Expected sign negative. Evidence: a 95% interval excluding zero.
Versions: uncorrected (the test) and corrected for thickness error (spatially correlated per-cell errors, KGS share
0.5, Stage 1); both SE types (current, fixest). Also the test without the LEMA cells, with the sample lost.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.stage2_primary


| sample | version | se_type | contrast_mm | lo_mm | hi_mm | n | cells | counties | dry_county_years | clusters | lema_cell_years |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all cohort cells | uncorrected | current | -5.67 | -10.8 | -0.5 | 67320 | 7583 | 37 | 100 | 37 | 11294 |
| all cohort cells | uncorrected | fixest | -5.67 | -10.5 | -0.82 | 67320 | 7583 | 37 | 100 | 37 | 11294 |
| all cohort cells | corrected (spatial, share 0.5) | current | -34.3 | -65.5 | -3.04 | 67320 | 7583 | 37 | 100 | 37 | 11294 |
| all cohort cells | corrected (spatial, share 0.5) | fixest | -34.3 | -63.6 | -4.94 | 67320 | 7583 | 37 | 100 | 37 | 11294 |
| without LEMA cells | uncorrected | current | -2.85 | -6.8 | 1.09 | 52723 | 5961 | 31 | 80 | 31 | 0 |
| without LEMA cells | uncorrected | fixest | -2.85 | -6.56 | 0.85 | 52723 | 5961 | 31 | 80 | 31 | 0 |
| without LEMA cells | corrected (spatial, share 0.5) |  |  |  |  | 52723 | 5961 | 31 | 80 | 31 | 0 |

Cells under 30 m inside a LEMA: 1081. Without LEMA cells the sample loses 14597 cell-years (1622 cells).

LEMA boundaries and dates are provisional (D36). Intervals leave out the differences between ET models and the error in S; thickness error enters only in the corrected version.
