# Round 2 secondary tests, Kansas 2016-2024 (EXPLORATORY; labelled secondary)

Round 2, Stage 2: SECONDARY TESTS on Kansas 2016-2024 (Next steps.docx), labelled as such. EXPLORATORY.

Same model and contrast as the primary test (stage2_primary.estimate: cell and county-by-year effects, Abar x D,
rzws x D, corn years x D, LEMA alone and x D, county clusters; 20 m vs 70 m per 200 mm), changing one thing at a time:
  peak month        ET of the county-year's peak month (June-August, Task 1.1), baseline-irrigated pixels
  whole cell        July + August ET over the whole cell (the frozen et_cell_month), not only irrigated pixels
  each model        July + August ET of each of the six OpenET models, baseline-irrigated pixels
  thermal mean      mean of eeMETRIC, geeSEBAL, SSEBop and DisALEXI July + August ET (all four valid)
  soil moisture     peak-month ET with S of the peak month in place of D: contrast (20 - 70) x (S q10 - median)
  uncapped          the primary test with Abar not capped at 70 m
  rainfed placebo   rainfed cropland cells, whole-cell July + August ET: no effect expected
Uncorrected and corrected (spatial errors, KGS share 0.5) as in the primary test.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.stage2_secondary


| test | version | contrast_mm | lo_mm | hi_mm | n | cells | counties | diagG_over_S |
|---|---|---|---|---|---|---|---|---|
| peak month (ensemble) | uncorrected | -2.48 | -5.48 | 0.52 | 67521 | 7583 | 37 | 0.82 |
| peak month (ensemble) | corrected (spatial, share 0.5) | -14.5 | -32.1 | 3.06 | 67521 | 7583 | 37 | 0.82 |
| whole cell July+August (ensemble) | uncorrected | -5.59 | -10.2 | -0.96 | 65697 | 7583 | 37 | 0.82 |
| whole cell July+August (ensemble) | corrected (spatial, share 0.5) | -32.7 | -59.8 | -5.64 | 65697 | 7583 | 37 | 0.82 |
| thermal mean July+August | uncorrected | -5.92 | -11.5 | -0.36 | 63519 | 7478 | 37 | 0.82 |
| thermal mean July+August | corrected (spatial, share 0.5) | -35.9 | -69.7 | -2.21 | 63519 | 7478 | 37 | 0.82 |
| model disalexi July+August | uncorrected | -4.53 | -10.4 | 1.39 | 64942 | 7583 | 37 | 0.82 |
| model disalexi July+August | corrected (spatial, share 0.5) | -26.6 | -61.3 | 8.16 | 64942 | 7583 | 37 | 0.82 |
| model eemetric July+August | uncorrected | -9.73 | -17.3 | -2.11 | 64849 | 7583 | 37 | 0.82 |
| model eemetric July+August | corrected (spatial, share 0.5) | -56.7 | -101 | -12.3 | 64849 | 7583 | 37 | 0.82 |
| model geesebal July+August | uncorrected | -2.93 | -6.87 | 1.02 | 64771 | 7478 | 37 | 0.83 |
| model geesebal July+August | corrected (spatial, share 0.5) | -17.9 | -41.9 | 6.19 | 64771 | 7478 | 37 | 0.83 |
| model ptjpl July+August | uncorrected | -3.21 | -7.26 | 0.84 | 65739 | 7583 | 37 | 0.82 |
| model ptjpl July+August | corrected (spatial, share 0.5) | -18.8 | -42.5 | 4.94 | 65739 | 7583 | 37 | 0.82 |
| model sims July+August | uncorrected | -6.22 | -10.3 | -2.18 | 65648 | 7583 | 37 | 0.82 |
| model sims July+August | corrected (spatial, share 0.5) | -36.5 | -60.1 | -12.8 | 65648 | 7583 | 37 | 0.82 |
| model ssebop July+August | uncorrected | -7.8 | -14.7 | -0.9 | 65739 | 7583 | 37 | 0.82 |
| model ssebop July+August | corrected (spatial, share 0.5) | -45.7 | -86.2 | -5.27 | 65739 | 7583 | 37 | 0.82 |
| soil-moisture contrast (peak month, S) | uncorrected | -5.03 | -9.08 | -0.97 | 53633 | 7294 | 33 | 0.85 |
| soil-moisture contrast (peak month, S) | corrected (spatial, share 0.5) | -35.5 | -64.1 | -6.82 | 53633 | 7294 | 33 | 0.85 |
| uncapped thickness (primary outcome) | uncorrected | -3.55 | -6.97 | -0.13 | 67320 | 7583 | 37 | 0.42 |
| uncapped thickness (primary outcome) | corrected (spatial, share 0.5) | -6.33 | -12.4 | -0.24 | 67320 | 7583 | 37 | 0.42 |
| rainfed placebo (whole cell July+August) | uncorrected | -4.15 | -10.5 | 2.2 | 111128 | 12576 | 37 | 1.03 |
| rainfed placebo (whole cell July+August) | corrected (spatial, share 0.5) |  |  |  | 111128 | 12576 | 37 |  |

LEMA boundaries and dates as D36. Intervals leave out the differences between ET models (shown model by model) and the error in S; fixest SEs are in secondary_kansas.csv.
