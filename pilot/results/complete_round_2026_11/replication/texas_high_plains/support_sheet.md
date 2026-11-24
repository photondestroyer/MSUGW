# Support sheet, texas_high_plains (no ET of this region read)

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


                                                  item               value
                    cohort cells with usable thickness                3526
                   rainfed cells with usable thickness                4042
                     cell-years in the Option B design               26579
                 counties (clusters) with cohort cells                  29
              dry county-years, all counties 2016-2024                 132
        dry county-years in counties with cohort cells                  76
                       cohort cells with mean A < 30 m                3128
                       cohort cells with mean A > 50 m                 229
       projected reliability diag(G)/diag(S), Option B            1.371743
                smallest eigenvalue of S - G, Option B -73469947953.908783
       projected reliability diag(G)/diag(S), Option A            9.057948
                smallest eigenvalue of S - G, Option A -28702186292.810753
       projected 95% half-width, Option B (median, mm)           24.133257
projected 95% half-width, Option B (10th-90th pct, mm)         18.13-32.12
       projected 95% half-width, Option A (median, mm)            22.72734
projected 95% half-width, Option A (10th-90th pct, mm)         16.19-31.38

Error model: water table rho {"c": 2.5269317922035992e-15, "range_km": 0.10000000000036455}, base rho {"c": 0.9999999999999999, "range_km": 8.76904700571472}.
Kansas calibration: observed SE 2.55 mm; simulated without county term 1.92 mm; with it 2.59 mm.

**Projected reliability above 0.9: this sample is reported with the uncorrected test only (analysis_plan section 7).**

## Thickness by county (cohort, usable cells)

 county       name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
  48011  Armstrong      9   36.5      41.9   52.3          0         1     0       0      9            False
  48017     Bailey    105    7.5      15.5   26.8        105         0     0     105      0            False
  48033     Borden      2    1.3      10.8   20.2          2         0     1       1      0            False
  48069     Castro    613    7.9      15.9   49.5        605         0     0     605      8            False
  48079    Cochran     50    0.1      14.4   22.6         50         0    14      36      0            False
  48107     Crosby    110   12.9      21.5   51.5         86         3     0      86     24            False
  48111     Dallam      4    7.9      17.5   20.7          4         0     0       4      0            False
  48115     Dawson     87    4.4      19.7   41.7         81         0     1      80      6            False
  48117 Deaf Smith    183    0.3      21.5   49.1        161         0     1     165     17            False
  48153      Floyd     98   10.9      20.3   46.1         82         0     0      82     16            False
  48165     Gaines     99    2.5      15.1   27.1         99         0     0      99      0            False
  48189       Hale    430   10.3      16.7   47.0        427         0     0     427      3            False
  48195   Hansford    148   17.4      68.2   96.0          3       116     0       3    145            False
  48205    Hartley     50    4.4      22.1   78.2         32         9     0      32     18            False
  48219    Hockley    118    0.7      14.6   22.7        118         0    10     108      0            False
  48233 Hutchinson     16   45.4      56.4   75.1          0        11     0       0     16            False
  48279       Lamb    384    0.9      16.0   34.7        383         0    10     373      1            False
  48295   Lipscomb     65   36.2      65.6  108.1          0        54     0       0     65            False
  48303    Lubbock    158   11.4      19.2   41.8        156         0     0     156      2            False
  48305       Lynn    116    0.4      15.2   41.3        113         0     9     104      3            False
  48329    Midland      4    1.6      19.5   22.2          4         0     1       3      0            False
  48341      Moore      5   44.6      52.2   56.9          0         3     0       0      5            False
  48369     Parmer    316    8.1      15.5   63.0        300        10     0     300     16            False
  48381    Randall     10   13.0      18.8   22.1         10         0     0      10      0            False
  48421    Sherman     43   16.2      48.5   78.6          7        20     0       7     36            False
  48437    Swisher     79    0.2      15.0   21.4         79         0    12      67      0            False
  48445      Terry    131    0.0      14.9   38.1        130         0    14     116      1            False
  48483    Wheeler      3   19.0      50.0   73.7          1         2     0       1      2            False
  48501     Yoakum     90    0.2      14.4   23.6         90         0    11      79      0            False

## Thickness validation (held-out)

 year    n  bias_m  rmse_m        holdout
 2011 2348   -0.01    8.17 well locations
 2012 2482    0.01    7.97 well locations
 2013 2472   -0.01    8.10 well locations
 2014 2211   -0.02    8.73 well locations
 2015 1986   -0.07    8.32 well locations
 2016 2269    0.02   12.53 well locations
 2017 1659    0.09   12.98 well locations
 2018 2377    0.07   12.23 well locations
 2019 2344   -0.04   12.98 well locations
 2020 2443   -0.13   13.01 well locations
 2021 2794    0.04   12.74 well locations
 2022 2674    0.12   12.42 well locations
 2023 2526    0.02   13.11 well locations
 2024 2699   -0.01   11.81 well locations
 2012 2482   -0.02    6.50    whole years
 2013 2472    0.52    6.02    whole years
 2014 2211   -0.27    5.40    whole years
 2015 1986    0.53    7.00    whole years
 2016 2269   -0.05    8.60    whole years
 2017 1659   -0.08    8.17    whole years
 2018 2377   -0.13    7.97    whole years
 2019 2344    0.17    5.65    whole years
 2020 2443    0.04    7.69    whole years
 2021 2794    0.28    6.66    whole years
 2022 2674    0.08   10.42    whole years
 2023 2526    0.10    6.21    whole years
