# Recovery plan (Task 2 of `06_Aquifer Thickness and Evapotranspiration_Nov27.docx`)

Drafted 2026-11-29, before any simulation. To be committed before the first simulated draw is generated.
Amendments are added as dated rows in section 9 and the affected cases are rerun in full.

## 1. Samples, rows and models

- Samples: Kansas 2011-2015 (OpenET v2.0), SW Nebraska, Texas High Plains (v2.1), Kansas 2016-2024 (v2.1,
  exploratory). Each sample is simulated on its own; no pooling of simulated results.
- Rows: the effective rows of the observed Task 1 fits (`replication/models_ad.py`): a = cohort rows, b = rainfed
  rows, c = d = the identical rows of the observed c/d fits. Actual covariates (deficit D, root-zone storage, corn
  years, pumping limit, group I) and actual missingness. The row mask stays fixed in every draw and error case.
- Models a, b, c, d exactly as in Task 1 (same controls, effects, absorbed-term rule, county clusters, fixest-type
  small-sample factor, t(G - 1)). Contrasts on the scale (20 - 70) x 200 x beta.

## 2. Reference thickness

T = each cell's estimated uncapped mean thickness A_raw (Task 1 panel), used as an assumed synthetic reference
(it is not the true thickness). T_c = min(T, 70).

## 3. Baseline

1. Fit model d without its two thickness interactions (Abar x D x I and Abar x D removed) to the observed W.
2. Baseline in draw r: y0_r = fitted + residual x s_{county, r}, where s is one Rademacher sign (+1 or -1, equal
   probability) per county per draw. Dry years are kept. No shrinkage of thickness by diag(G)/diag(S).

## 4. Planted effects

y_r(C, P) = y0_r + (C x I + P) x (70 - T_c) / 50 x D / 200, with C in {0, -5, -10, -20, -30} mm and P in {0, -5} mm
(10 scenarios). Targets (contrast scale): a = C + P; b = P; c = C; d = C.
Exactness check: with the baseline, the noise and the thickness error all set to zero, every identified target is
recovered to numerical tolerance (|error| < 1e-6 mm); a failure stops the run.

## 5. Thickness error

- Cases: none (G = 0); base-error shares 0.25, 0.5, 1.0. Error = water-table part (each cell's kriging standard
  error) plus base part (base standard error x sqrt(share / 0.5)), each spatially correlated with the sample's
  fitted correlograms (`phase3/stage1.correlated_draws`, as `primary_b.corrected`), independent between counties.
- One error per cell per draw, reused across that cell's years, added to T **before** capping:
  measured A = min(T + e, 70). Negative T + e values are counted and reported, and left as drawn.
- Fits: a, c, d uncorrected and corrected; b uncorrected. The corrected fit uses the generating share
  (G = 0 for no error) and recomputes S - G from the simulated measurements only (never from T), with the same
  50 internal error draws as the observed correction. No second attenuation adjustment.
- The same shares are applied to the observed a, c, d correction fits (Task 1 already does this).

## 6. Draws, pairing and seed

- 500 paired draws per sample x error case. Seed: numpy `default_rng([20261114, sample index, error case index])`
  (20261114 = registered decision D28). Within a draw the Rademacher signs and the thickness errors are shared by
  every model and every (C, P) scenario (paired), so model comparisons use the same generated data.
- Computation: because y is linear in (C, P), each draw x error case x model is fitted for the baseline and for the
  two planted regressors; the ten scenarios are formed by combining coefficients and residuals, and the
  cluster-robust covariance is recomputed from the combined residuals (cluster scores), never by combining
  standard errors. Verified against direct fits of all ten scenarios for the first 5 draws of every case
  (coefficients and standard errors equal to 1e-8 relative); a failure stops the run.

## 7. Performance measures (against each model's own target)

- Bias, RMSE, 95% interval coverage, with Monte Carlo standard errors.
- Detection of a negative effect: upper 95% limit below zero.
- At a zero target: any-sign rejection (nominal 5%) and negative-sign rejection (nominal 2.5%).
- Effect ratio (mean estimate / target) only for nonzero targets.
- Failed fits (S - G not positive definite, singular design, non-finite estimate) counted and reported
  separately; coverage and detection reported among valid fits and also as fractions of all draws.
- Detection brackets (c and d, P = 0): the two tested sizes C between which all-draw valid detection crosses 80%.
  The bracket is recorded for **every** sample x model x error case, with a column `calibrated` (pass / fail) and
  the two values it rests on beside it. Calibration rule (strict; chosen by the analyst on 2026-11-29, before any
  simulation): **pass** when the null any-sign rejection rate lies inside its 95% Monte Carlo band around 5%
  (5% +/- 1.96 x sqrt(0.05 x 0.95 / n_valid); about 3.1-6.9% with 500 valid draws) **and** 95% interval coverage
  is at least 92.5% at every tested C; otherwise **fail**. Brackets marked fail are kept in the tables, labelled
  "not calibrated", and are not quoted as detection limits in the text. If 80% is not reached at C = -30, the
  bracket is written "> 30 mm".
- Diagnostics per sample x error case: remaining interaction variation (within-effects standard deviation of each
  thickness column), diag(G)/diag(S) for each thickness column and the smallest eigenvalue of S - G, observed and
  simulated (median and 5-95% range over draws). These are conditional diagnostics, not bounds on the real effect.

## 8. Outputs

`pilot/results/nov27_plan/task2/`: per-draw estimates (parquet), summary tables (CSV), failures, diagnostics, the
exactness and linear-combination checks, and a README with this plan's commit hash.

## 9. Amendments

| Date | Change | Cases rerun |
|---|---|---|
| 2026-11-29 (before any draw) | Seeds made per draw so draws can run in parallel and resume: draw r of sample s, error case k uses child stream r of `SeedSequence([20261114, s, k])` (split into an error stream and a correction stream); the Rademacher signs of draw r come from child r of `SeedSequence([20261114, s, 99])`, so all four error cases of a draw share the same baseline (paired across error cases as well as across models and scenarios). | none (no draw had been run) |
