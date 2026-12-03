# Support sheet, colorado_ext (no ET of this region read)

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


                                                  item            value
                    cohort cells with usable thickness             1532
                   rainfed cells with usable thickness              932
                     cell-years in the Option B design            21894
                 counties (clusters) with cohort cells                2
              dry county-years, all counties 2016-2024                8
        dry county-years in counties with cohort cells                6
                       cohort cells with mean A < 30 m              385
                       cohort cells with mean A > 50 m              676
       projected reliability diag(G)/diag(S), Option B         0.076411
                smallest eigenvalue of S - G, Option B  12895936.703796
       projected reliability diag(G)/diag(S), Option A         0.222564
                smallest eigenvalue of S - G, Option A  35060062.574541
       projected 95% half-width, Option B (median, mm)        86.204503
projected 95% half-width, Option B (10th-90th pct, mm)     22.65-213.99
       projected 95% half-width, Option A (median, mm)        48.379237
projected 95% half-width, Option A (10th-90th pct, mm)     12.52-117.65

Error model: water table rho {"c": 4.985485579190674e-16, "range_km": 0.10000000000013981}, base rho {"c": 0.9999999999999999, "range_km": 4.840765281312678}.
Kansas calibration: observed SE 2.55 mm; simulated without county term 1.92 mm; with it 2.59 mm.

Projected reliability at or below 0.9.

## Thickness by county (cohort, usable cells)

 county     name  cells  A_min  A_median  A_max  under_30m  over_50m  thin  middle  thick  has_both_thirds
   8095 Phillips    346    3.9      44.0   82.7         85       135   108     152     86             True
   8125     Yuma   1186    4.0      45.7   89.4        300       541   377     356    453             True

## Thickness validation (held-out)

 year   n  bias_m  rmse_m        holdout
 2011 758    0.09    3.25 well locations
 2012 787    0.03    3.30 well locations
 2013 794    0.01    3.24 well locations
 2014 790    0.02    3.17 well locations
 2015 779   -0.00    3.25 well locations
 2016 766   -0.01    3.46 well locations
 2017 738   -0.02    3.21 well locations
 2018 731    0.01    4.81 well locations
 2019 728    0.01    3.65 well locations
 2020 687    0.00    3.44 well locations
 2021 697    0.00    3.49 well locations
 2022 746    0.00    3.85 well locations
 2023 537   -0.01    3.75 well locations
 2024 707   -0.02    4.73 well locations
 2012 787   -0.51    2.30    whole years
 2013 794    0.66    2.40    whole years
 2014 790   -0.05    2.15    whole years
 2015 779    0.09    2.44    whole years
 2016 766   -0.12    2.74    whole years
 2017 738   -0.03    1.75    whole years
 2018 731   -0.16    4.35    whole years
 2019 728   -0.06    2.13    whole years
 2020 687   -0.09    3.26    whole years
 2021 697    0.00    3.20    whole years
 2022 746    0.11    3.49    whole years
 2023 537   -0.03    2.70    whole years
