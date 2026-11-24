# Support sheet, sw_nebraska (no ET of this region read)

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
                    cohort cells with usable thickness              6736
                   rainfed cells with usable thickness              2347
                     cell-years in the Option B design             66259
                 counties (clusters) with cohort cells                13
              dry county-years, all counties 2016-2024                35
        dry county-years in counties with cohort cells                35
                       cohort cells with mean A < 30 m               341
                       cohort cells with mean A > 50 m              5639
       projected reliability diag(G)/diag(S), Option B          0.029797
                smallest eigenvalue of S - G, Option B   85821662.793303
       projected reliability diag(G)/diag(S), Option A          0.204315
                smallest eigenvalue of S - G, Option A  241969452.815254
       projected 95% half-width, Option B (median, mm)         10.101496
projected 95% half-width, Option B (10th-90th pct, mm)        6.09-18.77
       projected 95% half-width, Option A (median, mm)          9.825236
projected 95% half-width, Option A (10th-90th pct, mm)        6.15-13.61

Error model: water table rho {"c": 5.248551938929254e-13, "range_km": 0.10000000005076039}, base rho {"c": 0.9999999999999999, "range_km": 7.041944266838461}.
Kansas calibration: observed SE 2.55 mm; simulated without county term 1.92 mm; with it 2.59 mm.

Projected reliability at or below 0.9.

## Thickness by county (cohort, usable cells)

 county       name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
  31029      Chase   1041   28.3      64.4  113.8          3       882   581     460      0            False
  31041     Custer   1146  106.2     168.9  193.9          0      1146     0      21   1125            False
  31047     Dawson    729   83.6     125.9  165.4          0       729     0     245    484            False
  31057      Dundy    444    0.2      49.8   88.2        117       220   404      40      0            False
  31063   Frontier    184   28.5      65.9  125.6          1       132    94      81      9            False
  31065     Furnas     52    0.5      22.9   53.1         41         3    52       0      0            False
  31073     Gosper    311   13.9      95.2  155.1         22       254   102     141     68             True
  31085      Hayes    314   16.8      71.2  123.9          8       222   144     163      7            False
  31087  Hitchcock     57    1.2      21.0   42.0         49         0    57       0      0            False
  31101      Keith    507   19.6      55.8  156.0         13       316   399     105      3            False
  31111    Lincoln   1048   71.8     115.7  174.8          0      1048     0     536    512            False
  31135    Perkins    834   16.0      70.8  105.9         21       687   346     488      0            False
  31145 Red Willow     69    5.0      18.2   32.3         66         0    69       0      0            False

## Thickness validation (held-out)

 year    n  bias_m  rmse_m        holdout
 2011 1131   -0.00    2.20 well locations
 2012 1149   -0.01    2.23 well locations
 2013  946   -0.01    2.37 well locations
 2014 1138   -0.01    2.29 well locations
 2015 1101   -0.01    2.27 well locations
 2016 1040   -0.01    2.33 well locations
 2017  999   -0.01    2.54 well locations
 2018  921   -0.02    2.40 well locations
 2019  899   -0.02    2.47 well locations
 2020  872   -0.01    2.47 well locations
 2021  859    0.01    2.67 well locations
 2022  747   -0.02    2.09 well locations
 2023  583    0.05    3.17 well locations
 2024  938   -0.05   31.56 well locations
 2012 1149   -0.43    1.78    whole years
 2013  946    0.23    1.87    whole years
 2014 1138    0.04    1.69    whole years
 2015 1101   -0.04    1.88    whole years
 2016 1040   -0.04    1.97    whole years
 2017  999   -0.09    2.30    whole years
 2018  921    0.20    2.12    whole years
 2019  899   -0.08    2.20    whole years
 2020  872   -0.28    2.36    whole years
 2021  859   -0.01    2.31    whole years
 2022  747   -0.10    2.11    whole years
 2023  583    0.27    1.51    whole years
