# Demand-tracking slope by thickness (exploratory)

Demand-tracking slope by thickness, after Zhang et al. (2026) (analysis_plan.md section 10, row of 2026-11-25).
EXPLORATORY in every sample (not a registered test).

Per cohort and rainfed cell: slope of the deseasonalised May-September monthly whole-cell ensemble ET anomaly (cell x
calendar-month mean removed) on the county gridMET grass reference-ET anomaly (county x calendar-month mean
removed); cells with >= 20 valid months. Across cells: slope on Abar x Irr, Abar and Irr with county effects, county
clusters (t, G - 1); contrast (20 - 70) x beta[Abar x Irr] = how much less (negative) a 20 m irrigated field's ET
follows demand than a 70 m one's, beyond the same difference among rainfed fields; slope units mm ET per mm ETo.
Also mean slope by thickness class (< 30, 30-50, >= 50 m) and role.
Samples: Kansas 2011-2015, SW Nebraska, Texas High Plains, Kansas 2016-2024 (Abar and roles from primary_b.design).
Writes pilot/results/complete_round_2026_11/replication/demand_tracking/{contrasts.csv,by_class.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.demand_tracking


           sample  contrast     se      lo      hi  lo_current  hi_current  mean_slope_cohort  mean_slope_rainfed  cohort_cells  rainfed_cells  counties  median_months
 kansas_2011_2015   -0.1486 0.0276 -0.2045 -0.0926     -0.2045     -0.0926             0.1395             -0.2457          8352          12618        37           25.0
      sw_nebraska   -0.1091 0.0498 -0.2177 -0.0006     -0.2178     -0.0005             0.3491             -0.3251          6716           2324        13           45.0
texas_high_plains   -0.2052 0.0538 -0.3144 -0.0960     -0.3147     -0.0957            -0.0029             -0.2064          3522           4027        36           45.0
 kansas_2016_2024   -0.0769 0.0233 -0.1242 -0.0295     -0.1242     -0.0295             0.2880             -0.1403          7583          12576        37           45.0

           sample    role thickness_class  mean_slope  cells
 kansas_2011_2015 rainfed          < 30 m      -0.209   8494
 kansas_2011_2015 rainfed         30-50 m      -0.262   2919
 kansas_2011_2015 rainfed         >= 50 m      -0.463   1205
 kansas_2011_2015  cohort          < 30 m       0.177   2682
 kansas_2011_2015  cohort         30-50 m       0.176   2654
 kansas_2011_2015  cohort         >= 50 m       0.074   3016
      sw_nebraska rainfed          < 30 m      -0.290    892
      sw_nebraska rainfed         30-50 m      -0.345    617
      sw_nebraska rainfed         >= 50 m      -0.349    815
      sw_nebraska  cohort          < 30 m       0.242    341
      sw_nebraska  cohort         30-50 m       0.313    750
      sw_nebraska  cohort         >= 50 m       0.360   5625
texas_high_plains rainfed          < 30 m      -0.211   3529
texas_high_plains rainfed         30-50 m      -0.157    417
texas_high_plains rainfed         >= 50 m      -0.277     81
texas_high_plains  cohort          < 30 m      -0.021   3125
texas_high_plains  cohort         30-50 m       0.108    168
texas_high_plains  cohort         >= 50 m       0.158    229
 kansas_2016_2024 rainfed          < 30 m      -0.131   8683
 kansas_2016_2024 rainfed         30-50 m      -0.153   2923
 kansas_2016_2024 rainfed         >= 50 m      -0.187    970
 kansas_2016_2024  cohort          < 30 m       0.275   2647
 kansas_2016_2024  cohort         30-50 m       0.315   2402
 kansas_2016_2024  cohort         >= 50 m       0.276   2534
