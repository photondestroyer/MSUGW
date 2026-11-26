# Like-for-like Ott check, Kansas (exploratory)

Like-for-like Ott check, Kansas (analysis_plan.md section 10, row of 2026-11-25). EXPLORATORY.

Units: the clear-link WIMAS units in cohort cells, clean unit-years 2016-2023 (wimas_models matched_unit_year).
ET: May-September ensemble ET over baseline-irrigated pixels (rep_et kansas_2016_2024 with May and September added),
all five months valid. Effective rain per month, simplified USDA-SCS (FAO CROPWAT), chosen by the analyst:
Pe = P (125 - 0.2 P) / 125 for P < 250 mm, else 125 + 0.1 P; county gridMET monthly rain, summed May-September.
Net ET = ET - Pe. Ott's rule: unit-years with applied depth below 0.7 or above 1.5 times Net ET removed.
Fits of applied depth on Net ET (OLS with intercept; county-clustered intervals), all unit-years and after the
rule; implied efficiency = mean Net ET / mean applied depth. Also shown, step by step, how the June-August,
all-rain fit of the first check moves to this one.
Writes pilot/results/complete_round_2026_11/stage2/wimas/ott_check/{fits.csv,README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.ott_check


Unit-years: 30380 matched; 29440 with all five months of ET and rain; units 3935.

                                                         fit  slope    lo    hi  intercept_mm    r2  implied_efficiency     n  counties  unit_years_removed_by_rule  share_removed
         step 0: June-August ET minus all rain (first check)  0.552 0.507 0.597       227.516 0.207               0.641 29440        37                           0          0.000
                     step 1: May-September ET minus all rain  0.482 0.434 0.530       231.621 0.273               0.710 29440        37                           0          0.000
step 2: May-September ET minus USDA-SCS effective rain (all)  0.669 0.621 0.718       132.455 0.308               0.932 29440        37                           0          0.000
                 step 3: as step 2, after Ott's 70-150% rule  0.923 0.867 0.980        46.903 0.630               0.947 20960        37                        8480          0.288

Mean May-September ET 673 mm, rain 423 mm, effective rain 345 mm, Net ET 328 mm, applied depth 352 mm.
