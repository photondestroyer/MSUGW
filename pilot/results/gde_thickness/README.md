# GDE ET over thick and thin aquifer (exploratory)

Do groundwater-dependent ecosystems over a thicker aquifer use more water, and hold it better in dry months, than
those over a thinner aquifer at the same depth to water? Whole High Plains aquifer. EXPLORATORY (analysis_plan.md
section 10, row of 2026-11-29).

Grid and static layers: the gde_buffer 1 km grid (SSEBop) and its static.npz (natural share, LANID irrigated share,
GDE map share, well depth). Added here (thk.npz):
  thk_m     saturated thickness, Haacker water table 2015 minus aquifer base (250 m, area-averaged)
  hres_m    HRES-WTD depth to water (long-term mean; area-averaged), for depth bins of the map definition
GDE pixels (natural >= 0.9, irrigated <= 0.01), two definitions reported side by side:
  wells     a well in the pixel with median depth <= 5 m (independent of satellite data); bins 0-2, 2-5 m (wells)
  map       GDE map share >= 0.5 (partly circular: built from satellite signals); bins 0-2, 2-5, 5-10 m (HRES)
ET products:
  ecostress ECO_L3T_JET v002 ETdaily (mm/day), overpasses July 2018 - August 2020, April-October; the nearest 0.01
            degree cell to each grid pixel (shortcut: nearest, not area-weighted)
  ssebop    MODIS SSEBop v5 monthly sums (mm/month), April-October, 2018-2020 (same window) and 2003-2021
  openet    30 m natural pixels within 500 m of shallow wells (natural_spell panels), all four pilot samples
Per pixel: relative ET = ET minus the mean of all natural, unirrigated pixels of its 0.25 degree block on the same
overpass or month (removes weather and date). Level = mean relative ET; dry response = mean relative ET in dry
months minus other months (dry: block monthly gridMET deficit z > 0.5 against 2003-2021).
Thickness effect: OLS of the pixel outcome on thickness (per 100 m) and depth, 1 degree block effects, errors
clustered by 1 degree block (t, G - 1 below 50); and outcome means by thickness third.
Writes pilot/results/gde_thickness/{effects.csv,thirds.csv,openet.csv,README.md}; caches in
pilot_out/_main/replication/gde_thickness/.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.gde_thickness   (requires gde_buffer static.npz)


## Effects

