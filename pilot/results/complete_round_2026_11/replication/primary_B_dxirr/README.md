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

           sample      n  cells  cohort_cells  rainfed_cells  counties     years                                                                                         columns         dropped
 kansas_2011_2015 101271  20970          8352          12618        37 2011-2015 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr D_Irr            none
      sw_nebraska  65904   9040          6716           2324        13 2016-2024                 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D limit_D_Irr D_Irr limit limit_Irr
texas_high_plains  26510   7549          3522           4027        36 2016-2024 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr D_Irr            none

## Contrasts (mm, 20 m vs 70 m per 200 mm deficit; irrigated minus rainfed)

           sample                version se_type  contrast_mm  se_mm   lo_mm   hi_mm  min_eig_S_minus_G  diagG_over_S  base_share
 kansas_2011_2015            uncorrected current       -2.322  1.816  -6.006   1.362                NaN           NaN         NaN
 kansas_2011_2015            uncorrected  fixest       -2.322  1.616  -5.599   0.955                NaN           NaN         NaN
 kansas_2011_2015  corrected (share 0.5) current       -2.645  2.880  -8.487   3.197              0.318         0.104        0.50
 kansas_2011_2015  corrected (share 0.5)  fixest       -2.645  2.562  -7.841   2.551              0.318         0.104        0.50
 kansas_2011_2015 corrected (share 0.25) current       -2.632  2.490  -7.682   2.417              0.318         0.076        0.25
 kansas_2011_2015 corrected (share 0.25)  fixest       -2.632  2.214  -7.123   1.859              0.318         0.076        0.25
 kansas_2011_2015  corrected (share 1.0) current       33.010 33.632 -35.200 101.219              0.318         0.156        1.00
 kansas_2011_2015  corrected (share 1.0)  fixest       33.010 29.914 -27.659  93.678              0.318         0.156        1.00
      sw_nebraska            uncorrected current       -4.794  2.589 -10.436   0.847                NaN           NaN         NaN
      sw_nebraska            uncorrected  fixest       -4.794  2.403 -10.029   0.441                NaN           NaN         NaN
      sw_nebraska  corrected (share 0.5) current       -5.288  3.109 -12.061   1.485        3612798.113         0.030        0.50
      sw_nebraska  corrected (share 0.5)  fixest       -5.288  2.885 -11.573   0.997        3612798.113         0.030        0.50
      sw_nebraska corrected (share 0.25) current       -5.059  2.870 -11.312   1.194        3694105.668         0.017        0.25
      sw_nebraska corrected (share 0.25)  fixest       -5.059  2.663 -10.861   0.743        3694105.668         0.017        0.25
      sw_nebraska  corrected (share 1.0) current       -5.667  3.693 -13.713   2.380        3437756.723         0.053        1.00
      sw_nebraska  corrected (share 1.0)  fixest       -5.667  3.427 -13.133   1.800        3437756.723         0.053        1.00
texas_high_plains            uncorrected current        2.594 14.930 -27.716  32.905                NaN           NaN         NaN
texas_high_plains            uncorrected  fixest        2.594 12.571 -22.927  28.116                NaN           NaN         NaN

## Pool (uncorrected, inverse-variance)

                                         samples  contrast_mm  se_mm  lo_mm  hi_mm     Q  Q_df   Q_p  I2
kansas_2011_2015, sw_nebraska, texas_high_plains       -3.081   1.48 -5.981 -0.181 0.757     2 0.685 0.0

## Leave-one-out range of the uncorrected contrast

           sample    min   max
 kansas_2011_2015  -7.57 -0.60
      sw_nebraska  -6.85 -1.96
texas_high_plains -15.24 11.65
