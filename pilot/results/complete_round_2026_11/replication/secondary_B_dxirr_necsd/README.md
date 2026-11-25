# Option A and secondary tests (labelled secondary); non-pre-registered sensitivities

Option A and the SECONDARY TESTS (analysis_plan.md section 6), labelled as such; confirmatory samples Kansas
2011-2015, SW Nebraska, Texas High Plains. Each changes one thing relative to the primary (primary_b):
  Option A               cohort only; outcome A (July + August ensemble over baseline-irrigated pixels); Abar x D,
                         rzws x D, corn x D, limit, limit x D; contrast beta[Abar x D] x (20 - 70) x 200 mm;
                         corrected (share 0.5) for Kansas 2011-15 and Nebraska
  whole cell, cohort     Option A form, outcome W
  model <m>, thermal     Option B form, July + August of each OpenET model / mean of eeMETRIC, geeSEBAL, SSEBop,
                         DisALEXI (all four valid)
  peak month             Option B form, ET (whole cell) of the county-year's peak month: the June-August month with
                         the largest deficit (gridMET reference ET minus rain, weather only)
  uncapped               Option B form, Abar without the 70 m cap
  rainfed placebo        rainfed cells only, Option A form, outcome W: no effect expected
  without limit cells    Option B form, cells ever under a pumping limit dropped (sample lost reported)
  crop class (Texas)     Option B form per crop class of 2013-2015 (R04)
  NOT RUN: the soil-moisture contrast (SMAP S per cell-month not processed for Texas / Nebraska; no SMAP for
  Kansas 2011-2015).
