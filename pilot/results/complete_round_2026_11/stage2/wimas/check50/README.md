# Task 11 check: 50 random WIMAS units

Task 11 check of 50 WIMAS units, drawn at random (analysis_plan.md section 10, row of 2026-11-25). Run after the
panel (wimas_panel.py) and the models (wimas_models.py); EXPLORATORY (Kansas).

Draw: 50 units at random (numpy default_rng, D28 seed) from the units with at least one clean unit-year and a
thickness (stage2/wimas/models/panel_unit_year.parquet).
Per unit, from the data on disk (place of use and reported crop are not on disk; those columns stay blank):
  points          its points of diversion (right-point graph of wimas_panel.units), their cells (Task 0.2 cells)
  one_cell        every point inside the unit's cell (wimas_panel's clear link)
  on_irrigated    share of LANID years 2011-2020 in which at least one point has an irrigated pixel within 30 m
                  (the 3 x 3 pixels around it)
  mapped acres    LANID irrigated share x cell area, summed over the cells holding its points, mean 2011-2015 (ac);
                  AIM-HPA the same, 2011-2015
  reported acres  mean of ACRES over 2011-2015 years with acres > 0; ratio = reported / LANID mapped
  depth           median applied depth of its clean unit-years (mm)
Verdict (fixed before the check was run):
  consistent              on_irrigated >= 0.5 and 0.5 <= ratio <= 1.5
  acres differ from map   on_irrigated >= 0.5, ratio outside 0.5-1.5 (place of use may extend beyond the points' cells)
  not on mapped irrigation  on_irrigated < 0.5
Also a contact sheet: LANID 2015 irrigated pixels (2 km around each unit), its cells' outlines and its points.
Writes pilot/results/complete_round_2026_11/requests/wimas_check50_random.csv and stage2/wimas/check50/.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.phase3.wimas_check50


                 verdict  units  share
              consistent     35   0.70
   acres differ from map      9   0.18
not on mapped irrigation      6   0.12

 unit  county               cell_id  thickness_m  n_points  n_cells  one_cell  points_on_irrigated_share  reported_acres_2011_15  lanid_mapped_acres  aim_mapped_acres  ratio_reported_to_lanid  median_depth_mm  clean_years                  verdict
   35 20055.0 KS060230S0320W0SN34SW        22.29         7        4     False                        1.0                  411.60              361.55            348.42                     1.14           394.73           13               consistent
  207 20055.0 KS060250S0320W0SN28SE        67.11         3        2     False                        1.0                  226.00              227.75            190.04                     0.99           451.10           13               consistent
  246 20055.0 KS060250S0310W0SN36NE        36.26         5        5     False                        1.0                  647.00              496.26            536.41                     1.30           424.76           12               consistent
 1230 20055.0 KS060230S0320W0SN06SE        21.41         1        1      True                        0.9                  134.60              113.37             97.11                     1.19           383.54           13               consistent
 1964 20069.0 KS060250S0290W0SN33NW        16.50         1        1      True                        1.0                  130.00              117.73            102.71                     1.10           375.14           13               consistent
 2304 20069.0 KS060240S0290W0SN34NE        26.29         1        1      True                        1.0                  126.00              117.79            120.20                     1.07           356.84           13               consistent
 2412 20081.0 KS060270S0330W0SN10NE        44.21         2        1      True                        1.0                  157.00              116.94            110.71                     1.34           524.26           13               consistent
 2923 20081.0 KS060300S0320W0SN35NE        44.91         1        1      True                        0.2                  320.00               86.55             58.80                     3.70           295.05           13 not on mapped irrigation
 3268 20155.0 KS060240S0040W0SN07NE        70.00         2        1      True                        1.0                  125.00              121.96            130.28                     1.02           373.08           13               consistent
 3899 20155.0 KS060220S0060W0SN31NW        18.55         1        1      True                        0.0                     NaN               91.24            103.76                      NaN           400.20            4 not on mapped irrigation
 4010 20155.0 KS060240S0040W0SN32SE        29.59         2        2     False                        1.0                  124.20              240.57            255.02                     0.52           315.43           13               consistent
 5535 20173.0 KS060260S0020W0SN12NE        48.47         1        1      True                        0.8                  125.00               97.45             89.53                     1.28           134.11           11               consistent
 5885 20093.0 KS060240S0350W0SN30NW        70.00         1        1      True                        1.0                  120.80              121.18            120.07                     1.00           597.41           13               consistent
 6182 20093.0 KS060250S0360W0SN07SE        29.77         2        2     False                        0.6                   25.00              112.23            114.45                     0.22           154.98            3    acres differ from map
 6806 20203.0 KS060160S0380W0SN19NW         5.59         1        1      True                        0.6                   40.00               38.40             34.98                     1.04           228.60           13               consistent
 7458 20171.0 KS060170S0320W0SN08SW        17.52         1        1      True                        0.1                  147.20              124.03            125.68                     1.19           384.63           13 not on mapped irrigation
 8002 20145.0 KS060220S0200W0SN01SE         2.38         1        1      True                        1.0                   94.60              103.08            108.06                     0.92           146.62           13               consistent
 8065 20145.0 KS060230S0160W0SN02SE        21.21         2        1      True                        0.8                   42.00               57.22             52.77                     0.73           103.11           12               consistent
 8600 20145.0 KS060220S0160W0SN23SW        31.75         2        1      True                        1.0                  150.00              112.06            101.86                     1.34           299.12           13               consistent
 8761 20175.0 KS060320S0340W0SN25NE        57.13         4        3     False                        1.0                  390.00              261.67            249.10                     1.49           542.30           13               consistent
 9029 20175.0 KS060320S0310W0SN24SE        58.31         3        2     False                        1.0                  260.00              244.40            244.10                     1.06           529.88           13               consistent
 9225 20175.0 KS060340S0340W0SN35NE        70.00         1        1      True                        0.0                  191.60              117.87            117.42                     1.63           609.60           13 not on mapped irrigation
10163 20057.0 KS060270S0230W0SN33SE        25.34         2        2     False                        0.0                  208.60               16.07             62.67                    12.98           644.31           12 not on mapped irrigation
10497 20047.0 KS060260S0170W0SN08NW        45.66         1        1      True                        1.0                  130.00              123.92            111.57                     1.05           298.04           13               consistent
10976 20047.0 KS060240S0170W0SN01SW        25.91         1        1      True                        0.9                  130.00              126.60            116.88                     1.03           218.45           12               consistent
11241 20067.0 KS060280S0360W0SN12NW        21.19         2        1      True                        0.9                  298.40               77.34             72.18                     3.86           457.20           13    acres differ from map
11331 20067.0 KS060290S0380W0SN01SW        62.56         2        1      True                        0.8                  117.00               68.63             66.72                     1.70           375.14           11    acres differ from map
11715 20119.0 KS060320S0270W0SN02NE        26.78         4        1      True                        1.0                  312.00              118.17            105.84                     2.64           358.99           13    acres differ from map
13075 20185.0 KS060210S0120W0SN05SE        51.15         2        1      True                        0.8                  130.00              123.41            119.29                     1.05           370.45           13               consistent
13233 20009.0 KS060180S0140W0SN31NE        18.18         1        1      True                        0.2                   48.00               11.04             23.44                     4.35           314.80            1 not on mapped irrigation
13639 20193.0 KS060060S0360W0SN15NW        30.02         2        2     False                        0.7                  240.00              201.43            204.01                     1.19           217.17           13               consistent
14422 20181.0 KS060080S0370W0SN07SE        27.61         2        2     False                        0.9                  315.00              233.97            231.49                     1.35           388.98           13               consistent
14533 20181.0 KS060080S0410W0SN07NW        22.80         1        1      True                        0.5                  170.00               61.04             51.27                     2.78           261.90           11    acres differ from map
14570 20181.0 KS060080S0370W0SN28SE        28.24         2        2     False                        0.6                  221.00              207.74            203.90                     1.06           430.88           13               consistent
14996 20181.0 KS060100S0420W0SN13NE        22.10         1        1      True                        0.7                  196.25               55.28             76.89                     3.55           222.18           12    acres differ from map
15152 20151.0 KS060260S0130W0SN20SE        35.27         1        1      True                        0.9                  130.00              121.45            121.87                     1.07           376.51           13               consistent
15257 20151.0 KS060270S0150W0SN29SW        44.40         1        1      True                        0.9                  130.00              123.22            107.17                     1.06           397.80           13               consistent
15370 20151.0 KS060270S0140W0SN30SE        49.08         1        1      True                        1.0                  135.00              125.17            120.05                     1.08           313.51           13               consistent
15406 20151.0 KS060290S0120W0SN17SE        33.92         1        1      True                        1.0                   95.40              105.77            106.57                     0.90           355.64           13               consistent
16290 20179.0 KS060080S0300W0SN03NW        17.82         1        1      True                        1.0                   54.00              134.08            131.96                     0.40           279.40            8    acres differ from map
16912 20079.0 KS060220S0030W0SN04NW        49.01         2        1     False                        1.0                  150.20              118.27            125.93                     1.27           229.62           13               consistent
17030 20079.0 KS060240S0030W0SN30NE        68.02         1        1      True                        0.9                  135.00              120.59            125.34                     1.12           228.04           13               consistent
18011 20023.0 KS060050S0370W0SN21NW        53.11         1        1      True                        1.0                  120.00              123.89            124.70                     0.97           482.60           13               consistent
18152 20023.0 KS060050S0400W0SN21NE        23.11         1        1      True                        0.9                  120.00              103.44            112.63                     1.16           444.50           13               consistent
18883 20159.0 KS060210S0090W0SN31NW        47.85         1        1      True                        0.8                  130.00               79.33             81.04                     1.64           342.31           13    acres differ from map
18963 20159.0 KS060210S0090W0SN08NW        15.57         5        1      True                        1.0                  115.00              113.11            113.27                     1.02           354.26           13               consistent
19465 20097.0 KS060270S0160W0SN21NW        27.13         1        1      True                        0.9                  130.00              114.33            100.11                     1.14           368.70           13               consistent
19478 20097.0 KS060270S0160W0SN27SW        33.12         1        1      True                        1.0                  130.00              114.91            115.33                     1.13           439.22           13               consistent
19665 20097.0 KS060270S0190W0SN29SE        31.75         1        1      True                        1.0                   99.00               90.22             91.66                     1.10           424.87           13               consistent
20016 20071.0 KS060160S0390W0SN17SE        11.51         6        3     False                        0.9                  553.80              214.22            229.23                     2.59           179.51           13    acres differ from map
