# Year-to-year thin-to-thick gap (exploratory)

Year-to-year thin-to-thick gap, all four samples (analysis_plan.md section 10, row of 2026-11-25; Next stpes.docx
task 7 carried to the replication samples). EXPLORATORY.

Outcome W (July-August whole-cell ensemble ET) as cell anomalies (each cell's own mean removed). Thickness thirds cut
on cohort uncapped thickness A_raw (tertiles), the same cuts for rainfed cells. Per year:
  cohort        thin minus thick, cohort cells (Stage 1 form: no fixed effects, county clusters)
  beyond rainfed  anomaly on thin x Irr, thin and Irr, county effects, county clusters: the thin x Irr coefficient
Across years: OLS of each yearly gap on the year's mean seasonal deficit (counties with cohort cells), slope per
200 mm, t(years - 2) interval.
Writes pilot/results/complete_round_2026_11/replication/yearly_gap/{yearly.csv,trend.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.yearly_gap


## Trend across years

           sample            gap  slope_per_200mm     lo    hi  years     r
 kansas_2011_2015         cohort             9.38   3.32 15.44      5  0.94
 kansas_2011_2015 beyond_rainfed           -14.73 -48.05 18.59      5 -0.63
      sw_nebraska         cohort            -7.27 -18.24  3.70      9 -0.51
      sw_nebraska beyond_rainfed            12.08  -3.52 27.69      9  0.57
texas_high_plains         cohort            -3.92 -12.17  4.34      8 -0.43
texas_high_plains beyond_rainfed             1.94  -8.27 12.16      8  0.19
 kansas_2016_2024         cohort             1.97 -10.00 13.94      9  0.15
 kansas_2016_2024 beyond_rainfed             5.32  -5.27 15.92      9  0.41

## By year

           sample  year thirds_cut_m  deficit_mm  counties  cohort_cells  cohort_gap_mm  cohort_lo  cohort_hi  beyond_rainfed_gap_mm  beyond_rainfed_lo  beyond_rainfed_hi
 kansas_2011_2015  2011  30.9 / 53.1      913.64        37          5373          12.06      -0.47      24.58                 -45.65             -61.56             -29.75
 kansas_2011_2015  2012  30.9 / 53.1      979.20        37          5302          12.97       7.57      18.38                   5.72              -2.95              14.38
 kansas_2011_2015  2013  30.9 / 53.1      650.40        37          5276          -8.37     -16.71      -0.03                   9.89               1.14              18.65
 kansas_2011_2015  2014  30.9 / 53.1      568.73        37          5186          -7.37     -14.40      -0.35                   5.74              -1.50              12.98
 kansas_2011_2015  2015  30.9 / 53.1      456.28        37          5250          -7.79     -16.02       0.44                  22.49              13.65              31.33
      sw_nebraska  2016 66.4 / 115.8      518.51        13          4284           0.12      -2.97       3.21                  -3.09             -27.96              21.79
      sw_nebraska  2017 66.4 / 115.8      491.59        13          4110          -1.99      -7.23       3.25                  -7.10             -13.99              -0.21
      sw_nebraska  2018 66.4 / 115.8      372.50        13          4351           0.40      -4.02       4.83                 -18.34             -34.79              -1.88
      sw_nebraska  2019 66.4 / 115.8      228.97        13          4197          14.44       8.86      20.01                   3.72              -9.03              16.46
      sw_nebraska  2020 66.4 / 115.8      630.75        13          4328           8.30       4.83      11.76                  17.84               1.15              34.53
      sw_nebraska  2021 66.4 / 115.8      540.04        13          4265           3.76      -4.66      12.19                 -16.69             -27.70              -5.68
      sw_nebraska  2022 66.4 / 115.8      711.54        13          4193         -21.05     -26.23     -15.88                  23.90              -3.35              51.16
      sw_nebraska  2023 66.4 / 115.8      374.05        13          3351          -6.12     -10.79      -1.45                 -19.06             -30.36              -7.76
      sw_nebraska  2024 66.4 / 115.8      519.67        13           307           9.28       2.97      15.59                  -1.38              -9.63               6.87
texas_high_plains  2016  15.0 / 19.6      643.88        10           307           6.30      -6.20      18.80                   5.25              -8.85              19.36
texas_high_plains  2017  15.0 / 19.6      599.82        22           554           7.61      -0.15      15.37                   2.95              -6.62              12.52
texas_high_plains  2018  15.0 / 19.6      813.23        26          1408           9.08       1.64      16.52                  10.23               1.01              19.44
texas_high_plains  2019  15.0 / 19.6      749.32        13           183          12.24     -11.52      36.00                  13.96             -10.69              38.61
texas_high_plains  2020  15.0 / 19.6      984.30        30          2066          -2.29      -8.59       4.01                   5.43              -1.39              12.25
texas_high_plains  2021  15.0 / 19.6      589.18        12           359           5.65      -4.54      15.84                  -4.49             -21.73              12.75
texas_high_plains  2022  15.0 / 19.6      892.30        14           346           6.18      -5.96      18.32                   5.16             -10.71              21.04
texas_high_plains  2024  15.0 / 19.6      820.33        34          1885          -7.92     -14.01      -1.83                  -9.07             -15.99              -2.16
 kansas_2016_2024  2016  29.0 / 50.1      472.98        37          4758          -7.56     -13.33      -1.78                  -4.25             -14.76               6.25
 kansas_2016_2024  2017  29.0 / 50.1      542.17        37          4286          10.65       1.79      19.50                 -13.15             -24.64              -1.66
 kansas_2016_2024  2018  29.0 / 50.1      471.86        37          4576           1.56      -6.80       9.92                  -3.32             -13.27               6.62
 kansas_2016_2024  2019  29.0 / 50.1      404.41        37          4880          -8.57     -17.89       0.76                  -4.34             -12.54               3.87
 kansas_2016_2024  2020  29.0 / 50.1      642.51        37          4844           2.61      -6.62      11.84                   5.26              -4.93              15.45
 kansas_2016_2024  2021  29.0 / 50.1      581.70        37          4934          12.12       6.62      17.63                   0.23              -9.90              10.36
 kansas_2016_2024  2022  29.0 / 50.1      765.16        37          4750          -5.02     -10.58       0.55                   2.16              -9.89              14.21
 kansas_2016_2024  2023  29.0 / 50.1      444.70        37          4620          -0.74      -5.86       4.39                   0.68              -6.93               8.30
 kansas_2016_2024  2024  29.0 / 50.1      588.36        37          4719          -6.32     -13.47       0.83                  13.28              -3.94              30.49
