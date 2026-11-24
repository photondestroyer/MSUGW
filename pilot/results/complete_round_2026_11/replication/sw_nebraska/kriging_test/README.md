# Water-table method test, sw_nebraska (validation only, no ET)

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
                                      A 2017-2024  6811   11.94          1.01              0.00                    2.50    NaN
                                      B 2012-2024 12158   14.65          4.72              0.03                   12.66    NaN
                                    D23 2011-2024 13315   14.44          4.52              0.04                   12.50    NaN
                      A (years >= 2017) 2017-2024  6811   11.94          1.01              0.00                     NaN    NaN
                      B (years >= 2017) 2017-2024  6788   16.61          5.08              0.03                     NaN    NaN
                    D23 (years >= 2017) 2017-2024  6811   16.67          4.86              0.04                     NaN    NaN
    A (wells first measured after 2016) 2017-2024   429   42.36          1.69              0.01                    2.89  182.0
    B (wells first measured after 2016) 2017-2024   429   42.77          5.29              0.02                   12.00  182.0
  D23 (wells first measured after 2016) 2017-2024   429   42.85          4.44              0.03                   10.68  182.0
  A (new wells > 1 km from older wells) 2017-2024   277   52.46          1.52              0.01                    2.84  132.0
  B (new wells > 1 km from older wells) 2017-2024   277   52.76          5.11              0.03                   13.26  132.0
D23 (new wells > 1 km from older wells) 2017-2024   277   52.83          4.67              0.03                   12.76  132.0

method  cohort_cell_years_poor  usable_cohort_cells  usable_under_30m  usable_over_50m   thirds_m  median_wte_se_m  median_A_se_m  usable_rainfed_cells
     A                    0.20                 6360               312             5299 65.3/112.6             2.45           8.72                  2347
     B                    0.54                 4350               238             3550 68.4/117.6            12.41          15.12                  1706
   D23                    0.56                 4522               242             3708 68.6/117.5            12.65          15.43                  1681

A's SE scale (from years >= 2017): 1.17
