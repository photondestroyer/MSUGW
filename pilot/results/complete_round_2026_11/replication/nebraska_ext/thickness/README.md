# Thickness, nebraska_ext (no ET read)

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


Usable well-years 39087 (3903 wells); years kriged [2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024].
Held-out RMSE: well locations 2.78 m, whole years 1.99 m.
Base SE by county (m): median 9.4, range 3.0-28.9.
Thirds cut on 13753 cohort cells: 53.1 m and 72.5 m; SE limit (R09) 15.0 m.

                                                       target  target_value     observed
cohort cells within 8 km of a measured well, worst panel year           0.6     0.944957
      counties with >= 50 cells in both thin and thick thirds          15.0     7.000000
                            thin-to-thick difference / its SE           3.0     2.860997
             cohort cell-years with poor thickness (excluded)           NaN     0.178111
                cohort cells with a usable mean A (2016-2024)           NaN 11955.000000

            product  year     n  median_diff_m  mad_m
Haacker water table  2011 16231          -0.36   0.71
Haacker water table  2012 16231          -0.28   0.65
Haacker water table  2013 16231          -0.34   0.69
Haacker water table  2014 16231          -0.26   0.65
Haacker water table  2015 16231          -0.30   0.61
Haacker water table  2016 16231          -0.15   0.53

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
