# Option A (Next stpes.docx primary) pooled - Nebraska thickness with UNL-CSD wells

Pool of the Next stpes.docx primary test (Option A: cohort cells, July + August ensemble ET over baseline-irrigated
pixels, Abar x D with the plan's controls). Per-sample contrasts are the 'Option A (cohort, irrigated pixels)' rows of
secondary_B (uncorrected, current SE). Pool = inverse-variance mean of Texas, Nebraska and Kansas 2011-2015 (admitted
by the version check, R11), normal 95% interval, Q and I2, as Next stpes.docx and analysis_plan.md section 8 define
it; DerSimonian-Laird random effects beside it (not pre-registered). Kansas 2016-2024 (stage2, exploratory) is listed
and never pooled. Option A has no irrigated term, so REP_DXIRR does not change it; REP_NECSD (Nebraska thickness with
UNL-CSD wells) does, and writes option_A_pool_necsd/.
Run:  python -m pilot.replication.pool_a

## Per sample (mm, 20 m vs 70 m per 200 mm deficit)

           sample  contrast_mm  se_mm   lo_mm  hi_mm     n  cells  counties                                    role
 kansas_2011_2015       -2.592  1.815  -6.273  1.089 40277   8352        37                    confirmatory, pooled
      sw_nebraska       -4.267  2.578  -9.885  1.351 50741   6771        13                    confirmatory, pooled
texas_high_plains      -13.001 13.020 -39.671 13.670 11202   3521        29                    confirmatory, pooled
 kansas_2016_2024       -5.671  2.548 -10.838 -0.504 67320   7583        37 exploratory (pilot years), never pooled

## Pool of the three confirmatory samples

                                                  pool  contrast_mm  se_mm  lo_mm  hi_mm     Q  Q_df   Q_p  I2  tau2
                         inverse variance (as defined)       -3.273  1.475 -6.163 -0.383 0.848   2.0 0.655 0.0   NaN
random effects, DerSimonian-Laird (not pre-registered)       -3.273  1.475 -6.163 -0.383   NaN   NaN   NaN NaN   0.0

## Corrected for thickness error (share 0.5; size only)

          sample  contrast_mm  lo_mm  hi_mm
kansas_2011_2015        -6.06 -14.66   2.55
     sw_nebraska        -5.41 -12.53   1.71
