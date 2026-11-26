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

 contrast_mm  se_mm   lo_mm  hi_mm  se_current_mm  lo_current_mm  hi_current_mm       n  counties  cells  dry_county_years            sample                                   version  min_eig_S_minus_G  diagG_over_S  base_share      errors                        note
       -2.59   1.61   -5.86   0.68           1.82          -6.27           1.09 40277.0      37.0 8352.0              56.0  kansas_2011_2015                               uncorrected                NaN           NaN         NaN         NaN                         NaN
       -6.06   3.77  -13.70   1.58           4.24         -14.66           2.55 40277.0      37.0 8352.0              56.0  kansas_2011_2015                     corrected (share 0.5)       3.750000e+00          0.57        0.50     spatial                         NaN
       -4.51   2.81  -10.20   1.18           3.16         -10.92           1.90 40277.0      37.0 8352.0              56.0  kansas_2011_2015                    corrected (share 0.25)       3.750000e+00          0.42        0.25     spatial                         NaN
      -16.44  10.22  -37.17   4.29          11.51         -39.79           6.91 40277.0      37.0 8352.0              56.0  kansas_2011_2015                     corrected (share 1.0)       3.740000e+00          0.83        1.00     spatial                         NaN
       -6.64   4.13  -15.01   1.73           4.65         -16.07           2.79 40277.0      37.0 8352.0              56.0  kansas_2011_2015 corrected (independent errors, share 0.5)       3.750000e+00          0.60        0.50 independent                         NaN
       -4.78   2.27   -9.71   0.16           2.44         -10.10           0.54 49006.0      13.0 6715.0              35.0       sw_nebraska                               uncorrected                NaN           NaN         NaN         NaN                         NaN
       -6.02   2.86  -12.25   0.20           3.08         -12.73           0.68 49006.0      13.0 6715.0              35.0       sw_nebraska                     corrected (share 0.5)       4.474184e+07          0.21        0.50     spatial                         NaN
       -5.42   2.57  -11.02   0.18           2.77         -11.46           0.61 49006.0      13.0 6715.0              35.0       sw_nebraska                    corrected (share 0.25)       4.477069e+07          0.12        0.25     spatial                         NaN
       -7.63   3.62  -15.52   0.25           3.90         -16.13           0.86 49006.0      13.0 6715.0              35.0       sw_nebraska                     corrected (share 1.0)       4.466499e+07          0.37        1.00     spatial                         NaN
       -6.21   2.94  -12.61   0.20           3.17         -13.11           0.70 49006.0      13.0 6715.0              35.0       sw_nebraska corrected (independent errors, share 0.5)       4.473319e+07          0.23        0.50 independent                         NaN
      -13.00  10.69  -34.89   8.89          13.02         -39.67          13.67 11202.0      29.0 3521.0              51.0 texas_high_plains                               uncorrected                NaN           NaN         NaN         NaN                         NaN
         NaN    NaN     NaN    NaN            NaN            NaN            NaN     NaN       NaN    NaN               NaN texas_high_plains                     corrected (share 0.5)      -2.823769e+10          8.94        0.50     spatial S - G not positive definite
         NaN    NaN     NaN    NaN            NaN            NaN            NaN     NaN       NaN    NaN               NaN texas_high_plains                    corrected (share 0.25)      -2.408755e+10          7.77        0.25     spatial S - G not positive definite
         NaN    NaN     NaN    NaN            NaN            NaN            NaN     NaN       NaN    NaN               NaN texas_high_plains                     corrected (share 1.0)      -3.689099e+10         11.37        1.00     spatial S - G not positive definite
       -6.06   2.47  -11.06  -1.05           2.64         -11.40          -0.71 64609.0      37.0 7583.0              96.0  kansas_2016_2024                               uncorrected                NaN           NaN         NaN         NaN                         NaN
      -16.73   6.82  -30.57  -2.90           7.28         -31.50          -1.97 64609.0      37.0 7583.0              96.0  kansas_2016_2024                     corrected (share 0.5)       5.530000e+00          0.63        0.50     spatial                         NaN
      -11.65   4.75  -21.28  -2.02           5.07         -21.93          -1.37 64609.0      37.0 7583.0              96.0  kansas_2016_2024                    corrected (share 0.25)       5.530000e+00          0.47        0.25     spatial                         NaN
     -113.56  46.29 -207.44 -19.67          49.41        -213.77         -13.34 64609.0      37.0 7583.0              96.0  kansas_2016_2024                     corrected (share 1.0)       5.470000e+00          0.94        1.00     spatial                         NaN
      -18.72   7.63  -34.20  -3.24           8.15         -35.25          -2.20 64609.0      37.0 7583.0              96.0  kansas_2016_2024 corrected (independent errors, share 0.5)       5.530000e+00          0.67        0.50 independent                         NaN