Non-pre-registered sensitivities (labelled): random-effects (DerSimonian-Laird) pool of the primary contrasts;
wild cluster bootstrap p-value of each primary contrast (restricted, Webb six-point weights, 999 draws).
Writes pilot/results/complete_round_2026_11/replication/secondary_B/{results.csv,sensitivity.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.secondary_b


           sample                                test               version  contrast_mm   lo_mm  hi_mm      n  cells  counties
 kansas_2011_2015 Option A (cohort, irrigated pixels)           uncorrected        -2.59   -6.27   1.09  40277   8352        37
 kansas_2011_2015 Option A (cohort, irrigated pixels) corrected (share 0.5)        -6.06  -14.66   2.55  40277   8352        37
 kansas_2011_2015             whole cell, cohort only           uncorrected        -2.34   -5.58   0.90  40285   8352        37
 kansas_2011_2015            thermal mean July+August           uncorrected        -3.95   -8.82   0.92  89965  20712        37
 kansas_2011_2015             peak month (whole cell)           uncorrected        -3.04   -9.18   3.09 101294  20970        37
 kansas_2011_2015                  uncapped thickness           uncorrected        -0.54   -3.55   2.47 101271  20970        37
 kansas_2011_2015        rainfed placebo (whole cell)           uncorrected        -0.74   -4.84   3.35  60986  12618        37
 kansas_2011_2015          model disalexi July+August           uncorrected        -2.62   -6.48   1.24  91397  20740        37
 kansas_2011_2015          model eemetric July+August           uncorrected        -6.38  -13.18   0.41  91239  20967        37
 kansas_2011_2015          model geesebal July+August           uncorrected        -1.80   -7.00   3.40  91049  20712        37
 kansas_2011_2015             model ptjpl July+August           uncorrected        -3.47   -6.65  -0.30  91324  20713        37
 kansas_2011_2015              model sims July+August           uncorrected        -4.56   -8.56  -0.57  92021  20957        37
 kansas_2011_2015            model ssebop July+August           uncorrected        -4.64  -11.86   2.58  91323  20713        37
 kansas_2011_2015         without pumping-limit cells           uncorrected        -2.31   -6.00   1.38 100471  20810        37
      sw_nebraska Option A (cohort, irrigated pixels)           uncorrected        -4.27   -9.88   1.35  50741   6771        13
      sw_nebraska Option A (cohort, irrigated pixels) corrected (share 0.5)        -5.41  -12.53   1.71  50741   6771        13
      sw_nebraska             whole cell, cohort only           uncorrected        -5.47  -11.15   0.20  50751   6772        13
      sw_nebraska            thermal mean July+August           uncorrected        -7.63  -13.11  -2.15  67692   9215        13
      sw_nebraska             peak month (whole cell)           uncorrected         2.94   -3.29   9.17  68525   9233        13
      sw_nebraska                  uncapped thickness           uncorrected         0.68   -4.93   6.28  68512   9233        13
      sw_nebraska        rainfed placebo (whole cell)           uncorrected        -5.73  -15.58   4.11  17761   2461        12
      sw_nebraska          model disalexi July+August           uncorrected        -2.52   -9.75   4.72  67972   9229        13
      sw_nebraska          model eemetric July+August           uncorrected        -9.89  -16.43  -3.35  67919   9233        13
      sw_nebraska          model geesebal July+August           uncorrected        -9.15  -15.38  -2.92  68055   9219        13
      sw_nebraska             model ptjpl July+August           uncorrected        -1.89   -5.32   1.54  68171   9233        13
      sw_nebraska              model sims July+August           uncorrected        -2.54   -9.34   4.27  67923   9213        13
      sw_nebraska            model ssebop July+August           uncorrected        -9.27  -17.69  -0.85  68171   9233        13
      sw_nebraska         without pumping-limit cells           uncorrected       -16.32  -33.29   0.65  26110   3641         6
texas_high_plains Option A (cohort, irrigated pixels)           uncorrected       -13.00  -39.67  13.67  11202   3521        29
texas_high_plains             whole cell, cohort only           uncorrected        -7.62  -26.30  11.05  11206   3522        29
texas_high_plains            thermal mean July+August           uncorrected         5.46  -27.93  38.84  26148   7527        36
texas_high_plains             peak month (whole cell)           uncorrected         9.23  -13.23  31.69  26511   7549        36
texas_high_plains                  uncapped thickness           uncorrected         3.61  -27.33  34.56  26510   7549        36
texas_high_plains        rainfed placebo (whole cell)           uncorrected       -16.89  -37.73   3.95  15304   4027        35
texas_high_plains          model disalexi July+August           uncorrected        -1.31  -23.22  20.61  26232   7530        36
texas_high_plains          model eemetric July+August           uncorrected         4.55  -39.88  48.97  26204   7534        36
texas_high_plains          model geesebal July+August           uncorrected         6.81  -31.47  45.10  26315   7536        36
texas_high_plains             model ptjpl July+August           uncorrected         9.65  -19.89  39.19  26319   7537        36
texas_high_plains              model sims July+August           uncorrected        -2.12  -21.92  17.68  25071   7328        36
texas_high_plains            model ssebop July+August           uncorrected        12.91  -19.34  45.16  26319   7537        36
texas_high_plains         without pumping-limit cells           uncorrected        -4.35  -93.91  85.20   6633   2101        18
texas_high_plains                 crop class rotation           uncorrected       -14.71  -64.73  35.31   4210   1432        31
texas_high_plains                   crop class cotton           uncorrected        20.76  -17.71  59.23  16125   3943        25
texas_high_plains                     crop class corn                   NaN          NaN     NaN    NaN   1124    484        17
texas_high_plains                     crop class none           uncorrected       -58.04 -158.27  42.20   1636    516        27
texas_high_plains                    crop class wheat           uncorrected         2.90  -47.48  53.29   3209   1106        28

## Sensitivities (NOT pre-registered)

           sample                                                   test      t     p  clusters  contrast_mm  se_mm  lo_mm  hi_mm  tau2
 kansas_2011_2015        wild cluster bootstrap p (primary, uncorrected)  1.278 0.208      37.0          NaN    NaN    NaN    NaN   NaN
      sw_nebraska        wild cluster bootstrap p (primary, uncorrected)  1.860 0.076      13.0          NaN    NaN    NaN    NaN   NaN
texas_high_plains        wild cluster bootstrap p (primary, uncorrected) -0.174 0.845      36.0          NaN    NaN    NaN    NaN   NaN
             pool random-effects (DerSimonian-Laird) pool of the primary    NaN   NaN       NaN       -3.049  1.442 -5.876 -0.223   0.0
