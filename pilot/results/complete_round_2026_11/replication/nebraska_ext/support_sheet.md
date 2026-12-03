# Support sheet, nebraska_ext (no ET of this region read)

Support sheet per replication region (analysis_plan.md section 7). NO TEXAS OR NEBRASKA ET IS READ.

For SW Nebraska and Texas High Plains, from cells (rep_cells), thickness (rep_thickness) and weather only:
  1  cells, counties and dry county-years (May-September deficit, D01; dry seasons within the region, D20)
  2  each county's thickness range, cells under 30 m and over 50 m, and the thickness validation
  3  projected reliability of the thickness terms, diag(G)/diag(S) (Kansas round 2: 0.82): G from per-cell
     thickness errors drawn with the region's OWN correlograms (held-out water-table errors; base - second
     surface), as Stage 1, passed through the 70 m cap (R10: error = min(A, 70) - min(A - u, 70)); S the swept
     Gram of the design. Above 0.9 -> report the uncorrected test only.
  4  projected half-width of the primary contrast (Option B: beta[Abar x D x Irr] x (20 - 70) x 200) and of Option
     A (beta[Abar x D] x (20 - 70) x 200), by simulation as Check 2.6: noise with the Kansas variance components of
     non-dry July-August ET (irrigated pixels for cohort rows, whole cell for rainfed rows; Kansas ET was already
     seen), plus a county-level term (a county-specific slope on Abar x D) whose SD is set so that the same
     simulation on the Kansas primary design gives the observed Kansas SE (2.55 mm). County clusters, t with G-1.
Pumping-limit terms are not in the projection (Texas / Nebraska limits are not yet mapped).
Writes pilot/results/complete_round_2026_11/replication/<region>/support_sheet.{md,csv} and kansas_calibration.csv.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.support_sheet


                                                  item             value
                    cohort cells with usable thickness             11955
                   rainfed cells with usable thickness              1824
                     cell-years in the Option B design            117329
                 counties (clusters) with cohort cells                32
              dry county-years, all counties 2016-2024                97
        dry county-years in counties with cohort cells                80
                       cohort cells with mean A < 30 m              1001
                       cohort cells with mean A > 50 m              8574
       projected reliability diag(G)/diag(S), Option B          0.360926
                smallest eigenvalue of S - G, Option B    2858140.672165
       projected reliability diag(G)/diag(S), Option A           0.47361
                smallest eigenvalue of S - G, Option A  462205138.116503
       projected 95% half-width, Option B (median, mm)          7.790551
projected 95% half-width, Option B (10th-90th pct, mm)        5.29-11.86
       projected 95% half-width, Option A (median, mm)          6.501322
projected 95% half-width, Option A (10th-90th pct, mm)         4.86-9.17

Error model: water table rho {"c": 3.01764289148106e-12, "range_km": 0.10000000040540032}, base rho {"c": 0.9999999999999999, "range_km": 7.62164196318322}.
Kansas calibration: observed SE 2.55 mm; simulated without county term 1.92 mm; with it 2.59 mm.

Projected reliability at or below 0.9.

## Thickness by county (cohort, usable cells)

 county      name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
  31001     Adams    968   22.9      57.7  110.1         21       653   385     319    264             True
  31003  Antelope   1133   33.6     119.3  160.8          0      1128     5      53   1075            False
  31007    Banner      5   10.3      37.6  111.1          2         1     4       0      1            False
  31013 Box Butte     79   59.8      91.7  114.9          0        79     0      12     67            False
  31023    Butler    347   18.8      63.7   94.3         26       242   114     106    127             True
  31033  Cheyenne     78    0.9      36.0  107.2         32        20    59      12      7            False
  31037    Colfax     94    9.8      22.0   69.8         76         6    90       4      0            False
  31039    Cuming     19   17.3      33.4   43.8          8         0    19       0      0            False
  31045     Dawes      5   41.2      57.1   61.3          0         4     1       4      0            False
  31053     Dodge    224    2.6      21.8   58.4        171         2   222       2      0            False
  31059  Fillmore    840   19.0      59.8  126.3         23       555   285     310    245             True
  31069    Garden     38    0.2      31.8  110.0         18        10    28       5      5            False
  31079      Hall   1164   45.4      62.7   84.0          0      1106   127     908    129             True
  31081  Hamilton   1096   28.0      70.6  104.6          1       950   146     443    507             True
  31083    Harlan    268    0.6      31.7   53.3        121         7   267       1      0            False
  31095 Jefferson    149   24.9      45.4   68.3         11        67    83      66      0            False
  31099   Kearney    770   42.5      72.1   92.9          0       751    36     361    373            False
  31103 Keya Paha     48   27.3      60.6   76.7          1        39    10      33      5            False
  31105   Kimball     35   26.5      65.7   99.7          2        32     3      22     10            False
  31107      Knox    123   20.1      53.3   68.7          3        64    60      63      0            False
  31119   Madison    356   37.4      84.7  113.7          0       352     8      75    273            False
  31121   Merrick    724   11.0      45.7   92.6        112       268   489     198     37            False
  31125     Nance    149   27.8      43.4   79.2         10        52   118      15     16            False
  31139    Pierce    480   46.5      68.7  102.3          0       468    23     300    157            False
  31141    Platte    902    9.0      55.3   86.3        132       591   385     476     41            False
  31143      Polk    693   18.5      65.7   96.2         18       502   239     195    259             True
  31151    Saline    278   24.0      69.6  115.3         15       228    50      99    129             True
  31159    Seward    326   55.6      84.4   96.2          0       326     0      53    273            False
  31165     Sioux      2   36.6      38.6   40.7          0         0     2       0      0            False
  31167   Stanton     20    7.4      24.9   44.0         14         0    20       0      0            False
  31169    Thayer    511    1.5      32.3   74.0        176        65   454      56      1            False
  31179     Wayne     31   13.0      38.0   60.6          8         6    26       5      0            False

## Thickness validation (held-out)

 year    n  bias_m  rmse_m        holdout
 2011 2721    0.01    2.61 well locations
 2012 2951    0.00    2.65 well locations
 2013 2749    0.02    2.51 well locations
 2014 2958    0.01    2.48 well locations
 2015 3100    0.01    2.67 well locations
 2016 2659   -0.00    2.78 well locations
 2017 2936    0.02    2.89 well locations
 2018 2888    0.02    2.61 well locations
 2019 2645    0.01    2.75 well locations
 2020 2815    0.01    2.64 well locations
 2021 2682    0.02    2.89 well locations
 2022 2653    0.01    2.58 well locations
 2023 2628    0.01    3.64 well locations
 2024 2702   -0.01    3.09 well locations
 2012 2951   -0.44    1.52    whole years
 2013 2749    0.33    1.92    whole years
 2014 2958    0.18    0.92    whole years
 2015 3100   -0.00    1.71    whole years
 2016 2659   -0.11    1.79    whole years
 2017 2936    0.01    1.66    whole years
 2018 2888    0.14    2.36    whole years
 2019 2645    0.05    1.50    whole years
 2020 2815   -0.33    2.33    whole years
 2021 2682   -0.07    1.48    whole years
 2022 2653   -0.08    2.76    whole years
 2023 2628    0.08    3.04    whole years
