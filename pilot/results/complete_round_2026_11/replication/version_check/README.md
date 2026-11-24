# OpenET version check, Kansas (2016 and 2022 only)

OpenET version check for Kansas 2011-2015 (analysis_plan.md section 8). Reads ONLY 2016 and 2022.

v2.0 and v2.1 July + August ensemble ET (et_ensemble_mad, mm) over the Kansas cohort and rainfed cells, whole cell
(outcome W of the primary test), same extraction for both versions: per cell and month the mean over its valid
pixels, kept when >= 80% of the cell's pixels are valid (the D21 share); July + August when both months are kept.
Agreement (section 8): the v2.1 - v2.0 difference has no trend with thickness (95% interval of the slope on Abar,
county clusters, year effects, includes zero) AND its mean is within 10% of the v2.0 mean. Decided on the cohort;
rainfed reported. Kansas 2011-2015 joins the pool only if both hold. v2.0 and v2.1 are never in one model.
Kansas 2011-2015 ET is confirmatory and is NOT read here (YEARS is asserted).
Writes pilot/results/complete_round_2026_11/replication/version_check/{version_check.csv,cell_year.parquet,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.version_check


                               0         1
role                      cohort   rainfed
cell_years                 15166     25151
cells                       7583     12576
counties                      37        37
v20_mean_mm             318.2929  166.8922
v21_mean_mm             320.6288  169.7634
diff_mean_mm              2.3358    2.8712
diff_relative             0.0073    0.0172
slope_mm_per_m            -0.013   -0.0207
slope_lo                 -0.0335   -0.0477
slope_hi                  0.0074    0.0064
slope_ci_includes_zero      True      True
mean_within_10pct           True      True
corr_v20_v21              0.9961    0.9924
diff_mean_2016_mm         3.4054     4.358
diff_mean_2022_mm         1.2663    1.3846
agree                       True      True

**Cohort: PASSES: Kansas 2011-2015 (v2.0) may join the pool.**
