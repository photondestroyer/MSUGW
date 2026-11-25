# Option B, completed model: + D x Irr (departure 2026-11-25, after the results; NOT the registered model)

Option B, the PRIMARY TEST (analysis_plan.md sections 4, 5, 8): irrigated minus rainfed. Confirmatory samples:
Kansas 2011-2015 (OpenET v2.0), SW Nebraska and Texas High Plains (v2.1, 2016-2024); each reported alone, then
the inverse-variance pool of the uncorrected contrasts (Kansas 2011-15 admitted by the version check, R11).

Rows: cohort and rainfed cell-years with a usable mean thickness (D25 15 m, R09; poor cell-years left out).
Outcome W: July + August ensemble ET over the whole cell (mm; >= 80% valid pixels in both months; rep_et).
Model: cell effects and county-by-year effects;
   Abar x D x Irr (target), Abar x D, rzws x D, rzws x D x Irr, corn years x D, corn years x D x Irr,
   limit, limit x D, limit x Irr, limit x D x Irr                  (D = seasonal deficit, Irr = cohort)
Columns left with no variation after the fixed effects (a limit constant within every cell) are dropped and
listed. Errors clustered by county; t with G - 1 df below 50 counties; current and fixest small-sample factors.
Contrast: beta[Abar x D x Irr] x (20 - 70) x 200 mm. Expected sign negative. Evidence: 95% interval of the
uncorrected contrast excluding zero with a negative sign.
Corrected for thickness error (the size, not the test): per-cell errors drawn with the sample's own correlograms,
through the 70 m cap (R10), base-error share 0.5 (and 0.25, 1.0); reported only when the smallest eigenvalue of
S - G is positive, with diag(G)/diag(S). Texas: uncorrected only (projected reliability > 0.9, section 7).
Robustness: leave one county out, leave one year out (uncorrected).
Writes pilot/results/complete_round_2026_11/replication/primary_B/{results.csv,loo.csv,pool.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.primary_b


## Samples

          sample      n  cells  cohort_cells  rainfed_cells  counties     years                                                                                         columns dropped
kansas_2016_2024 171708  20159          7583          12576        37 2016-2024 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr D_Irr    none

## Contrasts (mm, 20 m vs 70 m per 200 mm deficit; irrigated minus rainfed)

          sample                version se_type  contrast_mm  se_mm  lo_mm  hi_mm  min_eig_S_minus_G  diagG_over_S  base_share                        note
kansas_2016_2024            uncorrected current       -2.193  2.635 -7.536  3.150                NaN           NaN         NaN                         NaN
kansas_2016_2024            uncorrected  fixest       -2.193  2.472 -7.207  2.821                NaN           NaN         NaN                         NaN
kansas_2016_2024  corrected (share 0.5) current        2.775  6.233 -9.866 15.416       2.432270e+02         0.114        0.50                         NaN
kansas_2016_2024  corrected (share 0.5)  fixest        2.775  5.849 -9.088 14.637       2.432270e+02         0.114        0.50                         NaN
kansas_2016_2024 corrected (share 0.25) current       -0.577  4.405 -9.511  8.356       2.459710e+02         0.087        0.25                         NaN
kansas_2016_2024 corrected (share 0.25)  fixest       -0.577  4.134 -8.961  7.806       2.459710e+02         0.087        0.25                         NaN
kansas_2016_2024  corrected (share 1.0)     NaN          NaN    NaN    NaN    NaN      -5.304684e+10         0.172        1.00 S - G not positive definite

## Pool (uncorrected, inverse-variance)

         samples  contrast_mm  se_mm  lo_mm  hi_mm   Q  Q_df  Q_p  I2
kansas_2016_2024       -2.193  2.635 -7.357  2.971 0.0     0  NaN 0.0

## Leave-one-out range of the uncorrected contrast

          sample   min   max
kansas_2016_2024 -5.08 -0.01
