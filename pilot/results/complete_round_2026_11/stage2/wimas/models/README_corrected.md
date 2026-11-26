# WIMAS task 11 models corrected for thickness error (plan section 10, 2026-11-25)

Per-cell errors from the Stage 1 Kansas correlograms (KGS share 0.5, D28 seed, 50 draws), as stage2_primary; corrected only when S - G is positive definite.

               test                  sample      outcome                            version  contrast       lo      hi  diagG_over_S  min_eig_S_minus_G      n  units
        (a) task 11               all units  acres_share                        uncorrected     0.001   -0.001   0.003           NaN                NaN 177593  14560
        (a) task 11               all units  acres_share     corrected (spatial, share 0.5)     0.003   -0.004   0.010         0.702       5.518800e+01 177593  14560
        (a) task 11               all units  acres_share    corrected (spatial, share 0.25)     0.002   -0.002   0.006         0.502       5.527100e+01 177593  14560
        (a) task 11               all units  acres_share     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.092      -1.194596e+11 177593  14560
        (a) task 11               all units  acres_share corrected (independent, share 0.5)     0.004   -0.005   0.012         0.746       5.515200e+01 177593  14560
        (a) task 11               all units           af                        uncorrected    -4.924   -8.451  -1.396           NaN                NaN 177593  14560
        (a) task 11               all units           af     corrected (spatial, share 0.5)   -16.561  -28.426  -4.696         0.702       5.518800e+01 177593  14560
        (a) task 11               all units           af    corrected (spatial, share 0.25)    -9.893  -16.980  -2.805         0.502       5.527100e+01 177593  14560
        (a) task 11               all units           af     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.092      -1.194596e+11 177593  14560
        (a) task 11               all units           af corrected (independent, share 0.5)   -19.482  -33.440  -5.525         0.746       5.515200e+01 177593  14560
        (a) task 11               all units     depth_mm                        uncorrected    -2.709   -8.091   2.674           NaN                NaN 177593  14560
        (a) task 11               all units     depth_mm     corrected (spatial, share 0.5)    -9.111  -27.216   8.995         0.702       5.518800e+01 177593  14560
        (a) task 11               all units     depth_mm    corrected (spatial, share 0.25)    -5.442  -16.257   5.373         0.502       5.527100e+01 177593  14560
        (a) task 11               all units     depth_mm     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.092      -1.194596e+11 177593  14560
        (a) task 11               all units     depth_mm corrected (independent, share 0.5)   -10.717  -32.016  10.581         0.746       5.515200e+01 177593  14560
        (a) task 11              corn units  acres_share                        uncorrected    -0.001   -0.004   0.002           NaN                NaN  72520   5654
        (a) task 11              corn units  acres_share     corrected (spatial, share 0.5)    -0.003   -0.020   0.013         0.812       1.386500e+01  72520   5654
        (a) task 11              corn units  acres_share    corrected (spatial, share 0.25)    -0.002   -0.009   0.006         0.589       1.386900e+01  72520   5654
        (a) task 11              corn units  acres_share     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.234      -1.052186e+11  72520   5654
        (a) task 11              corn units  acres_share corrected (independent, share 0.5)    -0.005   -0.027   0.017         0.862       1.386300e+01  72520   5654
        (a) task 11              corn units           af                        uncorrected    -1.789   -8.002   4.423           NaN                NaN  72520   5654
        (a) task 11              corn units           af     corrected (spatial, share 0.5)    -9.522  -42.584  23.540         0.812       1.386500e+01  72520   5654
        (a) task 11              corn units           af    corrected (spatial, share 0.25)    -4.359  -19.495  10.777         0.589       1.386900e+01  72520   5654
        (a) task 11              corn units           af     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.234      -1.052186e+11  72520   5654
        (a) task 11              corn units           af corrected (independent, share 0.5)   -12.963  -57.971  32.045         0.862       1.386300e+01  72520   5654
        (a) task 11              corn units     depth_mm                        uncorrected    -0.818   -6.465   4.829           NaN                NaN  72520   5654
        (a) task 11              corn units     depth_mm     corrected (spatial, share 0.5)    -4.353  -34.404  25.698         0.812       1.386500e+01  72520   5654
        (a) task 11              corn units     depth_mm    corrected (spatial, share 0.25)    -1.993  -15.750  11.765         0.589       1.386900e+01  72520   5654
        (a) task 11              corn units     depth_mm     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.234      -1.052186e+11  72520   5654
        (a) task 11              corn units     depth_mm corrected (independent, share 0.5)    -5.926  -46.835  34.984         0.862       1.386300e+01  72520   5654
(b) same unit-years clear-link cohort units     depth_mm                        uncorrected    -5.352  -15.705   5.000           NaN                NaN  30380   3935
(b) same unit-years clear-link cohort units     depth_mm     corrected (spatial, share 0.5)   -35.006 -102.717  32.705         0.845       3.432000e+00  30380   3935
(b) same unit-years clear-link cohort units     depth_mm    corrected (spatial, share 0.25)   -14.128  -41.455  13.199         0.620       3.457000e+00  30380   3935
(b) same unit-years clear-link cohort units     depth_mm     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.272      -2.485658e+10  30380   3935
(b) same unit-years clear-link cohort units     depth_mm corrected (independent, share 0.5)   -54.719 -160.560  51.122         0.900       3.409000e+00  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm                        uncorrected    -5.480   -9.802  -1.157           NaN                NaN  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm     corrected (spatial, share 0.5)   -35.840  -64.113  -7.567         0.845       3.432000e+00  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm    corrected (spatial, share 0.25)   -14.464  -25.875  -3.054         0.620       3.457000e+00  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm     corrected (spatial, share 1.0)       NaN      NaN     NaN         1.272      -2.485658e+10  30380   3935
(b) same unit-years clear-link cohort units et_julaug_mm corrected (independent, share 0.5)   -56.022 -100.216 -11.827         0.900       3.409000e+00  30380   3935
