# Soil-moisture contrast (secondary), Texas and Nebraska

Soil-moisture contrast, Texas and Nebraska (registered secondary test, analysis_plan.md section 6; run 2026-11-25,
after the results, row of that date in section 10).

Option B form (primary_b.fit): cohort and rainfed cell-years; outcome = whole-cell ensemble ET of the county-year's
peak month (June-August, largest deficit; secondary_b.peak_month); S of that peak month (rep_monthly county_month_S,
supported months only) in place of D in every drought term. REP_DXIRR=1 adds S x Irr (the completed model).
Contrast: beta[Abar x S x Irr] x (20 - 70) x (S 10th percentile - median), percentiles over the sample's county-years
with valid peak-month S. Expected sign negative (a thin irrigated field loses more ET than a thick one when the region
is dry, beyond the rainfed difference). Uncorrected; rows without valid S left out and counted.
Writes pilot/results/complete_round_2026_11/replication/sm_contrast{_dxirr}/{results.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB [REP_DXIRR=1] python -m pilot.replication.sm_contrast


           sample                 model  contrast_mm   lo_mm  hi_mm  S_q10  S_median     n  rows_without_valid_S  cohort_cells  rainfed_cells  counties  county_years
      sw_nebraska completed (+ S x Irr)       -7.052 -21.212  7.108 -1.446    -0.036 35155                 30762          3958           2111        10            73
texas_high_plains completed (+ S x Irr)       15.039  -2.613 32.691 -1.403    -0.371 24267                  2244          3412           3875        33           144

fixest-type SEs in results.csv. S is a standardised anomaly (no units); the contrast is in mm of peak-month ET.
