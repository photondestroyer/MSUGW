# Thickness, oklahoma_ext (no ET read)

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


Usable well-years 2079 (504 wells); years kriged [2011, 2012, 2013, 2014, 2015, 2016, 2017].
Held-out RMSE: well locations 7.29 m, whole years 5.44 m.
Base SE by county (m): median 16.3, range 10.4-25.4.
Thirds cut on 553 cohort cells: 25.8 m and 75.1 m; SE limit (R09) 15.0 m.

                                                       target  target_value  observed
cohort cells within 8 km of a measured well, worst panel year           0.6  0.880651
      counties with >= 50 cells in both thin and thick thirds          15.0  0.000000
                            thin-to-thick difference / its SE           3.0       NaN
             cohort cell-years with poor thickness (excluded)           NaN  0.961121
                cohort cells with a usable mean A (2016-2024)           NaN 22.000000

            product  year    n  median_diff_m  mad_m
Haacker water table  2011 1749          -0.72   1.34
Haacker water table  2012 1749          -0.58   1.03
Haacker water table  2013 1749          -0.55   0.84
Haacker water table  2014 1748          -0.57   0.74
Haacker water table  2015 1749          -0.74   0.80
Haacker water table  2016 1749          -0.58   0.63

county   name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
 40007 Beaver     22   50.3     106.5  125.9          0        22     0       8     14            False
