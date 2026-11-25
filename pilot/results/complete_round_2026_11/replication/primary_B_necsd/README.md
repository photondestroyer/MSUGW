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

           sample      n  cells  cohort_cells  rainfed_cells  counties     years                                                                                   columns         dropped
 kansas_2011_2015 101271  20970          8352          12618        37 2011-2015 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr            none
      sw_nebraska  68512   9233          6772           2461        13 2016-2024                 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D limit_D_Irr limit limit_Irr
texas_high_plains  26510   7549          3522           4027        36 2016-2024 Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit limit_D limit_Irr limit_D_Irr            none

## Contrasts (mm, 20 m vs 70 m per 200 mm deficit; irrigated minus rainfed)

           sample                version se_type  contrast_mm  se_mm   lo_mm  hi_mm  min_eig_S_minus_G  diagG_over_S  base_share
 kansas_2011_2015            uncorrected current       -5.046  2.110  -9.324 -0.767                NaN           NaN         NaN
 kansas_2011_2015            uncorrected  fixest       -5.046  1.876  -8.851 -1.241                NaN           NaN         NaN
 kansas_2011_2015  corrected (share 0.5) current       -6.628  3.077 -12.870 -0.387              0.318         0.104        0.50
 kansas_2011_2015  corrected (share 0.5)  fixest       -6.628  2.737 -12.179 -1.077              0.318         0.104        0.50
 kansas_2011_2015 corrected (share 0.25) current       -6.182  2.746 -11.751 -0.613              0.318         0.076        0.25
 kansas_2011_2015 corrected (share 0.25)  fixest       -6.182  2.442 -11.135 -1.229              0.318         0.076        0.25
 kansas_2011_2015  corrected (share 1.0) current        6.404 18.858 -31.843 44.650              0.318         0.156        1.00
 kansas_2011_2015  corrected (share 1.0)  fixest        6.404 16.773 -27.614 40.421              0.318         0.156        1.00
      sw_nebraska            uncorrected current      -13.446  2.855 -19.665 -7.226                NaN           NaN         NaN
      sw_nebraska            uncorrected  fixest      -13.446  2.653 -19.225 -7.666                NaN           NaN         NaN
      sw_nebraska  corrected (share 0.5) current      -14.724  3.243 -21.790 -7.658       12245011.396         0.031        0.50
      sw_nebraska  corrected (share 0.5)  fixest      -14.724  3.013 -21.290 -8.158       12245011.396         0.031        0.50
      sw_nebraska corrected (share 0.25) current      -14.193  3.072 -20.886 -7.499       12271413.626         0.019        0.25
      sw_nebraska corrected (share 0.25)  fixest      -14.193  2.855 -20.413 -7.973       12271413.626         0.019        0.25
      sw_nebraska  corrected (share 1.0) current      -15.790  3.699 -23.850 -7.730       12186442.313         0.055        1.00
      sw_nebraska  corrected (share 1.0)  fixest      -15.790  3.438 -23.280 -8.300       12186442.313         0.055        1.00
texas_high_plains            uncorrected current        5.063 14.008 -23.375 33.500                NaN           NaN         NaN
texas_high_plains            uncorrected  fixest        5.063 11.795 -18.882 29.007                NaN           NaN         NaN

## Pool (uncorrected, inverse-variance)

                                         samples  contrast_mm  se_mm   lo_mm  hi_mm     Q  Q_df  Q_p   I2
kansas_2011_2015, sw_nebraska, texas_high_plains       -7.824  1.684 -11.125 -4.523 6.459     2 0.04 0.69

## Leave-one-out range of the uncorrected contrast

           sample    min   max
 kansas_2011_2015  -9.72 -3.19
      sw_nebraska -15.00 -6.63
texas_high_plains  -9.27 13.56