```
definition depth_bin          product  outcome     unit  mean_thk_m  mean_outcome  slope_per_100m    se      lo      hi  pixels  blocks  blocks_with_thk_spread
     wells     0-2 m        ecostress    level   mm/day  129.304001         0.023           0.033 0.012   0.008   0.059     137      18                      13
     wells     0-2 m        ecostress dry_resp   mm/day  129.304001         0.010          -0.008 0.021  -0.053   0.037     137      18                      13
     wells     0-2 m ssebop_2018_2020    level mm/month  129.751999         9.739           2.613 2.884  -3.472   8.698     140      18                      13
     wells     0-2 m ssebop_2018_2020 dry_resp mm/month  129.751999         0.175           0.694 0.853  -1.105   2.494     140      18                      13
     wells     0-2 m ssebop_2003_2021    level mm/month  129.751999         8.704           3.683 3.341  -3.365  10.732     140      18                      13
     wells     0-2 m ssebop_2003_2021 dry_resp mm/month  129.751999         0.943           0.940 1.129  -1.442   3.321     140      18                      13
     wells     2-5 m        ecostress    level   mm/day  125.206001         0.048          -0.037 0.023  -0.085   0.010     115      26                      15
     wells     2-5 m        ecostress dry_resp   mm/day  125.206001         0.018          -0.002 0.018  -0.039   0.035     115      26                      15
     wells     2-5 m ssebop_2018_2020    level mm/month  125.206001         4.775          -6.260 1.606  -9.569  -2.952     115      26                      15
     wells     2-5 m ssebop_2018_2020 dry_resp mm/month  125.206001         0.183          -0.192 0.618  -1.464   1.080     115      26                      15
     wells     2-5 m ssebop_2003_2021    level mm/month  125.206001         3.413          -5.599 1.547  -8.784  -2.413     115      26                      15
     wells     2-5 m ssebop_2003_2021 dry_resp mm/month  125.206001        -0.168          -0.035 0.575  -1.220   1.151     115      26                      15
       map     0-2 m        ecostress    level   mm/day   94.582001         0.061          -0.027 0.003  -0.037  -0.017     131       4                       1
       map     0-2 m        ecostress dry_resp   mm/day   94.582001         0.038          -0.180 0.001  -0.183  -0.177     131       4                       1
       map     0-2 m ssebop_2018_2020    level mm/month   93.820000        10.631         -16.757 0.701 -18.702 -14.812     136       5                       1
       map     0-2 m ssebop_2018_2020 dry_resp mm/month   93.820000         0.592          -1.295 0.287  -2.093  -0.498     136       5                       1
       map     0-2 m ssebop_2003_2021    level mm/month   93.820000         8.830         -16.275 0.617 -17.987 -14.562     136       5                       1
       map     0-2 m ssebop_2003_2021 dry_resp mm/month   93.820000         1.741          -2.516 0.121  -2.851  -2.181     136       5                       1
       map     2-5 m        ecostress    level   mm/day  120.922997         0.060          -0.007 0.013  -0.036   0.021    1165      14                       8
       map     2-5 m        ecostress dry_resp   mm/day  120.922997         0.042          -0.022 0.020  -0.064   0.021    1165      14                       8
       map     2-5 m ssebop_2018_2020    level mm/month  121.070000        10.255          -5.653 0.625  -6.994  -4.312    1208      15                       8
       map     2-5 m ssebop_2018_2020 dry_resp mm/month  121.070000         2.600          -1.595 0.746  -3.194   0.004    1208      15                       8
       map     2-5 m ssebop_2003_2021    level mm/month  121.070000         8.644          -6.743 1.100  -9.102  -4.384    1208      15                       8
       map     2-5 m ssebop_2003_2021 dry_resp mm/month  121.070000         1.597          -1.498 0.472  -2.510  -0.486    1208      15                       8
       map    5-10 m        ecostress    level   mm/day  144.306000        -0.003          -0.015 0.004  -0.023  -0.007    2417      23                      17
       map    5-10 m        ecostress dry_resp   mm/day  144.306000         0.004           0.005 0.002   0.000   0.010    2417      23                      17
       map    5-10 m ssebop_2018_2020    level mm/month  144.438995         1.044          -2.290 0.552  -3.433  -1.147    2457      24                      17
       map    5-10 m ssebop_2018_2020 dry_resp mm/month  144.438995         1.094          -1.525 0.547  -2.657  -0.392    2457      24                      17
       map    5-10 m ssebop_2003_2021    level mm/month  144.438995         0.833          -1.853 0.509  -2.907  -0.800    2457      24                      17
       map    5-10 m ssebop_2003_2021 dry_resp mm/month  144.438995         0.719          -0.515 0.260  -1.053   0.023    2457      24                      17
```

## Thirds

