# Contribution of factors to drought sensitivity (exploratory)

Contribution of factors to the drought sensitivity of irrigated ET, linear and non-linear (analysis_plan.md
section 10, row of 2026-11-25; after Lamb et al. 2021). EXPLORATORY and descriptive: importance is association.

Outcome per cohort cell: drought sensitivity = within-cell OLS slope of July-August whole-cell ensemble ET on the
county seasonal deficit, mm per 100 mm (cells with >= 4 valid years).
Factors: thickness (uncapped), depth to water (land surface minus mean water table), root-zone storage, corn years,
irrigated years (baseline), irrigated fraction of the cell, the county's mean seasonal deficit, share of years under a
pumping limit, and the county's mean rainfed sensitivity (the place effect). A factor constant in a sample is left out.
Linear: OLS on standardised factors (county-clustered intervals) and the LMG (Shapley) split of R2.
Non-linear: HistGradientBoostingRegressor (defaults, random_state = D28 seed); out-of-fold R2 over 5 county-grouped
folds (linear OLS on the same folds beside it); permutation importance on the held-out folds (drop in R2, 5
repeats, averaged over folds); partial dependence of sensitivity on thickness (full-data model).
Writes pilot/results/complete_round_2026_11/replication/factor_importance/{linear,nonlinear,skill,pdp}.csv, README.md.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.factor_importance


## Skill

           sample  cells  counties  mean_sensitivity  r2_linear_in_sample  r2_linear_oof  r2_boosting_oof
 kansas_2011_2015   7923        37             2.781                0.100          0.088            0.027
      sw_nebraska   5346        12             6.241                0.105          0.079            0.011
texas_high_plains   1150        17            -9.401                0.023         -0.014           -0.327
 kansas_2016_2024   7419        36             1.852                0.054          0.048           -0.006

## Linear

           sample                     factor  std_beta     lo     hi  lmg_r2  lmg_share
 kansas_2011_2015                thickness_m    -0.154 -0.723  0.414   0.004      0.041
 kansas_2011_2015           depth_to_water_m    -0.934 -1.620 -0.248   0.007      0.071
 kansas_2011_2015                    rzws_mm     0.897  0.296  1.498   0.006      0.060
 kansas_2011_2015                 corn_years     1.023  0.457  1.589   0.011      0.113
 kansas_2011_2015                  irr_years     0.907  0.541  1.273   0.012      0.117
 kansas_2011_2015         irrigated_fraction     1.362  1.020  1.704   0.013      0.131
 kansas_2011_2015     county_mean_deficit_mm    -0.458 -1.036  0.119   0.014      0.145
 kansas_2011_2015                limit_share    -0.226 -0.328 -0.123   0.000      0.002
 kansas_2011_2015 rainfed_sensitivity_county     2.018  1.306  2.730   0.032      0.322
      sw_nebraska                thickness_m     0.168 -0.522  0.858   0.009      0.083
      sw_nebraska           depth_to_water_m     0.065 -0.555  0.685   0.002      0.020
      sw_nebraska                    rzws_mm     0.418 -0.272  1.109   0.004      0.039
      sw_nebraska                 corn_years     0.133 -0.066  0.332   0.000      0.004
      sw_nebraska                  irr_years    -0.056 -0.338  0.225   0.003      0.025
      sw_nebraska         irrigated_fraction     1.996  1.405  2.586   0.052      0.500
      sw_nebraska     county_mean_deficit_mm    -0.225 -1.557  1.107   0.011      0.103
      sw_nebraska                limit_share     0.179 -0.490  0.848   0.004      0.036
      sw_nebraska rainfed_sensitivity_county     1.364  0.444  2.284   0.020      0.190
texas_high_plains                thickness_m     0.823 -0.131  1.776   0.003      0.149
texas_high_plains           depth_to_water_m    -0.478 -2.081  1.124   0.000      0.018
texas_high_plains                    rzws_mm    -0.349 -1.220  0.522   0.000      0.018
texas_high_plains                 corn_years     0.326 -0.780  1.433   0.000      0.005
texas_high_plains                  irr_years     0.391 -0.451  1.234   0.001      0.033
texas_high_plains         irrigated_fraction    -0.110 -0.788  0.567   0.000      0.003
texas_high_plains     county_mean_deficit_mm     2.919  0.890  4.948   0.007      0.300
texas_high_plains                limit_share     3.072  0.141  6.002   0.005      0.240
texas_high_plains rainfed_sensitivity_county     1.946  0.191  3.700   0.005      0.234
 kansas_2016_2024                thickness_m     1.234  0.364  2.104   0.003      0.051
 kansas_2016_2024           depth_to_water_m    -0.973 -1.810 -0.137   0.004      0.078
 kansas_2016_2024                    rzws_mm     0.476 -0.283  1.235   0.001      0.017
 kansas_2016_2024                 corn_years     0.620  0.092  1.148   0.001      0.027
 kansas_2016_2024                  irr_years     0.307 -0.227  0.840   0.001      0.022
 kansas_2016_2024         irrigated_fraction     0.660  0.279  1.040   0.001      0.025
 kansas_2016_2024     county_mean_deficit_mm    -1.293 -2.185 -0.402   0.008      0.140
 kansas_2016_2024                limit_share     1.833  1.074  2.592   0.012      0.224
 kansas_2016_2024 rainfed_sensitivity_county     2.200  1.627  2.773   0.022      0.417

## Non-linear

           sample                     factor  permutation_importance_r2
 kansas_2011_2015                thickness_m                    -0.0035
 kansas_2011_2015           depth_to_water_m                     0.0090
 kansas_2011_2015                    rzws_mm                     0.0037
 kansas_2011_2015                 corn_years                     0.0286
 kansas_2011_2015                  irr_years                    -0.0012
 kansas_2011_2015         irrigated_fraction                     0.0257
 kansas_2011_2015     county_mean_deficit_mm                     0.0036
 kansas_2011_2015                limit_share                    -0.0000
 kansas_2011_2015 rainfed_sensitivity_county                     0.0948
      sw_nebraska                thickness_m                     0.0219
      sw_nebraska           depth_to_water_m                     0.0210
      sw_nebraska                    rzws_mm                     0.0219
      sw_nebraska                 corn_years                     0.0006
      sw_nebraska                  irr_years                    -0.0023
      sw_nebraska         irrigated_fraction                     0.1136
      sw_nebraska     county_mean_deficit_mm                     0.0227
      sw_nebraska                limit_share                    -0.0023
      sw_nebraska rainfed_sensitivity_county                     0.0104
texas_high_plains                thickness_m                     0.0049
texas_high_plains           depth_to_water_m                    -0.0360
texas_high_plains                    rzws_mm                    -0.0318
texas_high_plains                 corn_years                    -0.0020
texas_high_plains                  irr_years                    -0.0171
texas_high_plains         irrigated_fraction                    -0.0209
texas_high_plains     county_mean_deficit_mm                     0.0461
texas_high_plains                limit_share                    -0.0028
texas_high_plains rainfed_sensitivity_county                    -0.0090
 kansas_2016_2024                thickness_m                     0.0203
 kansas_2016_2024           depth_to_water_m                     0.0140
 kansas_2016_2024                    rzws_mm                     0.0044
 kansas_2016_2024                 corn_years                     0.0073
 kansas_2016_2024                  irr_years                    -0.0005
 kansas_2016_2024         irrigated_fraction                    -0.0008
 kansas_2016_2024     county_mean_deficit_mm                     0.0304
 kansas_2016_2024                limit_share                     0.0107
 kansas_2016_2024 rainfed_sensitivity_county                     0.0418
