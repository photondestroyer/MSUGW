# Task 2 recovery simulation: results (exploratory; Nov27 plan)

Plan: `pilot/recovery_plan.md`, committed in 3322973 before any draw; code and seed amendment in 8ef96d6.
Run 2026-11-29 to 2026-11-30: 4 samples x 4 error cases x 500 paired draws (800 blocks), 8 workers.
Checks passed: exact recovery with no baseline, noise or error (all models, scenarios, samples, within 1e-6 mm);
combined-scenario coefficients and standard errors equal direct fits on the first 5 draws of every case.

## Files

| File | Contents |
|---|---|
| `performance.csv` | per sample x model x version x error case x (C, P): draws, valid, failed, bias (+ MC SE), RMSE, coverage (+ MC SE, and as share of all draws), detection (+ MC SE, all draws), null rejection any sign / negative (target 0), effect ratio (target not 0) |
| `brackets.csv` | models c and d, P = 0: 80% detection bracket for every run, `calibrated` pass/fail by the strict rule, the null rejection and its band, minimum coverage, all-draw detection at each C |
| `diagnostics.csv` | per sample x error case, 5/50/95% over draws: negative measured thickness cells, remaining thickness variation, smallest eigenvalue of S - G and diag(G)/diag(S) |
| per-draw parts | `H:/MSU_GWB/pilot_out/_main/nov27_task2/parts/` |

## Main findings (read with the conditions below)

1. **Model c is biased in this design, even without thickness error.** Bias at C = 0: Kansas 2011-15 -1.6 mm,
   Kansas 2016-24 -1.0, SW Nebraska -4.9, Texas -2.7. In Nebraska its null rejection is 28%. The baseline keeps
   the data's group-specific county-by-year effects (it is model d's fit), which model c cannot absorb and which
   are correlated with thickness. The observed Nebraska c contrast (-4.8 mm) equals this built-in bias.
2. **Model d is unbiased in every sample** (|bias| <= 0.2 mm at C = 0 without error), as expected when the
   baseline has its structure.
3. **Thickness error attenuates the uncorrected estimates strongly.** At share 0.5 and C = -10 mm: Kansas a and d
   about +3.5 mm (35% attenuation), Nebraska +1.5 to +1.8, Texas about +9 (90%). Coverage of the uncorrected
   intervals collapses with error (0.13-0.56 in Kansas and Texas).
4. **The correction works in Kansas and Nebraska** (bias within about 0.5 mm, coverage 0.93-0.95 for a and d)
   **and fails in Texas** (RMSE 50-200 mm; 10-45 of 500 fits fail at shares 0.5-1.0), matching the plan's
   section 7 rule of uncorrected-only for Texas. Uncorrected Texas cannot detect even -30 mm (detection 0.08-0.25
   with error).
5. **Calibration, model d corrected (P = 0):** pass in Kansas 2011-15 (all four cases; bracket 5-10 mm), Kansas
   2016-24 (all four; 5-10 mm without error, 10-20 mm with error), SW Nebraska at shares 0.25 and 0.5 (10-20 mm;
   fail without error and at share 1.0, null rejection 7.0% and 8.6% just above the band); Texas fails everywhere
   (> 30 mm). Model c fails in almost every run (14 of 16 corrected).
6. Nebraska's single-group models a and b over-reject (null 13% and 17%; coverage 0.87 and 0.83): 13 county
   clusters are too few for these cluster-robust intervals.

## Conditions

- The baseline is model d without its thickness terms, so model d's structure is the assumed truth. Model c's
  bias is "what c gives if group-specific county-by-year differences are real", not a proof that they are.
- T (estimated uncapped thickness) is an assumed reference, not the true thickness.
- Kansas: 1,100-1,700 cells get negative measured thickness at shares 0.25-1.0 (kept as drawn, plan section 5).
- Brackets marked fail stay in the table and are not to be quoted as detection limits.