## Pool

se_type  contrast_mm  se_mm  lo_mm  hi_mm     Q  df  I2
 fixest       -3.471  1.303 -6.025 -0.917 1.427   2 0.0
current       -3.490  1.448 -6.327 -0.652 1.057   2 0.0

## Secondary

 contrast_mm  se_mm  lo_mm  hi_mm  se_current_mm  lo_current_mm  hi_current_mm      n  counties  cells  dry_county_years            sample                                test
       -3.58   1.28  -6.18  -0.98           1.44          -6.51          -0.65  40289        37   8352                56  kansas_2011_2015                          peak month
       -2.56   1.25  -5.09  -0.04           1.43          -5.46           0.34  34809        37   8222                55  kansas_2011_2015             thermal mean (4 models)
       -1.46   1.12  -3.74   0.82           1.26          -4.02           1.11  40277        37   8352                56  kansas_2011_2015                  thickness uncapped
       -2.34   1.42  -5.21   0.53           1.60          -5.58           0.90  40285        37   8352                56  kansas_2011_2015                       whole-cell ET
        2.75   2.17  -1.66   7.16           2.49          -2.30           7.80  35612        37   8231                56  kansas_2011_2015                      model disalexi
       -6.80   2.27 -11.40  -2.20           2.60         -12.07          -1.52  35511        37   8350                56  kansas_2011_2015                      model eemetric
       -2.54   1.05  -4.68  -0.40           1.21          -4.99          -0.09  35282        37   8222                56  kansas_2011_2015                      model geesebal
       -2.49   1.38  -5.28   0.31           1.58          -5.68           0.71  35542        37   8223                56  kansas_2011_2015                         model ptjpl
       -6.71   1.43  -9.61  -3.81           1.64         -10.03          -3.39  36054        37   8350                56  kansas_2011_2015                          model sims
       -3.47   2.03  -7.59   0.66           2.33          -8.19           1.25  35542        37   8223                56  kansas_2011_2015                        model ssebop
       -2.49   1.61  -5.75   0.77           1.81          -6.16           1.18  39557        37   8208                56  kansas_2011_2015         without pumping-limit cells
       -0.74   1.79  -4.38   2.89           2.02          -4.84           3.35  60986        37  12618                56  kansas_2011_2015        rainfed placebo (whole cell)
        0.38   1.18  -2.20   2.96           1.28          -2.40           3.16  49011        13   6715                35       sw_nebraska                          peak month
       -4.91   3.22 -11.92   2.11           3.48         -12.48           2.67  48267        13   6704                35       sw_nebraska             thermal mean (4 models)
       -1.26   1.08  -3.60   1.09           1.16          -3.79           1.28  49006        13   6715                35       sw_nebraska                  thickness uncapped
       -6.00   2.19 -10.78  -1.22           2.37         -11.15          -0.85  49014        13   6716                35       sw_nebraska                       whole-cell ET
        6.64   4.15  -2.40  15.68           4.48          -3.11          16.39  48487        13   6714                35       sw_nebraska                      model disalexi
      -12.83   5.90 -25.68   0.02           6.36         -26.70           1.03  48406        13   6715                35       sw_nebraska                      model eemetric
       -4.99   2.29  -9.98  -0.00           2.47         -10.37           0.39  48544        13   6705                35       sw_nebraska                      model geesebal
       -3.87   1.82  -7.83   0.09           1.96          -8.14           0.40  48627        13   6715                35       sw_nebraska                         model ptjpl
       -7.19   3.53 -14.88   0.49           3.81         -15.49           1.10  48608        13   6715                35       sw_nebraska                          model sims
       -8.37   5.85 -21.10   4.37           6.31         -22.11           5.37  48627        13   6715                35       sw_nebraska                        model ssebop
       -5.53   0.13  -5.85  -5.20           0.14          -5.88          -5.17  23747         6   3387                11       sw_nebraska         without pumping-limit cells
       -6.27   4.11 -15.32   2.78           4.44         -16.05           3.51  16890        12   2324                33       sw_nebraska        rainfed placebo (whole cell)
        5.02   2.07   0.33   9.72           2.28          -0.14          10.19  22980        10   3957                20       sw_nebraska soil-moisture contrast (peak month)
        9.82   7.46  -5.47  25.11           9.09          -8.81          28.44  11204        29   3521                51 texas_high_plains                          peak month
      -12.92  10.91 -35.27   9.43          13.34         -40.24          14.40  11033        29   3518                51 texas_high_plains             thermal mean (4 models)
      -10.73  11.26 -33.81  12.34          13.72         -38.85          17.38  11202        29   3521                51 texas_high_plains                  thickness uncapped
       -7.62   7.48 -22.95   7.71           9.12         -26.30          11.05  11206        29   3522                51 texas_high_plains                       whole-cell ET
       -1.69   9.12 -20.38  16.99          11.14         -24.51          21.12  11092        29   3519                51 texas_high_plains                      model disalexi
      -19.57  13.27 -46.75   7.61          16.22         -52.80          13.66  11046        29   3519                51 texas_high_plains                      model eemetric
      -14.88  11.44 -38.32   8.56          13.97         -43.50          13.74  11099        29   3518                51 texas_high_plains                      model geesebal
      -10.28  12.09 -35.04  14.47          14.76         -40.51          19.94  11102        29   3519                51 texas_high_plains                         model ptjpl
      -13.70  11.78 -37.84  10.43          14.40         -43.20          15.80  11012        29   3511                49 texas_high_plains                          model sims
      -15.32  13.63 -43.23  12.60          16.64         -49.40          18.77  11102        29   3519                51 texas_high_plains                        model ssebop
        6.52  19.38 -38.17  51.21          23.34         -47.30          60.34   1491         9    420                24 texas_high_plains         without pumping-limit cells
      -16.89   8.74 -34.65   0.87          10.25         -37.73           3.95  15304        35   4027                64 texas_high_plains        rainfed placebo (whole cell)
       22.69  12.00  -1.95  47.32          14.77          -7.63          53.00  10407        28   3411                48 texas_high_plains soil-moisture contrast (peak month)
       -2.75   1.43  -5.64   0.14           1.52          -5.84           0.33  64800        37   7583                96  kansas_2016_2024                          peak month
       -6.28   2.62 -11.59  -0.97           2.80         -11.96          -0.59  60905        37   7476                96  kansas_2016_2024             thermal mean (4 models)
       -3.69   1.69  -7.12  -0.27           1.80          -7.35          -0.04  64609        37   7583                96  kansas_2016_2024                  thickness uncapped
       -5.75   2.18 -10.18  -1.32           2.33         -10.48          -1.02  64610        37   7583                96  kansas_2016_2024                       whole-cell ET
       -4.84   2.80 -10.51   0.84           2.99         -10.91           1.24  62305        37   7581                96  kansas_2016_2024                      model disalexi
      -10.14   3.55 -17.34  -2.95           3.80         -17.85          -2.44  62213        37   7581                96  kansas_2016_2024                      model eemetric
       -3.07   1.91  -6.94   0.81           2.04          -7.21           1.08  62121        37   7476                96  kansas_2016_2024                      model geesebal
       -3.47   1.88  -7.28   0.34           2.01          -7.55           0.60  63078        37   7581                96  kansas_2016_2024                         model ptjpl
       -6.54   1.93 -10.44  -2.63           2.06         -10.71          -2.36  62990        37   7580                96  kansas_2016_2024                          model sims
       -8.27   3.24 -14.84  -1.70           3.46         -15.29          -1.24  63078        37   7581                96  kansas_2016_2024                        model ssebop
       -3.09   1.86  -6.89   0.71           1.99          -7.15           0.98  50077        31   5961                76  kansas_2016_2024         without pumping-limit cells
       -3.96   3.10 -10.24   2.32           3.30         -10.65           2.73 107098        37  12576               100  kansas_2016_2024        rainfed placebo (whole cell)
       -5.26   1.84  -9.01  -1.50           1.99          -9.32          -1.19  51450        32   7284                71  kansas_2016_2024 soil-moisture contrast (peak month)

