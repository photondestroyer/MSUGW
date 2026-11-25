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
 kansas_2011_2015            thermal mean July+August           uncorrected        -6.53  -12.15  -0.90  89965  20712        37
 kansas_2011_2015             peak month (whole cell)           uncorrected        -8.71  -15.66  -1.75 101294  20970        37
 kansas_2011_2015                  uncapped thickness           uncorrected        -2.66   -6.17   0.86 101271  20970        37
 kansas_2011_2015        rainfed placebo (whole cell)           uncorrected        -0.74   -4.84   3.35  60986  12618        37
 kansas_2011_2015          model disalexi July+August           uncorrected        -3.51   -7.24   0.22  91397  20740        37
 kansas_2011_2015          model eemetric July+August           uncorrected        -8.68  -15.86  -1.49  91239  20967        37
 kansas_2011_2015          model geesebal July+August           uncorrected        -4.74  -10.97   1.49  91049  20712        37
 kansas_2011_2015             model ptjpl July+August           uncorrected        -4.93   -8.70  -1.17  91324  20713        37
 kansas_2011_2015              model sims July+August           uncorrected        -5.06   -9.29  -0.83  92021  20957        37
 kansas_2011_2015            model ssebop July+August           uncorrected        -8.85  -17.01  -0.69  91323  20713        37
 kansas_2011_2015         without pumping-limit cells           uncorrected        -5.03   -9.30  -0.75 100471  20810        37
      sw_nebraska Option A (cohort, irrigated pixels)           uncorrected        -4.27   -9.88   1.35  50741   6771        13
      sw_nebraska Option A (cohort, irrigated pixels) corrected (share 0.5)        -5.41  -12.53   1.71  50741   6771        13
      sw_nebraska             whole cell, cohort only           uncorrected        -5.47  -11.15   0.20  50751   6772        13
      sw_nebraska            thermal mean July+August           uncorrected       -16.47  -22.48 -10.45  67692   9215        13
      sw_nebraska             peak month (whole cell)           uncorrected        -2.77   -8.36   2.82  68525   9233        13
      sw_nebraska                  uncapped thickness           uncorrected        -6.26  -13.02   0.50  68512   9233        13
      sw_nebraska        rainfed placebo (whole cell)           uncorrected        -5.73  -15.58   4.11  17761   2461        12
      sw_nebraska          model disalexi July+August           uncorrected        -8.70  -14.48  -2.93  67972   9229        13
      sw_nebraska          model eemetric July+August           uncorrected       -20.70  -27.87 -13.53  67919   9233        13
      sw_nebraska          model geesebal July+August           uncorrected       -15.50  -20.60 -10.39  68055   9219        13
      sw_nebraska             model ptjpl July+August           uncorrected        -8.25  -13.42  -3.07  68171   9233        13
      sw_nebraska              model sims July+August           uncorrected       -12.25  -21.54  -2.96  67923   9213        13
      sw_nebraska            model ssebop July+August           uncorrected       -21.06  -30.65 -11.47  68171   9233        13
      sw_nebraska         without pumping-limit cells           uncorrected       -18.55  -39.60   2.51  26110   3641         6
texas_high_plains Option A (cohort, irrigated pixels)           uncorrected       -13.00  -39.67  13.67  11202   3521        29
texas_high_plains             whole cell, cohort only           uncorrected        -7.62  -26.30  11.05  11206   3522        29
texas_high_plains            thermal mean July+August           uncorrected         7.23  -25.04  39.51  26148   7527        36
texas_high_plains             peak month (whole cell)           uncorrected        10.68   -8.36  29.72  26511   7549        36
texas_high_plains                  uncapped thickness           uncorrected         5.93  -23.17  35.04  26510   7549        36
texas_high_plains        rainfed placebo (whole cell)           uncorrected       -16.89  -37.73   3.95  15304   4027        35
texas_high_plains          model disalexi July+August           uncorrected         1.38  -18.08  20.85  26232   7530        36
texas_high_plains          model eemetric July+August           uncorrected         6.59  -36.99  50.18  26204   7534        36
texas_high_plains          model geesebal July+August           uncorrected         9.11  -27.67  45.89  26315   7536        36
texas_high_plains             model ptjpl July+August           uncorrected        11.35  -16.09  38.79  26319   7537        36
texas_high_plains              model sims July+August           uncorrected        -1.78  -23.10  19.55  25071   7328        36
texas_high_plains            model ssebop July+August           uncorrected        12.50  -19.55  44.55  26319   7537        36
texas_high_plains         without pumping-limit cells           uncorrected        -2.02  -70.11  66.08   6633   2101        18
texas_high_plains                 crop class rotation           uncorrected        -5.71  -52.87  41.44   4210   1432        31
texas_high_plains                   crop class cotton           uncorrected        21.23  -17.22  59.67  16125   3943        25
texas_high_plains                     crop class corn                   NaN          NaN     NaN    NaN   1124    484        17
texas_high_plains                     crop class none           uncorrected       -32.68 -125.51  60.16   1636    516        27
texas_high_plains                    crop class wheat           uncorrected         7.26  -45.26  59.78   3209   1106        28

## Sensitivities (NOT pre-registered)

           sample                                                   test      t     p  clusters  contrast_mm  se_mm   lo_mm  hi_mm   tau2
 kansas_2011_2015        wild cluster bootstrap p (primary, uncorrected)  2.392 0.014      37.0          NaN    NaN     NaN    NaN    NaN
      sw_nebraska        wild cluster bootstrap p (primary, uncorrected)  4.710 0.015      13.0          NaN    NaN     NaN    NaN    NaN
texas_high_plains        wild cluster bootstrap p (primary, uncorrected) -0.361 0.686      36.0          NaN    NaN     NaN    NaN    NaN
             pool random-effects (DerSimonian-Laird) pool of the primary    NaN   NaN       NaN       -8.042  3.918 -15.722 -0.362 26.783
