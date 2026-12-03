# Thickness, colorado_ext (no ET read)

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


Usable well-years 10245 (1263 wells); years kriged [2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024].
Held-out RMSE: well locations 3.64 m, whole years 2.82 m.
Base SE by county (m): median 7.5, range 7.1-16.1.
Thirds cut on 1620 cohort cells: 34.2 m and 56.4 m; SE limit (R09) 15.0 m.

                                                       target  target_value    observed
cohort cells within 8 km of a measured well, worst panel year           0.6    0.971605
      counties with >= 50 cells in both thin and thick thirds          15.0    2.000000
                            thin-to-thick difference / its SE           3.0    3.044629
             cohort cell-years with poor thickness (excluded)           NaN    0.058642
                cohort cells with a usable mean A (2016-2024)           NaN 1532.000000

            product  year    n  median_diff_m  mad_m
Haacker water table  2011 4659          -0.45   0.76
Haacker water table  2012 4659          -0.86   0.53
Haacker water table  2013 4659          -1.13   0.74
Haacker water table  2014 4659          -1.05   0.66
Haacker water table  2015 4659          -1.20   0.85
Haacker water table  2016 4659          -0.98   0.52

county     name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
 08095 Phillips    346    3.9      44.0   82.7         85       135   108     152     86             True
 08125     Yuma   1186    4.0      45.7   89.4        300       541   377     356    453             True
