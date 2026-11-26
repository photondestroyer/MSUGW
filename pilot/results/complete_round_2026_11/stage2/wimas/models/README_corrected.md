# WIMAS task 11 models corrected for thickness error (plan section 10, 2026-11-25)

Per-cell errors from the Stage 1 Kansas correlograms (KGS share 0.5, D28 seed, 50 draws), as stage2_primary; corrected only when S - G is positive definite.

               test                  sample      outcome                        version  contrast       lo     hi  diagG_over_S  min_eig_S_minus_G      n  units
        (a) task 11               all units  acres_share                    uncorrected     0.001   -0.001  0.003           NaN                NaN 177593  14560
        (a) task 11               all units  acres_share corrected (spatial, share 0.5)     0.003   -0.004  0.011         0.702             55.188 177593  14560
        (a) task 11               all units           af                    uncorrected    -4.924   -8.611 -1.237           NaN                NaN 177593  14560
        (a) task 11               all units           af corrected (spatial, share 0.5)   -16.561  -28.963 -4.160         0.702             55.188 177593  14560
        (a) task 11               all units     depth_mm                    uncorrected    -2.709   -8.335  2.918           NaN                NaN 177593  14560
        (a) task 11               all units     depth_mm corrected (spatial, share 0.5)    -9.111  -28.035  9.814         0.702             55.188 177593  14560
        (a) task 11              corn units  acres_share                    uncorrected    -0.001   -0.004  0.003           NaN                NaN  72520   5654
        (a) task 11              corn units  acres_share corrected (spatial, share 0.5)    -0.003   -0.020  0.013         0.812             13.865  72520   5654
        (a) task 11              corn units           af                    uncorrected    -1.789   -8.283  4.704           NaN                NaN  72520   5654
        (a) task 11              corn units           af corrected (spatial, share 0.5)    -9.522  -44.078 25.034         0.812             13.865  72520   5654
        (a) task 11              corn units     depth_mm                    uncorrected    -0.818   -6.720  5.084           NaN                NaN  72520   5654
        (a) task 11              corn units     depth_mm corrected (spatial, share 0.5)    -4.353  -35.762 27.056         0.812             13.865  72520   5654
(b) same unit-years clear-link cohort units     depth_mm                    uncorrected    -5.352  -16.510  5.806           NaN                NaN  30380   3935
(b) same unit-years clear-link cohort units     depth_mm corrected (spatial, share 0.5)   -35.006 -107.988 37.975         0.845              3.432  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm                    uncorrected    -5.480  -10.139 -0.820           NaN                NaN  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm corrected (spatial, share 0.5)   -35.840  -66.314 -5.366         0.845              3.432  30380   3935
