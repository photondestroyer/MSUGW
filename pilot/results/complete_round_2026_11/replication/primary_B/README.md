# Option B primary test (confirmatory)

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
      sw_nebraska  65904   9040          6716           2324        13 2016-2024                35                 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D limit_D_Irr limit limit_Irr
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
      sw_nebraska                               uncorrected current      -13.886  2.978 -20.375 -7.396                NaN           NaN         NaN         NaN                NaN                         NaN
      sw_nebraska                               uncorrected  fixest      -13.886  2.764 -19.907 -7.864                NaN           NaN         NaN         NaN                NaN                         NaN
      sw_nebraska                     corrected (share 0.5) current      -15.182  3.370 -22.523 -7.840       1.206037e+07         0.030        0.50     spatial              0.221                         NaN
      sw_nebraska                     corrected (share 0.5)  fixest      -15.182  3.127 -21.994 -8.369       1.206037e+07         0.030        0.50     spatial              0.221                         NaN
      sw_nebraska                    corrected (share 0.25) current      -14.596  3.188 -21.542 -7.650       1.208969e+07         0.017        0.25     spatial              0.127                         NaN
      sw_nebraska                    corrected (share 0.25)  fixest      -14.596  2.958 -21.042 -8.150       1.208969e+07         0.017        0.25     spatial              0.127                         NaN
      sw_nebraska                     corrected (share 1.0) current      -16.429  3.865 -24.849 -8.009       1.199325e+07         0.055        1.00     spatial              0.400                         NaN
      sw_nebraska                     corrected (share 1.0)  fixest      -16.429  3.586 -24.242 -8.615       1.199325e+07         0.055        1.00     spatial              0.400                         NaN
      sw_nebraska corrected (independent errors, share 0.5) current      -15.209  3.403 -22.624 -7.795       1.205753e+07         0.032        0.50 independent              0.243                         NaN
      sw_nebraska corrected (independent errors, share 0.5)  fixest      -15.209  3.158 -22.089 -8.329       1.205753e+07         0.032        0.50 independent              0.243                         NaN
texas_high_plains                               uncorrected current        5.063 14.008 -23.375 33.500                NaN           NaN         NaN         NaN                NaN                         NaN
texas_high_plains                               uncorrected  fixest        5.063 11.795 -18.882 29.007                NaN           NaN         NaN         NaN                NaN                         NaN
texas_high_plains                     corrected (share 0.5)     NaN          NaN    NaN     NaN    NaN      -7.443729e+10         1.395        0.50     spatial              5.472 S - G not positive definite
texas_high_plains                    corrected (share 0.25)     NaN          NaN    NaN     NaN    NaN      -6.288571e+10         1.191        0.25     spatial              4.803 S - G not positive definite
texas_high_plains                     corrected (share 1.0)     NaN          NaN    NaN     NaN    NaN      -9.706046e+10         1.795        1.00     spatial              6.775 S - G not positive definite

## Pools (uncorrected; fixest SE first, current SE beside)

                                         samples se_type     Q  Q_df   Q_p    I2   tau2                               pool  contrast_mm  se_mm   lo_mm  hi_mm
kansas_2011_2015, sw_nebraska, texas_high_plains  fixest 8.178     2 0.017 0.755 32.464    fixed effect (inverse variance)       -7.615  1.539 -10.632 -4.599
kansas_2011_2015, sw_nebraska, texas_high_plains  fixest 8.178     2 0.017 0.755 32.464 random effects (DerSimonian-Laird)       -7.804  4.133 -15.904  0.295
kansas_2011_2015, sw_nebraska, texas_high_plains current 6.723     2 0.035 0.703 29.901    fixed effect (inverse variance)       -7.805  1.709 -11.154 -4.456
kansas_2011_2015, sw_nebraska, texas_high_plains current 6.723     2 0.035 0.703 29.901 random effects (DerSimonian-Laird)       -8.136  4.106 -16.182 -0.089

## Leave-one-out range of the uncorrected contrast

           sample    min   max
 kansas_2011_2015  -9.72 -3.19
      sw_nebraska -15.24 -6.99
texas_high_plains  -9.27 13.56