## By month

 contrast_mm  se_mm  lo_mm  hi_mm  se_current_mm  lo_current_mm  hi_current_mm     n  counties  cells  dry_county_years            sample  month  deficit_p50  deficit_p90
        0.32   0.80  -1.30   1.93           0.90          -1.50           2.14 40258        37   8352                56  kansas_2011_2015      5       146.96       213.46
       -0.10   0.89  -1.91   1.71           1.01          -2.14           1.94 40289        37   8352                56  kansas_2011_2015      6       179.84       250.59
       -4.01   1.62  -7.29  -0.73           1.82          -7.70          -0.31 40289        37   8352                56  kansas_2011_2015      7       168.08       264.68
       -0.98   1.17  -3.36   1.39           1.32          -3.66           1.69 40277        37   8352                56  kansas_2011_2015      8       138.19       194.14
        0.21   0.60  -1.01   1.43           0.68          -1.16           1.58 40270        37   8352                56  kansas_2011_2015      9       130.92       158.90
        0.55   1.00  -1.62   2.72           1.08          -1.79           2.89 48890        13   6715                35       sw_nebraska      5        32.46        78.05
        2.22   1.73  -1.54   5.99           1.86          -1.84           6.28 49011        13   6715                35       sw_nebraska      6       148.31       189.43
       -0.22   1.57  -3.63   3.19           1.69          -3.90           3.46 49007        13   6715                35       sw_nebraska      7       115.57       169.75
       -2.69   1.70  -6.40   1.01           1.83          -6.69           1.30 49012        13   6715                35       sw_nebraska      8       107.70       185.95
        0.97   1.17  -1.57   3.51           1.26          -1.77           3.71 49007        13   6715                35       sw_nebraska      9       113.38       148.20
        6.87   4.00  -1.33  15.07           4.88          -3.13          16.86 11182        29   3521                51 texas_high_plains      5       185.48       236.71
       10.33   4.26   1.60  19.06           5.19          -0.30          20.96 11204        29   3521                51 texas_high_plains      6       173.51       239.94
      -11.40   5.54 -22.76  -0.05           6.75         -25.24           2.43 11204        29   3521                51 texas_high_plains      7       190.20       235.59
      -13.21   4.74 -22.91  -3.51           5.77         -25.03          -1.39 11202        29   3521                51 texas_high_plains      8       153.93       221.52
       -5.11   3.78 -12.85   2.62           4.61         -14.55           4.32 11181        29   3521                51 texas_high_plains      9       110.98       155.95
        5.27   1.00   3.25   7.30           1.07           3.11           7.44 63401        37   7582                96  kansas_2016_2024      5        71.05       148.40
       -1.13   0.73  -2.60   0.34           0.77          -2.70           0.44 65511        37   7583                96  kansas_2016_2024      6       139.66       192.17
        0.83   0.99  -1.19   2.84           1.06          -1.32           2.98 64801        37   7583                96  kansas_2016_2024      7       136.28       183.95
       -2.68   0.83  -4.36  -1.00           0.89          -4.48          -0.89 64627        37   7583                96  kansas_2016_2024      8       119.97       187.22
       -0.96   0.60  -2.16   0.25           0.64          -2.25           0.33 64927        37   7583                96  kansas_2016_2024      9       120.97       157.79

## Yearly trend

           sample  slope_per_200mm     lo    hi  years thirds_cut_m
 kansas_2011_2015             6.11  -3.56 15.79      5  30.9 / 52.5
      sw_nebraska            -4.32 -15.72  7.08      9 66.4 / 115.6
texas_high_plains            -6.39 -15.33  2.55      8  15.0 / 19.6
 kansas_2016_2024             4.41  -5.51 14.34      9  29.0 / 49.8
