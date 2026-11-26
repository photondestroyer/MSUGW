# Next stpes.docx primary and its secondary tests

The Next stpes.docx primary test and its secondary tests, cohort-only form, in every sample, with the descriptive
curves of the pilot summary (analysis_plan.md section 10, row of 2026-11-25). Kansas 2016-2024 is exploratory.

Primary: cohort cells, July-August ensemble ET over baseline-irrigated pixels; cell and county-by-year effects; Abar x D,
root-zone storage x D, corn years x D, pumping limit alone and x D; county clusters (t, G - 1); contrast
beta[Abar x D] x (20 - 70) x 200 mm. Corrected for error in A (share 0.5) where S - G is positive.
Secondary (same form, uncorrected): peak-month ET; each of the six ET models; thermal mean; thickness uncapped;
whole-cell ET; soil moisture (S of the peak month for D; contrast (20 - 70) x (S q10 - median)); without pumping-limit
cells; rainfed placebo. Leave one county / year out. By month (May-September, monthly deficit; contrast 20 vs 70 m at
the month's 90th minus 50th percentile deficit). Yearly thin-minus-thick gap (Stage 1 form) and its trend.
Descriptive: peak-month ET by deciles of S (rainfed, thin, thick; mean of county means); quadratic surface in deficit
and thickness (year effects only); share of cohort among cohort and rainfed cells by thickness. Pool of the three
confirmatory samples.
Writes pilot/results/complete_round_2026_11/replication/option_a/*.csv and README.md.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.option_a


## Primary

 contrast_mm  se_mm  lo_mm  hi_mm     n  counties  cells            sample               version  min_eig_S_minus_G  diagG_over_S  base_share
       -2.59   1.82  -6.27   1.09 40277        37   8352  kansas_2011_2015           uncorrected                NaN           NaN         NaN
       -6.06   4.24 -14.66   2.55 40277        37   8352  kansas_2011_2015 corrected (share 0.5)               3.75          0.57         0.5
       -4.78   2.44 -10.10   0.54 49006        13   6715       sw_nebraska           uncorrected                NaN           NaN         NaN
       -5.99   3.06 -12.66   0.68 49006        13   6715       sw_nebraska corrected (share 0.5)        44743340.10          0.20         0.5
      -13.00  13.02 -39.67  13.67 11202        29   3521 texas_high_plains           uncorrected                NaN           NaN         NaN
       -6.06   2.64 -11.40  -0.71 64609        37   7583  kansas_2016_2024           uncorrected                NaN           NaN         NaN
      -16.46   7.16 -30.99  -1.93 64609        37   7583  kansas_2016_2024 corrected (share 0.5)               5.53          0.62         0.5

## Pool

 contrast_mm  se_mm  lo_mm  hi_mm     Q  df  I2
       -3.49  1.448 -6.327 -0.652 1.057   2 0.0

## Secondary

 contrast_mm  se_mm  lo_mm  hi_mm      n  counties  cells            sample                                test
       -3.58   1.44  -6.51  -0.65  40289        37   8352  kansas_2011_2015                          peak month
       -2.56   1.43  -5.46   0.34  34809        37   8222  kansas_2011_2015             thermal mean (4 models)
       -1.46   1.26  -4.02   1.11  40277        37   8352  kansas_2011_2015                  thickness uncapped
       -2.34   1.60  -5.58   0.90  40285        37   8352  kansas_2011_2015                       whole-cell ET
        2.75   2.49  -2.30   7.80  35612        37   8231  kansas_2011_2015                      model disalexi
       -6.80   2.60 -12.07  -1.52  35511        37   8350  kansas_2011_2015                      model eemetric
       -2.54   1.21  -4.99  -0.09  35282        37   8222  kansas_2011_2015                      model geesebal
       -2.49   1.58  -5.68   0.71  35542        37   8223  kansas_2011_2015                         model ptjpl
       -6.71   1.64 -10.03  -3.39  36054        37   8350  kansas_2011_2015                          model sims
       -3.47   2.33  -8.19   1.25  35542        37   8223  kansas_2011_2015                        model ssebop
       -2.49   1.81  -6.16   1.18  39557        37   8208  kansas_2011_2015         without pumping-limit cells
       -0.74   2.02  -4.84   3.35  60986        37  12618  kansas_2011_2015        rainfed placebo (whole cell)
        0.38   1.28  -2.40   3.16  49011        13   6715       sw_nebraska                          peak month
       -4.91   3.48 -12.48   2.67  48267        13   6704       sw_nebraska             thermal mean (4 models)
       -1.26   1.16  -3.79   1.28  49006        13   6715       sw_nebraska                  thickness uncapped
       -6.00   2.37 -11.15  -0.85  49014        13   6716       sw_nebraska                       whole-cell ET
        6.64   4.48  -3.11  16.39  48487        13   6714       sw_nebraska                      model disalexi
      -12.83   6.36 -26.70   1.03  48406        13   6715       sw_nebraska                      model eemetric
       -4.99   2.47 -10.37   0.39  48544        13   6705       sw_nebraska                      model geesebal
       -3.87   1.96  -8.14   0.40  48627        13   6715       sw_nebraska                         model ptjpl
       -7.19   3.81 -15.49   1.10  48608        13   6715       sw_nebraska                          model sims
       -8.37   6.31 -22.11   5.37  48627        13   6715       sw_nebraska                        model ssebop
       -5.53   0.14  -5.88  -5.17  23747         6   3387       sw_nebraska         without pumping-limit cells
       -6.27   4.44 -16.05   3.51  16890        12   2324       sw_nebraska        rainfed placebo (whole cell)
        5.02   2.28  -0.14  10.19  22980        10   3957       sw_nebraska soil-moisture contrast (peak month)
        9.82   9.09  -8.81  28.44  11204        29   3521 texas_high_plains                          peak month
      -12.92  13.34 -40.24  14.40  11033        29   3518 texas_high_plains             thermal mean (4 models)
      -10.73  13.72 -38.85  17.38  11202        29   3521 texas_high_plains                  thickness uncapped
       -7.62   9.12 -26.30  11.05  11206        29   3522 texas_high_plains                       whole-cell ET
       -1.69  11.14 -24.51  21.12  11092        29   3519 texas_high_plains                      model disalexi
      -19.57  16.22 -52.80  13.66  11046        29   3519 texas_high_plains                      model eemetric
      -14.88  13.97 -43.50  13.74  11099        29   3518 texas_high_plains                      model geesebal
      -10.28  14.76 -40.51  19.94  11102        29   3519 texas_high_plains                         model ptjpl
      -13.70  14.40 -43.20  15.80  11012        29   3511 texas_high_plains                          model sims
      -15.32  16.64 -49.40  18.77  11102        29   3519 texas_high_plains                        model ssebop
        6.52  23.34 -47.30  60.34   1491         9    420 texas_high_plains         without pumping-limit cells
      -16.89  10.25 -37.73   3.95  15304        35   4027 texas_high_plains        rainfed placebo (whole cell)
       22.69  14.77  -7.63  53.00  10407        28   3411 texas_high_plains soil-moisture contrast (peak month)
       -2.75   1.52  -5.84   0.33  64800        37   7583  kansas_2016_2024                          peak month
       -6.28   2.80 -11.96  -0.59  60905        37   7476  kansas_2016_2024             thermal mean (4 models)
       -3.69   1.80  -7.35  -0.04  64609        37   7583  kansas_2016_2024                  thickness uncapped
       -5.75   2.33 -10.48  -1.02  64610        37   7583  kansas_2016_2024                       whole-cell ET
       -4.84   2.99 -10.91   1.24  62305        37   7581  kansas_2016_2024                      model disalexi
      -10.14   3.80 -17.85  -2.44  62213        37   7581  kansas_2016_2024                      model eemetric
       -3.07   2.04  -7.21   1.08  62121        37   7476  kansas_2016_2024                      model geesebal
       -3.47   2.01  -7.55   0.60  63078        37   7581  kansas_2016_2024                         model ptjpl
       -6.54   2.06 -10.71  -2.36  62990        37   7580  kansas_2016_2024                          model sims
       -8.27   3.46 -15.29  -1.24  63078        37   7581  kansas_2016_2024                        model ssebop
       -3.09   1.99  -7.15   0.98  50077        31   5961  kansas_2016_2024         without pumping-limit cells
       -3.96   3.30 -10.65   2.73 107098        37  12576  kansas_2016_2024        rainfed placebo (whole cell)
       -5.26   1.99  -9.32  -1.19  51450        32   7284  kansas_2016_2024 soil-moisture contrast (peak month)

## By month

 contrast_mm  se_mm  lo_mm  hi_mm     n  counties  cells            sample  month  deficit_p50  deficit_p90
        0.32   0.90  -1.50   2.14 40258        37   8352  kansas_2011_2015      5       146.96       213.46
       -0.10   1.01  -2.14   1.94 40289        37   8352  kansas_2011_2015      6       179.84       250.59
       -4.01   1.82  -7.70  -0.31 40289        37   8352  kansas_2011_2015      7       168.08       264.68
       -0.98   1.32  -3.66   1.69 40277        37   8352  kansas_2011_2015      8       138.19       194.14
        0.21   0.68  -1.16   1.58 40270        37   8352  kansas_2011_2015      9       130.92       158.90
        0.55   1.08  -1.79   2.89 48890        13   6715       sw_nebraska      5        32.46        78.05
        2.22   1.86  -1.84   6.28 49011        13   6715       sw_nebraska      6       148.31       189.43
       -0.22   1.69  -3.90   3.46 49007        13   6715       sw_nebraska      7       115.57       169.75
       -2.69   1.83  -6.69   1.30 49012        13   6715       sw_nebraska      8       107.70       185.95
        0.97   1.26  -1.77   3.71 49007        13   6715       sw_nebraska      9       113.38       148.20
        6.87   4.88  -3.13  16.86 11182        29   3521 texas_high_plains      5       185.48       236.71
       10.33   5.19  -0.30  20.96 11204        29   3521 texas_high_plains      6       173.51       239.94
      -11.40   6.75 -25.24   2.43 11204        29   3521 texas_high_plains      7       190.20       235.59
      -13.21   5.77 -25.03  -1.39 11202        29   3521 texas_high_plains      8       153.93       221.52
       -5.11   4.61 -14.55   4.32 11181        29   3521 texas_high_plains      9       110.98       155.95
        5.27   1.07   3.11   7.44 63401        37   7582  kansas_2016_2024      5        71.05       148.40
       -1.13   0.77  -2.70   0.44 65511        37   7583  kansas_2016_2024      6       139.66       192.17
        0.83   1.06  -1.32   2.98 64801        37   7583  kansas_2016_2024      7       136.28       183.95
       -2.68   0.89  -4.48  -0.89 64627        37   7583  kansas_2016_2024      8       119.97       187.22
       -0.96   0.64  -2.25   0.33 64927        37   7583  kansas_2016_2024      9       120.97       157.79

## Yearly trend

           sample  slope_per_200mm     lo    hi  years thirds_cut_m
 kansas_2011_2015             6.11  -3.56 15.79      5  30.9 / 52.5
      sw_nebraska            -4.32 -15.72  7.08      9 66.4 / 115.6
texas_high_plains            -6.39 -15.33  2.55      8  15.0 / 19.6
 kansas_2016_2024             4.41  -5.51 14.34      9  29.0 / 49.8
