# Option B primary test (confirmatory) - Nebraska thickness with UNL-CSD wells (after the results)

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

           sample      n  cells  cohort_cells  rainfed_cells  counties     years  dry_county_years                                                                                   columns         dropped
 kansas_2011_2015 101271  20970          8352          12618        37 2011-2015                56 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr            none
      sw_nebraska  68512   9233          6772           2461        13 2016-2024                35                 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D limit_D_Irr limit limit_Irr
texas_high_plains  26510   7549          3522           4027        36 2016-2024                65 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr            none

## Contrasts (mm, 20 m vs 70 m per 200 mm deficit; irrigated minus rainfed)

           sample                                   version se_type  contrast_mm  se_mm   lo_mm  hi_mm  min_eig_S_minus_G  diagG_over_S  base_share      errors  diagG_over_S_col1                        note
 kansas_2011_2015                               uncorrected current       -5.046  2.110  -9.324 -0.767                NaN           NaN         NaN         NaN                NaN                         NaN
 kansas_2011_2015                               uncorrected  fixest       -5.046  1.876  -8.851 -1.241                NaN           NaN         NaN         NaN                NaN                         NaN
 kansas_2011_2015                     corrected (share 0.5) current       -6.628  3.077 -12.870 -0.387       3.180000e-01         0.104        0.50     spatial              0.631                         NaN
 kansas_2011_2015                     corrected (share 0.5)  fixest       -6.628  2.737 -12.179 -1.077       3.180000e-01         0.104        0.50     spatial              0.631                         NaN
 kansas_2011_2015                    corrected (share 0.25) current       -6.182  2.746 -11.751 -0.613       3.180000e-01         0.076        0.25     spatial              0.488                         NaN
 kansas_2011_2015                    corrected (share 0.25)  fixest       -6.182  2.442 -11.135 -1.229       3.180000e-01         0.076        0.25     spatial              0.488                         NaN
 kansas_2011_2015                     corrected (share 1.0) current        6.404 18.858 -31.843 44.650       3.180000e-01         0.156        1.00     spatial              0.907                         NaN
 kansas_2011_2015                     corrected (share 1.0)  fixest        6.404 16.773 -27.614 40.421       3.180000e-01         0.156        1.00     spatial              0.907                         NaN
 kansas_2011_2015 corrected (independent errors, share 0.5) current       -6.587  3.125 -12.925 -0.250       3.180000e-01         0.107        0.50 independent              0.663                         NaN
 kansas_2011_2015 corrected (independent errors, share 0.5)  fixest       -6.587  2.779 -12.224 -0.951       3.180000e-01         0.107        0.50 independent              0.663                         NaN
      sw_nebraska                               uncorrected current      -13.446  2.855 -19.665 -7.226                NaN           NaN         NaN         NaN                NaN                         NaN
      sw_nebraska                               uncorrected  fixest      -13.446  2.653 -19.225 -7.666                NaN           NaN         NaN         NaN                NaN                         NaN
      sw_nebraska                     corrected (share 0.5) current      -14.694  3.238 -21.750 -7.639       1.224663e+07         0.030        0.50     spatial              0.221                         NaN
      sw_nebraska                     corrected (share 0.5)  fixest      -14.694  3.009 -21.251 -8.138       1.224663e+07         0.030        0.50     spatial              0.221                         NaN
      sw_nebraska                    corrected (share 0.25) current      -14.195  3.076 -20.897 -7.493       1.227139e+07         0.019        0.25     spatial              0.137                         NaN
      sw_nebraska                    corrected (share 0.25)  fixest      -14.195  2.858 -20.423 -7.967       1.227139e+07         0.019        0.25     spatial              0.137                         NaN
      sw_nebraska                     corrected (share 1.0) current      -15.865  3.652 -23.823 -7.908       1.218381e+07         0.057        1.00     spatial              0.405                         NaN
      sw_nebraska                     corrected (share 1.0)  fixest      -15.865  3.394 -23.260 -8.471       1.218381e+07         0.057        1.00     spatial              0.405                         NaN
      sw_nebraska corrected (independent errors, share 0.5) current      -14.765  3.269 -21.888 -7.641       1.224193e+07         0.033        0.50 independent              0.247                         NaN
      sw_nebraska corrected (independent errors, share 0.5)  fixest      -14.765  3.038 -21.384 -8.145       1.224193e+07         0.033        0.50 independent              0.247                         NaN
texas_high_plains                               uncorrected current        5.063 14.008 -23.375 33.500                NaN           NaN         NaN         NaN                NaN                         NaN
texas_high_plains                               uncorrected  fixest        5.063 11.795 -18.882 29.007                NaN           NaN         NaN         NaN                NaN                         NaN
texas_high_plains                     corrected (share 0.5)     NaN          NaN    NaN     NaN    NaN      -7.482843e+10         1.402        0.50     spatial              5.496 S - G not positive definite
texas_high_plains                    corrected (share 0.25)     NaN          NaN    NaN     NaN    NaN      -6.308509e+10         1.194        0.25     spatial              4.815 S - G not positive definite
texas_high_plains                     corrected (share 1.0)     NaN          NaN    NaN     NaN    NaN      -9.625842e+10         1.779        1.00     spatial              6.723 S - G not positive definite

## Pools (uncorrected; fixest SE first, current SE beside)

                                         samples se_type     Q  Q_df  Q_p    I2   tau2                               pool  contrast_mm  se_mm   lo_mm  hi_mm
kansas_2011_2015, sw_nebraska, texas_high_plains  fixest 7.862     2 0.02 0.746 29.244    fixed effect (inverse variance)       -7.633  1.519 -10.610 -4.656
kansas_2011_2015, sw_nebraska, texas_high_plains  fixest 7.862     2 0.02 0.746 29.244 random effects (DerSimonian-Laird)       -7.724  3.952 -15.470  0.022
kansas_2011_2015, sw_nebraska, texas_high_plains current 6.459     2 0.04 0.690 26.783    fixed effect (inverse variance)       -7.824  1.684 -11.125 -4.523
kansas_2011_2015, sw_nebraska, texas_high_plains current 6.459     2 0.04 0.690 26.783 random effects (DerSimonian-Laird)       -8.042  3.918 -15.722 -0.362

## Leave-one-out range of the uncorrected contrast

           sample    min   max
 kansas_2011_2015  -9.72 -3.19
      sw_nebraska -15.00 -6.63
texas_high_plains  -9.27 13.56
