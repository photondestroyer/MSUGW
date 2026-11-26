# Extensive-margin model, Kansas (exploratory)

Extensive-margin model, Kansas (analysis_plan.md section 10, row of 2026-11-25): does drought speed retirement
of irrigation on thin aquifer? EXPLORATORY; uncorrected.

(a) LANID: cells irrigated (share >= D04) in each of 2011-2013; outcome = irrigated in year t (x 100, pp), 2014-2020.
(b) WIMAS: units reporting acres > 0 in each of 2011-2013; outcome = acres > 0 in year t (x 100), 2014-2023.
Both: cell (unit) and county-by-year effects; Abar x D_t (Abar = cell mean thickness 2011-2023, Check 2.4, poor
cell-years out, capped 70 m; D_t = May-September deficit, D01); LEMA (D36) alone and x D_t; county clusters,
t(G-1); contrast beta x (20 - 70) x 200 mm, in percentage points. Secondary: previous-year D in place of D_t.
Writes pilot/results/complete_round_2026_11/stage2/extensive_drought/{results.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.phase3.extensive_drought


## Counts

                                               step     n
   (a) cells irrigated in each of 2011-2013 (LANID) 12038
                             (a) ... with thickness 11862
(b) WIMAS units with acres > 0 in each of 2011-2013 14283
         (b) ... with thickness and a cell location 13532

## Contrasts (percentage points, 20 m vs 70 m per 200 mm)

                                          test drought  contrast_pp  se_pp  lo_pp  hi_pp  lo_current_pp  hi_current_pp  mean_still_pp      n  units  counties     years                     version
     (a) LANID irrigated, cells active 2011-13       D       -0.214  1.392 -3.037  2.609         -3.269          2.841         89.692  83034  11862        37 2014-2020                     primary
     (a) LANID irrigated, cells active 2011-13  D_prev       -0.137  1.186 -2.541  2.268         -2.739          2.466         89.692  83034  11862        37 2014-2020 secondary (previous-year D)
(b) WIMAS acres reported, units active 2011-13       D       -0.245  0.281 -0.815  0.326         -0.847          0.358         96.354 135320  13532        37 2014-2023                     primary
(b) WIMAS acres reported, units active 2011-13  D_prev       -0.172  0.264 -0.706  0.363         -0.736          0.393         96.354 135320  13532        37 2014-2023 secondary (previous-year D)
