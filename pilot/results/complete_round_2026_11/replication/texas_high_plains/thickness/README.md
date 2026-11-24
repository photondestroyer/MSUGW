# Thickness, texas_high_plains (no ET read)

Replication thickness for SW Nebraska and Texas High Plains (analysis_plan.md section 3). NO ET IS READ.

Check 2.4 (c2_4_thickness.py) with each region's inputs (decisions_rep.yaml R06-R08); D22-D26 values read from
the Kansas log, unchanged (R07):
  wells    NWIS January-April "Static" records (D22) of every state, within D23 max_km of the region's counties;
           Texas adds TWDB GWDB levels (when on disk). Aquifer code 11*/12*, or blank inside the HPA polygon
           (hp_bound2010 stands in for the Kansas-only KGS extent layer). Land surface from GLO30 (D22).
  water    R12 (method A): external-drift kriging, wte = S + regression kriging on land surface of (wte - S), S =
  table    TWDB HPAS 2020 head (Texas) / Haacker 2016 water table (Nebraska); 10-fold hold-out by well (folds fixed
           per well); ONE SE scale (95% coverage, D23) from held-out wells first measured after S's year and more
           than 1 km from older wells; whole-year hold-out (y from y-1 and y+1).
  base     Nebraska: USGS bottom (11HGHPLN), second surface Haacker AqBase. Texas: TWDB HPAS v2 GAM (Ogallala head
           minus saturated thickness, 2020), second surface USGS (R08). SE: 1.4826 x MAD of (base - second) by
           county x sqrt(D24 share).
  A        water table - base; thirds on the cohort's 2016-2024 mean A (D26); poor cell-years (D25).
Cells: cohort and rainfed cells of rep_cells.py.
Writes  H:/MSU_GWB/pilot_out/_main/replication/<region>/thickness_cell_year.parquet and, to
        pilot/results/complete_round_2026_11/replication/<region>/thickness/, validation, targets, county ranges.
Run:    PILOT_RUN_MODE=main python -m pilot.replication.rep_thickness sw_nebraska|texas_high_plains


Usable well-years 33284 (7251 wells); years kriged [2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024].
Held-out RMSE: well locations 11.31 m, whole years 7.33 m.
Base SE by county (m): median 9.6, range 4.2-23.9.
Thirds cut on 13827 cohort cells: 12.6 m and 24.1 m; SE limit (R09) 15.0 m.

                                                       target  target_value    observed
cohort cells within 8 km of a measured well, worst panel year           0.6    0.880958
      counties with >= 50 cells in both thin and thick thirds          15.0    0.000000
                            thin-to-thick difference / its SE           3.0    2.966871
             cohort cell-years with poor thickness (excluded)           NaN    0.909854
                cohort cells with a usable mean A (2016-2024)           NaN 3526.000000

            product  year     n  median_diff_m  mad_m
Haacker water table  2011 22239           0.19   3.65
Haacker water table  2012 22258          -0.03   2.90
Haacker water table  2013 22258          -0.24   3.53
Haacker water table  2014 22230           0.46   4.12
Haacker water table  2015 22215           0.08   3.15
Haacker water table  2016 22241          -0.04   3.78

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
