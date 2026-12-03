# Thickness, sw_nebraska (no ET read)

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


Usable well-years 13322 (1604 wells); years kriged [2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024].
Held-out RMSE: well locations 2.43 m, whole years 2.10 m.
Base SE by county (m): median 7.2, range 4.1-10.5.
Thirds cut on 6880 cohort cells: 66.2 m and 117.0 m; SE limit (R09) 15.0 m.

                                                       target  target_value    observed
cohort cells within 8 km of a measured well, worst panel year           0.6    0.654215
      counties with >= 50 cells in both thin and thick thirds          15.0    1.000000
                            thin-to-thick difference / its SE           3.0    7.303353
             cohort cell-years with poor thickness (excluded)           NaN    0.112016
                cohort cells with a usable mean A (2016-2024)           NaN 6763.000000

            product  year    n  median_diff_m  mad_m
Haacker water table  2011 9495          -0.22   0.89
Haacker water table  2012 9495          -0.48   0.95
Haacker water table  2013 9495          -0.49   0.91
Haacker water table  2014 9495          -0.31   0.71
Haacker water table  2015 9495          -0.39   0.69
Haacker water table  2016 9495          -0.32   0.55

county       name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
 31029      Chase   1041   28.2      64.2  113.7          3       879   583     458      0            False
 31041     Custer   1154  106.2     168.5  193.9          0      1154     0      16   1138            False
 31047     Dawson    749   83.6     126.4  165.4          0       749     0     246    503            False
 31057      Dundy    444    0.2      49.7   88.0        120       220   402      42      0            False
 31063   Frontier    184   28.5      65.9  125.5          1       132    92      83      9            False
 31065     Furnas     52    0.5      22.9   53.1         41         3    52       0      0            False
 31073     Gosper    311   13.8      95.2  155.1         22       254   102     141     68             True
 31085      Hayes    314   16.8      71.1  123.9          8       222   144     163      7            False
 31087  Hitchcock     56    3.0      21.0   41.9         48         0    56       0      0            False
 31101      Keith    507   19.7      55.7  155.3         13       314   400     104      3            False
 31111    Lincoln   1048   71.7     115.6  174.8          0      1048     0     540    508            False
 31135    Perkins    834   15.9      70.6  105.8         21       685   347     487      0            False
 31145 Red Willow     69    5.0      18.2   32.3         66         0    69       0      0            False
