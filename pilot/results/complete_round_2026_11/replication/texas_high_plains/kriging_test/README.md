# Water-table method test, texas_high_plains (validation only, no ET)

Water-table method test for the replication (validation only; NO ET IS READ).

Compares, on held-out wells, three ways to map the pre-season water table, then rebuilds thickness with each to count
usable cohort cells (D25, 15 m; thirds D26 re-cut per method):
  D23  regression kriging on land surface (the current method)
  A    external drift: krige (water table - S) on land surface, S = an earlier physically based surface
       (Texas: TWDB HPAS v2 2020 Ogallala head; Nebraska: Haacker 2016 water table). S was fitted to these wells, so
       held-out errors at those wells are not honest even after S's years (S holds each well's own earlier level).
       A is judged, and its SE calibrated, only on wells FIRST measured after S (Texas 2020, Nebraska 2016) and
       more than 1 km from every older well (a new well at an old site still carries the leak).
  B    change kriging: krige (water table in y - previous-year D23 surface) on land surface, add back the
       previous-year surface; SE = sqrt(SE_prev^2 + SE_change^2). A held-out well is left out of BOTH years.
Folds: 10, fixed per well across years. SE calibration as D23 (95% of held-out |error| / SE).
Writes pilot/results/complete_round_2026_11/replication/<region>/kriging_test/{validation,cells}.csv, README.md.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.kriging_test


                                 method     years     n  rmse_m  median_abs_m  share_abs_gt_30m  median_calibrated_se_m  wells
                                      A 2021-2024 10691   12.52          4.07              0.02                   13.61    NaN
                                      B 2012-2024 30912   13.36          5.20              0.03                   11.80    NaN
                                    D23 2011-2024 33284   13.31          5.44              0.03                   11.85    NaN
                      A (years >= 2021) 2021-2024 10691   12.52          4.07              0.02                     NaN    NaN
                      B (years >= 2021) 2021-2024 10684   14.61          5.61              0.03                     NaN    NaN
                    D23 (years >= 2021) 2021-2024 10692   14.50          5.77              0.03                     NaN    NaN
    A (wells first measured after 2020) 2021-2024   804   13.04          4.46              0.03                   13.70  391.0
    B (wells first measured after 2020) 2021-2024   802   16.72          6.52              0.07                   13.07  389.0
  D23 (wells first measured after 2020) 2021-2024   805   16.34          6.40              0.07                   12.96  392.0
  A (new wells > 1 km from older wells) 2021-2024   330   16.12          5.61              0.05                   13.71  185.0
  B (new wells > 1 km from older wells) 2021-2024   328   18.26          7.34              0.07                   13.22  183.0
D23 (new wells > 1 km from older wells) 2021-2024   331   17.75          7.34              0.08                   13.28  186.0

method  cohort_cell_years_poor  usable_cohort_cells  usable_under_30m  usable_over_50m  thirds_m  median_wte_se_m  median_A_se_m  usable_rainfed_cells
     A                    0.91                 3526              3128              229 12.6/24.1            13.38          16.73                  4042
     B                    0.81                 5044              3915              707 13.2/26.9            11.70          15.48                  5010
   D23                    0.82                 3866              3533              195 13.5/27.5            11.78          15.69                  4185

A's SE scale (from years >= 2021): 1.12
