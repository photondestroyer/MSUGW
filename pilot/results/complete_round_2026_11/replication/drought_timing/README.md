# Drought timing of the extra ET (exploratory)

Drought timing of the extra ET that groundwater (pumping) supplies, all four samples. EXPLORATORY (analysis_plan.md
section 10, row of 2026-11-28; the user's hypothesis, asked after the results were read).

Hypothesis: the extra ET is largest at drought onset and tapers towards a lower, steady value as stored water is used
and supply falls to what the aquifer can transmit (pumping shocks blur when and where it levels off).

Extra ET X (county x year x month, May-September) = mean whole-cell ensemble ET of cohort (irrigated) cells minus mean
of rainfed cells in the county (cells and cell-years of primary_b.design; month valid when >= 4 of 6 models, D21).
Classes: all cohort cells, and the thin and thick thirds (tertiles of cohort uncapped thickness A_raw, as yearly_gap).
Dry season: the sample's dry_season flag (D20).
  (A) within season:  X = county x month effects + sum_m beta_m [dry season][month m]; beta_m in mm, and as % of the
      mean X in the other seasons (the ratio removes the crop calendar, which alone makes X peak in July-August).
  (B) across seasons: July-August X = county effects + sum_k b_k [k-th consecutive dry season], k = 1 (onset year),
      2, 3+; and the slope of X per 100 mm of seasonal deficit anomaly in onset against later dry seasons.
      A year before the sample counts as not dry (shortcut: Kansas 2011 and Nebraska 2016 may be second years).
County clusters, t with G - 1 df below 50 counties; fixest-type SE (as every replication table since 2026-11-26).
Writes pilot/results/complete_round_2026_11/replication/drought_timing/{within_season.csv,across_seasons.csv,README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.drought_timing


Thickness thirds (m): kansas_2011_2015 30.9 / 52.5, sw_nebraska 66.4 / 115.6, texas_high_plains 15.0 / 19.6, kansas_2016_2024 29.0 / 49.8

## (A) Within season

```
           sample   cls outcome  month  dry_minus_other_mm  se_mm  lo_mm  hi_mm  other_mm  pct_of_other  dry_county_years  counties
 kansas_2011_2015   all       X      5                2.72   1.66  -0.65   6.08      5.00         54.37                56        37
 kansas_2011_2015   all       X      6               34.76   2.26  30.17  39.34     27.84        124.85                56        37
 kansas_2011_2015   all       X      7               47.04   1.86  43.26  50.81     67.99         69.18                56        37
 kansas_2011_2015   all       X      8               26.10   1.82  22.42  29.79     57.76         45.19                56        37
 kansas_2011_2015   all       X      9                1.89   1.26  -0.66   4.44     36.26          5.22                56        37
 kansas_2011_2015  thin       X      5                4.12   1.87   0.34   7.91      5.00         82.50                56        37
 kansas_2011_2015  thin       X      6               32.89   2.32  28.18  37.60     26.28        125.16                56        37
 kansas_2011_2015  thin       X      7               46.31   1.94  42.39  50.24     64.55         71.75                56        37
 kansas_2011_2015  thin       X      8               25.26   2.05  21.11  29.41     55.62         45.42                56        37
 kansas_2011_2015  thin       X      9                2.81   1.36   0.06   5.57     35.11          8.02                56        37
 kansas_2011_2015 thick       X      5               -0.28   2.56  -5.57   5.01      8.14         -3.41                40        24
 kansas_2011_2015 thick       X      6               36.57   2.61  31.16  41.98     31.79        115.05                40        24
 kansas_2011_2015 thick       X      7               55.33   2.87  49.39  61.26     72.03         76.80                40        24
 kansas_2011_2015 thick       X      8               29.68   2.83  23.83  35.53     61.82         48.01                40        24
 kansas_2011_2015 thick       X      9                1.86   2.37  -3.05   6.76     38.97          4.76                40        24
 kansas_2011_2015   all     irr      5               -1.96   1.22  -4.43   0.51     80.86         -2.42                56        37
 kansas_2011_2015   all     irr      6               16.29   1.65  12.94  19.64    119.16         13.67                56        37
 kansas_2011_2015   all     irr      7               17.55   1.29  14.92  20.17    162.01         10.83                56        37
 kansas_2011_2015   all     irr      8               -6.33   1.26  -8.87  -3.78    147.30         -4.29                56        37
 kansas_2011_2015   all     irr      9              -20.03   1.26 -22.57 -17.48     97.02        -20.64                56        37
 kansas_2011_2015   all    rain      5               -4.68   1.10  -6.91  -2.44     75.86         -6.16                56        37
 kansas_2011_2015   all    rain      6              -18.46   1.47 -21.44 -15.48     91.32        -20.22                56        37
 kansas_2011_2015   all    rain      7              -29.49   1.81 -33.15 -25.83     94.02        -31.37                56        37
 kansas_2011_2015   all    rain      8              -32.43   1.77 -36.01 -28.85     89.54        -36.22                56        37
 kansas_2011_2015   all    rain      9              -21.92   1.28 -24.51 -19.33     60.76        -36.07                56        37
      sw_nebraska   all       X      5                3.41   1.35   0.45   6.37     -9.74        -35.03                33        12
      sw_nebraska   all       X      6               14.10   1.87   9.99  18.21      7.49        188.22                33        12
      sw_nebraska   all       X      7               14.42   3.41   6.91  21.93     50.48         28.57                33        12
      sw_nebraska   all       X      8               21.10   2.48  15.65  26.55     45.36         46.52                33        12
      sw_nebraska   all       X      9               11.35   1.27   8.56  14.14     33.40         33.99                33        12
      sw_nebraska  thin       X      5                2.78   1.31  -0.19   5.75    -10.40        -26.71                30        10
      sw_nebraska  thin       X      6               14.25   2.04   9.63  18.87      4.96        287.50                30        10
      sw_nebraska  thin       X      7               16.17   3.60   8.03  24.31     50.22         32.19                30        10
      sw_nebraska  thin       X      8               21.06   2.66  15.04  27.07     45.64         46.14                30        10
      sw_nebraska  thin       X      9               11.19   1.46   7.90  14.49     33.42         33.50                30        10
      sw_nebraska thick       X      5                7.23   1.65   2.99  11.47    -12.04        -60.04                13         6
      sw_nebraska thick       X      6               14.13   3.53   5.04  23.21      6.31        223.90                13         6
      sw_nebraska thick       X      7               15.04   5.32   1.38  28.71     49.04         30.68                13         6
      sw_nebraska thick       X      8               27.15   3.93  17.06  37.25     46.00         59.03                13         6
      sw_nebraska thick       X      9               17.49   3.32   8.96  26.03     33.94         51.54                13         6
      sw_nebraska   all     irr      5               -6.07   1.63  -9.65  -2.48     69.42         -8.74                33        12
      sw_nebraska   all     irr      6                0.60   1.72  -3.20   4.39    111.38          0.54                33        12
      sw_nebraska   all     irr      7                4.71   1.16   2.16   7.25    164.58          2.86                33        12
      sw_nebraska   all     irr      8               10.45   1.27   7.65  13.25    146.10          7.15                33        12
      sw_nebraska   all     irr      9               -5.62   1.79  -9.56  -1.69    101.05         -5.57                33        12
      sw_nebraska   all    rain      5               -9.48   1.12 -11.94  -7.02     79.16        -11.98                33        12
      sw_nebraska   all    rain      6              -13.50   2.61 -19.25  -7.76    103.89        -13.00                33        12
      sw_nebraska   all    rain      7               -9.72   3.46 -17.32  -2.11    114.10         -8.52                33        12
      sw_nebraska   all    rain      8              -10.65   2.65 -16.48  -4.81    100.74        -10.57                33        12
      sw_nebraska   all    rain      9              -16.98   2.17 -21.75 -12.21     67.65        -25.09                33        12
texas_high_plains   all       X      5                7.19   2.44   2.19  12.18     19.15         37.53                50        28
texas_high_plains   all       X      6                6.30   2.92   0.31  12.29     22.61         27.86                50        28
texas_high_plains   all       X      7                0.44   3.83  -7.42   8.30     46.46          0.94                50        28
texas_high_plains   all       X      8                3.33   3.14  -3.12   9.77     51.02          6.52                50        28
texas_high_plains   all       X      9               -0.86   1.81  -4.59   2.86     32.29         -2.68                50        28
texas_high_plains  thin       X      5                5.89   2.79   0.08  11.71     18.81         31.33                41        21
texas_high_plains  thin       X      6                3.10   2.29  -1.69   7.88     19.61         15.80                41        21
texas_high_plains  thin       X      7                4.00   3.58  -3.46  11.47     37.81         10.58                41        21
texas_high_plains  thin       X      8                2.17   4.25  -6.70  11.04     45.43          4.78                41        21
texas_high_plains  thin       X      9               -2.15   2.66  -7.69   3.40     29.91         -7.18                41        21
texas_high_plains thick       X      5                8.11   2.40   3.19  13.02     19.32         41.96                50        28
texas_high_plains thick       X      6                6.73   3.25   0.06  13.40     25.24         26.66                50        28
texas_high_plains thick       X      7               -2.23   4.41 -11.28   6.82     52.43         -4.25                50        28
texas_high_plains thick       X      8                0.89   4.22  -7.77   9.55     56.22          1.58                50        28
texas_high_plains thick       X      9               -1.78   2.15  -6.20   2.63     34.21         -5.21                50        28
texas_high_plains   all     irr      5               -0.06   2.25  -4.69   4.57     86.56         -0.07                50        28
texas_high_plains   all     irr      6               -2.79   2.44  -7.80   2.21     98.64         -2.83                50        28
texas_high_plains   all     irr      7              -13.22   2.98 -19.33  -7.12    128.84        -10.26                50        28
texas_high_plains   all     irr      8              -17.36   1.88 -21.23 -13.49    136.99        -12.67                50        28
texas_high_plains   all     irr      9              -20.09   2.08 -24.36 -15.82    103.08        -19.49                50        28
texas_high_plains   all    rain      5               -7.25   2.94 -13.29  -1.21     67.41        -10.75                50        28
texas_high_plains   all    rain      6               -9.09   2.84 -14.93  -3.26     76.03        -11.96                50        28
texas_high_plains   all    rain      7              -13.66   2.75 -19.29  -8.02     82.38        -16.58                50        28
texas_high_plains   all    rain      8              -20.68   2.42 -25.66 -15.71     85.96        -24.06                50        28
texas_high_plains   all    rain      9              -19.23   1.89 -23.11 -15.35     70.79        -27.16                50        28
 kansas_2016_2024   all       X      5                7.70   1.24   5.18  10.22     -6.12       -125.77                96        37
 kansas_2016_2024   all       X      6               11.75   1.47   8.77  14.73     20.15         58.31                96        37
 kansas_2016_2024   all       X      7               12.99   1.94   9.05  16.93     57.61         22.55                96        37
 kansas_2016_2024   all       X      8               14.68   1.75  11.13  18.23     52.86         27.77                96        37
 kansas_2016_2024   all       X      9                7.98   1.14   5.66  10.30     29.98         26.61                96        37
 kansas_2016_2024  thin       X      5                6.64   2.00   2.59  10.69     -5.10       -130.23                95        37
 kansas_2016_2024  thin       X      6               11.66   1.94   7.72  15.60     19.07         61.13                95        37
 kansas_2016_2024  thin       X      7               13.46   2.16   9.08  17.84     55.34         24.32                95        37
 kansas_2016_2024  thin       X      8               14.43   1.82  10.75  18.12     51.23         28.18                95        37
 kansas_2016_2024  thin       X      9                7.39   1.31   4.74  10.04     28.74         25.70                95        37
 kansas_2016_2024 thick       X      5                6.64   2.27   1.98  11.30     -7.17        -92.63                74        28
 kansas_2016_2024 thick       X      6               11.09   2.00   6.99  15.19     23.26         47.67                74        28
 kansas_2016_2024 thick       X      7               15.60   3.50   8.41  22.79     62.60         24.92                74        28
 kansas_2016_2024 thick       X      8               19.02   2.78  13.32  24.72     55.93         34.00                74        28
 kansas_2016_2024 thick       X      9               10.24   2.41   5.30  15.19     29.94         34.21                74        28
 kansas_2016_2024   all     irr      5               -2.03   1.49  -5.05   1.00     82.81         -2.45                96        37
 kansas_2016_2024   all     irr      6               -1.91   1.56  -5.08   1.26    126.19         -1.52                96        37
 kansas_2016_2024   all     irr      7                0.54   1.34  -2.18   3.25    170.06          0.32                96        37
 kansas_2016_2024   all     irr      8                4.62   1.32   1.94   7.30    151.18          3.06                96        37
 kansas_2016_2024   all     irr      9               -1.44   0.99  -3.45   0.57     99.23         -1.45                96        37
 kansas_2016_2024   all    rain      5               -9.73   1.58 -12.94  -6.51     88.93        -10.94                96        37
 kansas_2016_2024   all    rain      6              -13.66   1.66 -17.02 -10.30    106.04        -12.88                96        37
 kansas_2016_2024   all    rain      7              -12.46   2.35 -17.21  -7.70    112.45        -11.08                96        37
 kansas_2016_2024   all    rain      8              -10.06   1.69 -13.48  -6.64     98.32        -10.23                96        37
 kansas_2016_2024   all    rain      9               -9.42   1.02 -11.48  -7.35     69.25        -13.60                96        37
```

## (B) Across seasons

```
           sample   cls                 term  est_mm  se_mm  lo_mm  hi_mm  county_years  counties
 kansas_2011_2015   all  run_1_minus_not_dry   74.48   4.64  65.08  83.89            34        37
 kansas_2011_2015   all  run_2_minus_not_dry   71.82   4.51  62.68  80.97            20        37
 kansas_2011_2015   all       per100mm_onset   20.79   1.11  18.54  23.05            34        37
 kansas_2011_2015   all       per100mm_later   23.40   2.16  19.02  27.78            20        37
 kansas_2011_2015   all     per100mm_not_dry   10.56   1.36   7.79  13.33           129        37
 kansas_2011_2015  thin  run_1_minus_not_dry   71.92   4.63  62.54  81.31            34        37
 kansas_2011_2015  thin  run_2_minus_not_dry   72.35   6.36  59.44  85.26            20        37
 kansas_2011_2015  thin       per100mm_onset   19.96   1.38  17.16  22.75            34        37
 kansas_2011_2015  thin       per100mm_later   23.59   2.77  17.98  29.20            20        37
 kansas_2011_2015  thin     per100mm_not_dry   10.48   1.75   6.93  14.03           129        37
 kansas_2011_2015 thick  run_1_minus_not_dry   91.61   4.88  81.51 101.71            23        24
 kansas_2011_2015 thick  run_2_minus_not_dry   73.92   6.68  60.10  87.74            15        24
 kansas_2011_2015 thick       per100mm_onset   22.99   1.32  20.25  25.73            23        24
 kansas_2011_2015 thick       per100mm_later   22.10   2.73  16.44  27.75            15        24
 kansas_2011_2015 thick     per100mm_not_dry   14.31   1.85  10.48  18.14            80        24
      sw_nebraska   all  run_1_minus_not_dry   29.31   7.09  13.70  44.91            23        12
      sw_nebraska   all  run_2_minus_not_dry   31.78   4.62  21.61  41.95             5        12
      sw_nebraska   all run_3+_minus_not_dry   72.94   8.50  54.23  91.64             5        12
      sw_nebraska   all       per100mm_onset   18.21   4.01   9.39  27.04            23        12
      sw_nebraska   all       per100mm_later   27.81   2.64  22.00  33.63            10        12
      sw_nebraska   all     per100mm_not_dry    8.36   1.66   4.72  12.01            69        12
      sw_nebraska  thin  run_1_minus_not_dry   31.18   8.16  12.72  49.64            20        10
      sw_nebraska  thin  run_2_minus_not_dry   31.73   4.85  20.76  42.70             5        10
      sw_nebraska  thin run_3+_minus_not_dry   70.36   7.61  53.15  87.58             5        10
      sw_nebraska  thin       per100mm_onset   21.09   3.66  12.82  29.37            20        10
      sw_nebraska  thin       per100mm_later   27.05   1.98  22.56  31.53            10        10
      sw_nebraska  thin     per100mm_not_dry    7.74   1.75   3.79  11.69            57        10
      sw_nebraska thick  run_1_minus_not_dry   36.77  10.40  10.04  63.50            11         6
      sw_nebraska thick  run_2_minus_not_dry   45.15   3.47  36.24  54.06             1         6
      sw_nebraska thick run_3+_minus_not_dry  120.11   3.47 111.20 129.02             1         6
texas_high_plains   all  run_1_minus_not_dry    6.21   5.75  -5.60  18.01            43        28
texas_high_plains   all  run_2_minus_not_dry   11.49   7.62  -4.14  27.13             1        28
texas_high_plains   all run_3+_minus_not_dry  -21.37  25.68 -74.05  31.31             6        28
texas_high_plains   all       per100mm_onset    2.51   3.23  -4.13   9.14            43        28
texas_high_plains   all       per100mm_later   -1.43   7.74 -17.32  14.46             7        28
texas_high_plains   all     per100mm_not_dry    4.89   2.69  -0.63  10.41            78        28
texas_high_plains  thin  run_1_minus_not_dry    6.89   7.68  -9.13  22.91            36        21
texas_high_plains  thin run_3+_minus_not_dry   -1.36  14.03 -30.62  27.91             5        21
texas_high_plains  thin       per100mm_onset    0.02   3.20  -6.65   6.70            36        21
texas_high_plains  thin       per100mm_later    5.15   4.53  -4.31  14.61             5        21
texas_high_plains  thin     per100mm_not_dry    8.88   4.50  -0.50  18.26            61        21
texas_high_plains thick  run_1_minus_not_dry    1.21   7.45 -14.08  16.50            43        28
texas_high_plains thick  run_2_minus_not_dry   31.64   9.57  12.02  51.27             1        28
texas_high_plains thick run_3+_minus_not_dry  -31.85  31.48 -96.44  32.74             6        28
texas_high_plains thick       per100mm_onset    2.83   4.09  -5.56  11.22            43        28
texas_high_plains thick       per100mm_later  -11.92  15.89 -44.53  20.68             7        28
texas_high_plains thick     per100mm_not_dry    3.84   2.73  -1.76   9.44            72        28
 kansas_2016_2024   all  run_1_minus_not_dry   25.23   3.90  17.32  33.13            65        37
 kansas_2016_2024   all  run_2_minus_not_dry   19.96   4.44  10.95  28.97            12        37
 kansas_2016_2024   all run_3+_minus_not_dry   45.65   5.35  34.80  56.49            19        37
 kansas_2016_2024   all       per100mm_onset   15.22   1.95  11.28  19.17            65        37
 kansas_2016_2024   all       per100mm_later   15.95   3.07   9.71  22.18            31        37
 kansas_2016_2024   all     per100mm_not_dry    7.87   0.74   6.37   9.36           228        37
 kansas_2016_2024  thin  run_1_minus_not_dry   24.30   4.49  15.20  33.40            64        37
 kansas_2016_2024  thin  run_2_minus_not_dry   28.31   6.07  16.00  40.62            12        37
 kansas_2016_2024  thin run_3+_minus_not_dry   45.26   5.38  34.35  56.17            19        37
 kansas_2016_2024  thin       per100mm_onset   15.24   2.05  11.07  19.41            64        37
 kansas_2016_2024  thin       per100mm_later   16.30   3.45   9.30  23.31            31        37
 kansas_2016_2024  thin     per100mm_not_dry    8.35   0.83   6.67  10.03           226        37
 kansas_2016_2024 thick  run_1_minus_not_dry   30.63   7.71  14.80  46.45            45        28
 kansas_2016_2024 thick  run_2_minus_not_dry   34.67  13.74   6.47  62.87            10        28
 kansas_2016_2024 thick run_3+_minus_not_dry   50.32   9.69  30.44  70.20            17        28
 kansas_2016_2024 thick       per100mm_onset   19.58   2.02  15.44  23.71            45        28
 kansas_2016_2024 thick       per100mm_later   16.67   5.43   5.53  27.80            27        28
 kansas_2016_2024 thick     per100mm_not_dry    8.37   1.06   6.19  10.55           170        28
```