```
definition depth_bin          product  outcome     unit third  thk_from_m   thk_to_m  pixels  mean_outcome  mean_depth_m
     wells     0-2 m        ecostress    level   mm/day  thin    4.556000 112.775002      46        -0.005         1.260
     wells     0-2 m        ecostress    level   mm/day   mid  114.035004 154.802002      45         0.029         1.098
     wells     0-2 m        ecostress    level   mm/day thick  157.167999 302.072998      46         0.046         1.039
     wells     0-2 m        ecostress dry_resp   mm/day  thin    4.556000 112.775002      46         0.040         1.260
     wells     0-2 m        ecostress dry_resp   mm/day   mid  114.035004 154.802002      45        -0.003         1.098
     wells     0-2 m        ecostress dry_resp   mm/day thick  157.167999 302.072998      46        -0.008         1.039
     wells     0-2 m ssebop_2018_2020    level mm/month  thin    4.556000 112.775002      47         8.830         1.246
     wells     0-2 m ssebop_2018_2020    level mm/month   mid  114.035004 154.802002      46         7.692         1.101
     wells     0-2 m ssebop_2018_2020    level mm/month thick  157.167999 302.072998      47        12.651         1.038
     wells     0-2 m ssebop_2018_2020 dry_resp mm/month  thin    4.556000 112.775002      47         0.429         1.246
     wells     0-2 m ssebop_2018_2020 dry_resp mm/month   mid  114.035004 154.802002      46         0.933         1.101
     wells     0-2 m ssebop_2018_2020 dry_resp mm/month thick  157.167999 302.072998      47        -0.821         1.038
     wells     0-2 m ssebop_2003_2021    level mm/month  thin    4.556000 112.775002      47         7.450         1.246
     wells     0-2 m ssebop_2003_2021    level mm/month   mid  114.035004 154.802002      46         6.831         1.101
     wells     0-2 m ssebop_2003_2021    level mm/month thick  157.167999 302.072998      47        11.791         1.038
     wells     0-2 m ssebop_2003_2021 dry_resp mm/month  thin    4.556000 112.775002      47         1.117         1.246
     wells     0-2 m ssebop_2003_2021 dry_resp mm/month   mid  114.035004 154.802002      46         0.927         1.101
     wells     0-2 m ssebop_2003_2021 dry_resp mm/month thick  157.167999 302.072998      47         0.784         1.038
     wells     2-5 m        ecostress    level   mm/day  thin    2.287000  71.970001      39         0.071         3.284
     wells     2-5 m        ecostress    level   mm/day   mid   74.358002 168.697998      37         0.021         3.205
     wells     2-5 m        ecostress    level   mm/day thick  170.401001 288.127991      39         0.052         3.161
     wells     2-5 m        ecostress dry_resp   mm/day  thin    2.287000  71.970001      39         0.022         3.284
     wells     2-5 m        ecostress dry_resp   mm/day   mid   74.358002 168.697998      37         0.006         3.205
     wells     2-5 m        ecostress dry_resp   mm/day thick  170.401001 288.127991      39         0.026         3.161
     wells     2-5 m ssebop_2018_2020    level mm/month  thin    2.287000  71.970001      39         7.774         3.284
     wells     2-5 m ssebop_2018_2020    level mm/month   mid   74.358002 168.697998      37         2.154         3.205
     wells     2-5 m ssebop_2018_2020    level mm/month thick  170.401001 288.127991      39         4.263         3.161
     wells     2-5 m ssebop_2018_2020 dry_resp mm/month  thin    2.287000  71.970001      39         0.067         3.284
     wells     2-5 m ssebop_2018_2020 dry_resp mm/month   mid   74.358002 168.697998      37         0.604         3.205
     wells     2-5 m ssebop_2018_2020 dry_resp mm/month thick  170.401001 288.127991      39        -0.100         3.161
     wells     2-5 m ssebop_2003_2021    level mm/month  thin    2.287000  71.970001      39         6.520         3.284
     wells     2-5 m ssebop_2003_2021    level mm/month   mid   74.358002 168.697998      37         1.144         3.205
     wells     2-5 m ssebop_2003_2021    level mm/month thick  170.401001 288.127991      39         2.460         3.161
     wells     2-5 m ssebop_2003_2021 dry_resp mm/month  thin    2.287000  71.970001      39        -0.614         3.284
     wells     2-5 m ssebop_2003_2021 dry_resp mm/month   mid   74.358002 168.697998      37         0.211         3.205
     wells     2-5 m ssebop_2003_2021 dry_resp mm/month thick  170.401001 288.127991      39        -0.082         3.161
       map     0-2 m        ecostress    level   mm/day  thin   20.445999  80.820000      44         0.097         1.743
       map     0-2 m        ecostress    level   mm/day   mid   81.274002 105.250000      43         0.046         1.668
       map     0-2 m        ecostress    level   mm/day thick  105.401001 153.326004      44         0.042         1.770
       map     0-2 m        ecostress dry_resp   mm/day  thin   20.445999  80.820000      44         0.075         1.743
       map     0-2 m        ecostress dry_resp   mm/day   mid   81.274002 105.250000      43         0.043         1.668
       map     0-2 m        ecostress dry_resp   mm/day thick  105.401001 153.326004      44        -0.003         1.770
       map     0-2 m ssebop_2018_2020    level mm/month  thin   20.445999  80.134003      46        22.112         1.686
       map     0-2 m ssebop_2018_2020    level mm/month   mid   80.820000 104.306999      44         7.388         1.677
       map     0-2 m ssebop_2018_2020    level mm/month thick  105.250000 153.326004      46         2.252         1.766
       map     0-2 m ssebop_2018_2020 dry_resp mm/month  thin   20.445999  80.134003      46         1.078         1.686
       map     0-2 m ssebop_2018_2020 dry_resp mm/month   mid   80.820000 104.306999      44         0.173         1.677
       map     0-2 m ssebop_2018_2020 dry_resp mm/month thick  105.250000 153.326004      46         0.506         1.766
       map     0-2 m ssebop_2003_2021    level mm/month  thin   20.445999  80.134003      46        21.405         1.686
       map     0-2 m ssebop_2003_2021    level mm/month   mid   80.820000 104.306999      44         4.592         1.677
       map     0-2 m ssebop_2003_2021    level mm/month thick  105.250000 153.326004      46         0.309         1.766
       map     0-2 m ssebop_2003_2021 dry_resp mm/month  thin   20.445999  80.134003      46         3.229         1.686
       map     0-2 m ssebop_2003_2021 dry_resp mm/month   mid   80.820000 104.306999      44         1.150         1.677
       map     0-2 m ssebop_2003_2021 dry_resp mm/month thick  105.250000 153.326004      46         0.820         1.766
       map     2-5 m        ecostress    level   mm/day  thin    1.072000  87.497002     389         0.075         3.381
       map     2-5 m        ecostress    level   mm/day   mid   87.877998 150.850006     387         0.024         3.564
       map     2-5 m        ecostress    level   mm/day thick  150.858994 288.942993     389         0.082         4.007
       map     2-5 m        ecostress dry_resp   mm/day  thin    1.072000  87.497002     389         0.063         3.381
       map     2-5 m        ecostress dry_resp   mm/day   mid   87.877998 150.850006     387         0.016         3.564
       map     2-5 m        ecostress dry_resp   mm/day thick  150.858994 288.942993     389         0.048         4.007
       map     2-5 m ssebop_2018_2020    level mm/month  thin    1.072000  88.049004     403        14.944         3.376
       map     2-5 m ssebop_2018_2020    level mm/month   mid   88.250000 151.520996     402         3.715         3.579
       map     2-5 m ssebop_2018_2020    level mm/month thick  151.727997 288.942993     403        12.089         4.024
       map     2-5 m ssebop_2018_2020 dry_resp mm/month  thin    1.072000  88.049004     403         4.295         3.376
       map     2-5 m ssebop_2018_2020 dry_resp mm/month   mid   88.250000 151.520996     402         1.828         3.579
       map     2-5 m ssebop_2018_2020 dry_resp mm/month thick  151.727997 288.942993     403         1.676         4.024
       map     2-5 m ssebop_2003_2021    level mm/month  thin    1.072000  88.049004     403        14.015         3.376
       map     2-5 m ssebop_2003_2021    level mm/month   mid   88.250000 151.520996     402         2.750         3.579
       map     2-5 m ssebop_2003_2021    level mm/month thick  151.727997 288.942993     403         9.153         4.024
       map     2-5 m ssebop_2003_2021 dry_resp mm/month  thin    1.072000  88.049004     403         2.973         3.376
       map     2-5 m ssebop_2003_2021 dry_resp mm/month   mid   88.250000 151.520996     402         0.664         3.579
       map     2-5 m ssebop_2003_2021 dry_resp mm/month thick  151.727997 288.942993     403         1.153         4.024
       map    5-10 m        ecostress    level   mm/day  thin    1.008000 101.431999     806         0.021         7.640
       map    5-10 m        ecostress    level   mm/day   mid  101.560997 193.188004     805        -0.007         7.157
       map    5-10 m        ecostress    level   mm/day thick  193.231003 322.792999     806        -0.023         7.266
       map    5-10 m        ecostress dry_resp   mm/day  thin    1.008000 101.431999     806         0.023         7.640
       map    5-10 m        ecostress dry_resp   mm/day   mid  101.560997 193.188004     805        -0.018         7.157
       map    5-10 m        ecostress dry_resp   mm/day thick  193.231003 322.792999     806         0.008         7.266
       map    5-10 m ssebop_2018_2020    level mm/month  thin    1.008000 101.199997     819         5.609         7.635
       map    5-10 m ssebop_2018_2020    level mm/month   mid  101.431999 193.619003     819        -1.114         7.158
       map    5-10 m ssebop_2018_2020    level mm/month thick  193.651001 322.792999     819        -1.365         7.285
       map    5-10 m ssebop_2018_2020 dry_resp mm/month  thin    1.008000 101.199997     819         1.836         7.635
       map    5-10 m ssebop_2018_2020 dry_resp mm/month   mid  101.431999 193.619003     819         1.252         7.158
       map    5-10 m ssebop_2018_2020 dry_resp mm/month thick  193.651001 322.792999     819         0.193         7.285
       map    5-10 m ssebop_2003_2021    level mm/month  thin    1.008000 101.199997     819         4.717         7.635
       map    5-10 m ssebop_2003_2021    level mm/month   mid  101.431999 193.619003     819        -0.830         7.158
       map    5-10 m ssebop_2003_2021    level mm/month thick  193.651001 322.792999     819        -1.389         7.285
       map    5-10 m ssebop_2003_2021 dry_resp mm/month  thin    1.008000 101.199997     819         1.106         7.635
       map    5-10 m ssebop_2003_2021 dry_resp mm/month   mid  101.431999 193.619003     819         0.312         7.158
       map    5-10 m ssebop_2003_2021 dry_resp mm/month thick  193.651001 322.792999     819         0.739         7.285
```

## OpenET 30 m check

```
           sample  outcome     unit  wells  counties  mean_thk_m  slope_per_100m     se      lo     hi                  note
 kansas_2011_2015    level mm/month     80       6.0      41.275           0.365  9.696 -24.559 25.290                   NaN
 kansas_2011_2015 dry_resp mm/month     80       6.0      41.275         -10.111  1.248 -13.320 -6.903                   NaN
 kansas_2016_2024    level      NaN     30       NaN         NaN             NaN    NaN     NaN    NaN fewer than 3 counties
 kansas_2016_2024 dry_resp      NaN     30       NaN         NaN             NaN    NaN     NaN    NaN fewer than 3 counties
      sw_nebraska    level mm/month    292      11.0      81.806          -0.692  4.845 -11.488 10.104                   NaN
      sw_nebraska dry_resp mm/month    292      11.0      81.806          -0.411  3.591  -8.412  7.589                   NaN
texas_high_plains    level mm/month     26       6.0      22.770          -7.474 15.023 -46.092 31.145                   NaN
texas_high_plains dry_resp mm/month     26       6.0      22.770           7.288  7.705 -12.519 27.094                   NaN
```
