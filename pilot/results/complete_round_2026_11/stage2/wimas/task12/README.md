# Task 12: still irrigating, by thickness class (Kansas, exploratory)

Task 12 of Next stpes.docx (analysis_plan.md section 10, row of 2026-11-25): irrigated area from reported acres,
by thickness class, beside the irrigation maps. EXPLORATORY (Kansas); descriptive.

WIMAS (wimas_panel.py, every unit-year, flags not applied: the question is whether acres are reported at all):
  active   reported acres > 0 in at least one of 2011-2013
  still    of the active units, reported acres > 0 in at least one of 2021-2023
Maps, for the cells of the clear-link units (Task 0.2 cell shares; irrigated cell-year = share >= D04):
  LANID    irrigated in at least one of 2011-2013, still in at least one of 2018-2020 (its last three years)
  AIM-HPA  irrigated in at least one of 2011-2013, still in at least one of 2015-2017 (its last three years)
Thickness classes: < 30, 30-50, >= 50 m (cell mean 2011-2023, capped 70 m). Shares with 95% intervals clustered by
county (t, G - 1 df); thin minus thick difference with county effects (within-county comparison), county clusters.
Writes pilot/results/complete_round_2026_11/stage2/wimas/task12/{shares.csv,differences.csv,README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.wimas_task12


## Shares still irrigating

                                              source thickness_class  share    lo    hi     n  counties
WIMAS reported acres, all units (2011-13 -> 2021-23)          < 30 m  0.923 0.894 0.951  6757        37
WIMAS reported acres, all units (2011-13 -> 2021-23)         30-50 m  0.963 0.940 0.985  4170        34
WIMAS reported acres, all units (2011-13 -> 2021-23)         >= 50 m  0.973 0.957 0.989  3323        28
WIMAS reported acres, all units (2011-13 -> 2021-23)             all  0.946 0.928 0.964 14250        37
              WIMAS reported acres, clear-link units          < 30 m  0.924 0.894 0.955  5122        37
              WIMAS reported acres, clear-link units         30-50 m  0.963 0.938 0.988  3309        33
              WIMAS reported acres, clear-link units         >= 50 m  0.972 0.956 0.989  2375        27
              WIMAS reported acres, clear-link units             all  0.947 0.926 0.967 10806        37
    LANID map, clear-link cells (2011-13 -> 2018-20)          < 30 m  0.913 0.889 0.937  3634        37
    LANID map, clear-link cells (2011-13 -> 2018-20)         30-50 m  0.965 0.952 0.978  2851        32
    LANID map, clear-link cells (2011-13 -> 2018-20)         >= 50 m  0.976 0.967 0.985  2089        26
    LANID map, clear-link cells (2011-13 -> 2018-20)             all  0.946 0.931 0.960  8574        37
  AIM-HPA map, clear-link cells (2011-13 -> 2015-17)          < 30 m  0.941 0.920 0.962  3656        37
  AIM-HPA map, clear-link cells (2011-13 -> 2015-17)         30-50 m  0.978 0.968 0.989  2764        33
  AIM-HPA map, clear-link cells (2011-13 -> 2015-17)         >= 50 m  0.986 0.980 0.992  2048        26
  AIM-HPA map, clear-link cells (2011-13 -> 2015-17)             all  0.964 0.952 0.976  8468        37

## Thin (< 30 m) minus thick (>= 50 m), within county

                                              source  difference     lo     hi  lo_current  hi_current     n  counties
WIMAS reported acres, all units (2011-13 -> 2021-23)      -0.066 -0.098 -0.033      -0.098      -0.033 10080        37
              WIMAS reported acres, clear-link units      -0.070 -0.115 -0.025      -0.116      -0.024  7497        37
    LANID map, clear-link cells (2011-13 -> 2018-20)      -0.049 -0.086 -0.012      -0.086      -0.011  5723        37
  AIM-HPA map, clear-link cells (2011-13 -> 2015-17)      -0.038 -0.064 -0.012      -0.064      -0.011  5704        37
