# Analysis plan: aquifer thickness and the drought response of irrigated ET (round 2)

Draft of 2026-11-23, following `Next stpes.docx`. Items marked **DECIDE BEFORE COMMIT** are open; everything else is
fixed by committing this file.

## 1. Status and rules

- **This file must be committed before any ET of Texas, Nebraska or Kansas 2011-2015 is read, plotted or
  tabulated.** After the commit, any departure is recorded below (section 10) with its date and reason. No setting
  is ever changed to improve a result.
- **Departure already on record.** The Texas and Nebraska OpenET v2.1 exports (Drive folders `..._TX_rep`,
  `..._NE_rep`, first files 2026-11-19 06:12) and the SMAP file (2026-11-19) were made **before** this plan, so the
  rule "the commit must be older than every file that holds ET of those samples" is not met. Until this commit, these
  files were only copied and checked automatically by the export notebooks; no ET value was opened, plotted or
  tabulated. Whoever commits this file confirms that.
- **Kansas 2016-2024 is exploratory**: its result was seen on 2026-11-17 and again in round 2 (stages 1 and 2 in
  `pilot/results/complete_round_2026_11/`). It is reported, never pooled.
- Every estimate is given with units, 95% interval, years, ET product, and the number of cells, counties and dry
  county-years behind it. Results tables (CSV), code, logs and the data dictionary are kept in the repository.

## 2. Samples

| Sample | Years | ET | Cohort labels | SMAP | Role |
|---|---|---|---|---|---|
| Texas High Plains (49 counties) | 2016-2024 | OpenET v2.1 | irrigated >= 4 of 2011-2015 | yes | confirmatory |
| SW Nebraska (13 counties) | 2016-2024 | OpenET v2.1 | irrigated >= 4 of 2011-2015 | yes | confirmatory |
| Kansas 2011-2015 | 2011-2015 | OpenET v2.0 | irrigated >= 4 of 2006-2010 | no | confirmatory if the version check passes (section 8) |
| Kansas 2016-2024 | 2016-2024 | OpenET v2.1 | irrigated >= 4 of 2011-2015 | yes | exploratory |

Cells, cohort, rainfed cells, crop history and exclusions follow the Kansas rules (decision log D01-D29) with the
inputs of each region (`Next stpes.docx`, table): Texas cells from the Texas land-survey polygons, quartered only
where sections are regular one-mile squares, otherwise an 805 m grid (recorded); Nebraska PLSS quarter sections.
Rainfed cells: cropland in every baseline year, at most 2% irrigated in every baseline year in both maps (D07).

## 3. Measures

- **Outcome A (cohort):** July + August ET (mm, summed; both months valid), OpenET ensemble, mean over the cell's
  pixels irrigated in >= 4 of the baseline years (LANID; the nearest LANID pixel to each OpenET pixel centre); missing
  unless >= 80% of those pixels are valid (D34).
- **Outcome W (whole cell):** July + August ensemble ET over the whole cell, same validity rule. The only outcome
  defined identically for irrigated and rainfed cells.
- **Drought D:** seasonal deficit of the county and year: May-September gridMET grass reference ET minus
  precipitation (D01), county-area weighted.
- **Thickness Abar:** the cell's mean pre-season saturated thickness over the sample years, capped at 70 m; same
  kriging and validation as Kansas (wells held out by location and by year); cells farther than 8 km from a measured
  well left out; no gap filling. Base and its error: USGS base of aquifer with a second surface (Texas: TWDB;
  Nebraska: UNL-CSD); if none is usable, said so and the error taken from the held-out validation only.
- **Pumping limit in force:** cell inside the limit's boundary in a year on or after its start (Kansas: LEMAs, D36;
  Texas: groundwater conservation district rules; Nebraska: NRD allocations; each with its order or rule and dates).

## 4. Primary test: **Option B (irrigated minus rainfed)**, chosen by the user on 2026-11-23

Option A (the cohort-only test of `Next stpes.docx`) is reported as a secondary test (section 6).

**Option A, as in `Next stpes.docx` (cohort only; secondary).** Cohort cell-years; outcome A. Model: cell effects, county-by-year
effects; Abar x D; root-zone storage x D; baseline corn years x D; pumping limit, alone and x D; errors clustered by
county. Contrast: beta[Abar x D] x (20 - 70) x 200 = July-August ET of a field over 20 m minus one over 70 m, per
200 mm of additional seasonal deficit. Expected sign negative.

**Option B, irrigated minus rainfed (THE PRIMARY TEST).** Why: in Kansas the rainfed placebo gave -4.2 mm
(-10.5 to +2.2) against -5.7 mm for the cohort, so thin-aquifer areas may respond more to drought for reasons that do
not involve groundwater (soils, crop mix, local climate). Only the difference between irrigated and rainfed fields
isolates the part that can come from the aquifer. Cohort and rainfed cell-years in one model; outcome W for both (the
same measurement). Model: cell effects and county-by-year effects; Abar x D and Abar x D x Irr; root-zone storage x D
and x D x Irr; corn years x D and x D x Irr; pumping limit and pumping limit x D, each also x Irr; county clusters.
Irr = 1 for cohort cells. Contrast: beta[Abar x D x Irr] x (20 - 70) x 200 = how much more a 20 m irrigated field
loses than a 70 m one per 200 mm of deficit, beyond the same difference among rainfed fields. Expected sign negative.

The claim "aquifer thickness changes the drought response of irrigated ET" rests on Option B. Its departure from
`Next stpes.docx` (which names the cohort-only test as primary) is recorded in section 10.

## 5. Estimation and inference (all tests)

- Uncorrected estimate = the test. Corrected for thickness error = the size: per-cell errors drawn once, spatially
  correlated (the region's own correlograms of held-out water-table errors and of the two base surfaces), reported
  only when the smallest eigenvalue of S - G is positive, with diag(G)/diag(S). Versions with the base-error share at
  0.25 and 1.0.
- Standard errors clustered by county; t with G - 1 df below 50 counties; both the current small-sample factor and
  the fixest/xtreg one (absorbed effects nested in clusters).
- **Evidence:** a 95% interval of the uncorrected contrast that excludes zero, with the expected (negative) sign.
- Leave one county out and one year out; the yearly thin-to-thick gap against that year's deficit; each county's
  thickness range and cells under 30 m and over 50 m.

## 6. Secondary tests (labelled as such)

Peak-month ET; whole-cell ET (outcome W, cohort only); each of the six ET models; the mean of the four thermal models
(eeMETRIC, geeSEBAL, SSEBop, DisALEXI); the soil-moisture contrast where SMAP exists (S of the peak month in place of
D; contrast (20 - 70) x (S 10th percentile - median)); thickness without the cap; the rainfed cells alone (placebo,
no effect expected); the test without pumping-limit cells (sample lost reported); and whichever of A or B is not
primary.

## 7. Support sheet, before any ET is read (per sample)

Cells, counties and dry county-years; each county's thickness range and its cells under 30 m and over 50 m; the
thickness validation; the projected half-width of the primary contrast from Check 2.6 with a county-level noise term
added so that it reproduces the Kansas interval; and the **projected reliability of the thickness terms**
(diag(G)/diag(S); 0.82 in Kansas round 2). A sample whose projected reliability exceeds 0.9 is reported with the
uncorrected test only.

## 8. Pooling

Each sample reported alone, whatever it shows. Pooled result: the inverse-variance (fixed-effect) mean of the
uncorrected primary contrasts of Texas and Nebraska, with its 95% interval; heterogeneity (Q, I2) reported. Kansas
2011-2015 joins the pool only if the OpenET version check agrees: v2.0 and v2.1 extracted for 2016 and 2022 over the
Kansas cohort; **agreement = the v2.1 minus v2.0 difference in July-August ET has no trend with thickness (slope
95% interval including zero) and a mean within 10% (DECIDE BEFORE COMMIT: these two thresholds).** v2.0 and v2.1 are
never in one model. Kansas 2016-2024 is never pooled.

## 9. Order of work

1. Commit this plan (its hash is recorded in the decision log).
2. Build each sample's cells, thickness and support sheet (section 7) without reading ET.
3. Run each sample once; then the pooled result; then the secondary tests.

## 10. Departures after the commit

| Date | What | Why |
|---|---|---|
| 2026-11-23 (before the commit) | Primary test is Option B (irrigated minus rainfed, whole-cell ET) instead of the cohort-only test of `Next stpes.docx`, which becomes secondary | The Kansas rainfed placebo (-4.2 mm, -10.5 to +2.2) was close to the cohort result (-5.7 mm): only the irrigated-minus-rainfed difference separates the aquifer from place. Decided from Kansas, before any ET of the confirmatory samples was read |
| 2026-11-23 (after the commit) | Nebraska second base surface: Haacker (2016) for all 13 counties, in place of UNL-CSD / USGS SIM 3310 | SIM 3310 (Hobza et al. 2014) maps only airborne-survey strips of the Platte valleys; of the 13 counties only Keith and Lincoln (Twin Platte NRD) fall in its area. Using one surface across Nebraska avoids a seam in the base error inside the region. Decided before any Nebraska ET was read |
| 2026-11-23 (after the commit) | Texas cohort: cells irrigated (LANID) in >= 4 of 2011-2015, any crop; the Kansas test "corn in >= 2 of 2013-2015" is dropped in Texas only (Nebraska and Kansas keep it). Baseline corn years x D stays in every model; results are also reported by crop class (secondary) | Built from the cell labels only, no ET read: of 18,666 Texas in-aquifer cells irrigated >= 4 of 2011-2015 only 3,411 also grew corn (rotation 6,022, cotton 4,817, corn 3,411, wheat 2,335). The corn test kept 2,737 cohort cells, almost all in the northern Panhandle, and left the cotton counties of the Southern High Plains, where the aquifer is thinner, with 0-2 cells each. In Kansas the test holds water demand similar across fields; in Texas it would instead decide which part of the aquifer is studied |
| 2026-11-23 (after the commit) | D09 surface-water flag in Texas from TCEQ (Water Rights Viewer): water-right points of a diversion type (not reservoirs, discharge or release points, not wells) whose right lists agriculture among its uses (Water Use table, 2009-2024), within 1.6 km of the cell centre. Nebraska: DWEE surface-water points of diversion, once on disk | WIMAS covers Kansas only. TCEQ has no separate irrigation use (it is "agriculture") and its use table starts in 2009, not 1990; "agriculture listed" is the counterpart of WIMAS "ACRES > 0" (an authorised irrigation right) |
| 2026-11-24 (after the commit) | Poor-thickness SE limit for Texas and Nebraska = the region's thin cut / 1.96 (Nebraska 36.4 m, Texas 5.4 m), in place of D25's 15 m (decisions_rep.yaml R09; Kansas unchanged). Consequence: no Texas cohort cell has a usable thickness, so the Texas thickness test is not run; Texas is reported as "thickness not resolvable at the available precision" with its support numbers, and the pooled result of section 8 is Nebraska alone (with Kansas 2011-2015 if the version check passes) | D25's own reason for 15 m is a 95% interval no wider than the thin third (Kansas: 28.6 m / 1.96); the same reason is applied per region. Computed on thickness only, before any ET of either region was read: Texas thirds are cut at 10.6 and 28.0 m against a typical SE of A of 15.7 m, so its thin and thick fields cannot be told apart |
| 2026-11-24 (after the commit) | The row above is WITHDRAWN, the same day and before any ET was read: D25's 15 m is kept in both regions (decisions_rep.yaml R09); Texas stays in the analysis and in the pool of section 8 | The limit belongs to the test, whose contrast is fixed at 20 vs 70 m in every region. The thirds-scaled rule judged whether a single field can be placed in its third, which the test does not need (Abar is continuous); on the spread of capped Abar the error share is 0.31-0.60 in Texas and 0.40-1.10 in Nebraska, so Texas is not the less informative sample. Each region's signal is judged by its projected reliability (section 7) |
| 2026-11-24 (after the commit) | Texas aquifer base = TWDB HPAS v2 GAM (Ogallala layer, 2020 head minus saturated thickness), with the USGS base as the second surface for the error (decisions_rep.yaml R08); Nebraska unchanged | 12.9% of Texas cohort cell-years had the kriged water table below the USGS base; 84% of those are positive on the TWDB base, so the 1998 USGS surface looks too high in the Southern High Plains. TWDB HPAS (2025) is the more recent, locally built surface, as KGS is in Kansas. The base SE is unchanged (spread between the two surfaces). Thickness only, no ET read |
| 2026-11-24 (after the commit) | Texas and Nebraska water table by external-drift kriging (decisions_rep.yaml R12): wte = S + regression kriging of (wte - S), S = TWDB HPAS 2020 head (Texas) / Haacker 2016 (Nebraska); one SE scale per region from held-out wells independent of S. Nebraska D09 from NHD canals (R05); Kansas 2011-2015 sample built (R11) | Chosen on held-out well error only, before any ET: on wells new after S and > 1 km from older wells, RMSE 16.1 vs 17.8 m and median error 5.6 vs 7.3 m in Texas, median 1.5 vs 4.7 m in Nebraska. Change kriging was not better and was not adopted. The state points of diversion for Nebraska could not be reached |
| 2026-11-25 (AFTER the results were read) | Completed Option B model: deficit x Irr added to the section 4 term list (primary_b.py, REP_DXIRR=1; outputs in primary_B_dxirr/ and secondary_B_dxirr/). Every Option B-form test (primary, corrections, leave-one-out, pool, bootstrap, ET models, thermal mean, peak month, uncapped, without limit cells, Texas crop classes) is re-run with it; cohort-only and rainfed-only tests are unchanged. The registered results stay on file and are reported beside the completed ones | The registered list has Abar x D x Irr but omits its lower-order term D x Irr, which county-by-year effects cannot absorb (irrigated and rainfed cells share each county-year), so the target coefficient carried the general irrigated-rainfed difference in drought response. Found by a specification check after the results (primary_B/spec_check); decided by the analyst on 2026-11-25. Not blind: labelled as a departure made after the results |
| 2026-11-25 (AFTER the results were read) | Nebraska water levels from UNL-CSD added as a sensitivity (rep_thickness.py, REP_NECSD=1): January-April NECSD levels from the merged well file (WLDB.zip, 2026-10-07), not repeats of an earlier source, not Fall; NWIS duplicates within 50 m dropped. Thickness rebuilt (thickness_cell_year_necsd.parquet); Option A, registered and completed Option B re-run (primary_B_necsd/, primary_B_dxirr_necsd/, secondary_B[_dxirr]_necsd/, option_A_pool_necsd/). The error correction keeps the registered Nebraska correlograms. Registered and completed results unchanged on file | Next stpes.docx (task 13) names UNL-CSD levels for Nebraska; the registered run used NWIS only, because the D22 status rule ("Static") and the USGS-number well ids dropped every NECSD record. Decided by the analyst on 2026-11-25. Not blind |
| 2026-11-25 (AFTER the results were read) | Kansas 2016-2024 (the pilot years) run under Option B, registered and completed (ks_2016_2024.py builds the sample from the frozen pilot cells, Check 2.4 thickness, D01 deficit and D36 LEMAs; rep_et.py kansas_2016_2024 extracts whole-cell OpenET v2.1; primary_b.py REP_SAMPLES=kansas_2016_2024; outputs primary_B[_dxirr]_kansas_2016_2024/) | Exploratory, as section 2 fixes for this sample: its ET was seen in the pilot; reported alone, never pooled. Requested by the analyst on 2026-11-25 for comparison with the confirmatory samples |
| 2026-11-25 (AFTER the results were read; before this check was run) | Kansas pumping check (phase3/wimas_models.py; outputs stage2/wimas/models/). (a) Task 11 of `Next stpes.docx` as written: WIMAS clean unit-years 2011-2023 (no flag), unit and county-by-year effects, Abar (cell mean 2011-2023, capped 70 m) x D, LEMA (D36) alone and x D, county clusters, t(G-1); contrast beta x (20 - 70) x 200 mm in each outcome's units; outcomes acres share, withdrawal (acre-feet), applied depth (mm); all units and corn units. Units whose cell is not in the pilot cell table (no LEMA location) are left out and counted. (b) ADDED: the same model on the clear-link units in cohort cells, 2016-2023, with applied depth and with July-August ET (ensemble, baseline-irrigated pixels) as outcomes on the identical unit-years. (c) ADDED, after Ott et al. (2024): applied depth against Net ET = June-August ET (irrigated pixels) minus June-August county gridMET precipitation on the same units, pooled OLS (slope, R2) and with unit and year effects. (d) Task 11's dry-minus-normal change in applied depth beside the change in July-August ET, by thickness class (< 30, 30-50, >= 50 m); dry = D20 over the 2011-2023 county-years. Uncorrected only (no thickness-error correction). The hand check of 50 units (requests/wimas_hand_check_50.csv) that task 11 puts first is NOT done: its place-of-use, crop and map columns are still blank (place of use and crop come from KDA-DWR; requests/WIMAS_data_request.md) | Requested by the analyst on 2026-11-25. Tests whether the thickness effect seen in ET also appears in reported pumping on the same fields. Kansas is exploratory; the result is reported alone and joins no pool. Running the panel before the hand check departs from task 11's order |
| 2026-11-25 (AFTER the results were read; before these were run) | Task 11 hand check, on a fresh random draw: 50 units drawn at random (numpy default_rng, D28 seed 20261114) from the WIMAS units with at least one clean unit-year and a thickness (wimas_check50.py; requests/wimas_check50_random.csv). The earlier 'varied' sheet (requests/wimas_hand_check_50.csv) stays on file unused. Checked per unit from the data on disk: points of diversion and their cell, whether every point lies in the unit's cell, whether the point sits on land mapped irrigated (LANID 2011-2020, AIM-HPA to its last year, within 30 m), reported acres against the cell's mapped irrigated area, and reported depth. Place of use and reported crop are not on disk and are left blank. A contact sheet of the 50 is saved for review by eye | Requested by the analyst on 2026-11-25 ('randomly pick 50'). A random draw replaces the varied selection so the check estimates the panel's error rate. Rules fixed here, before the check is run |
| 2026-11-25 (AFTER the results were read; before this was run) | Task 12 as written in `Next stpes.docx` (wimas_task12.py): of the WIMAS units reporting irrigated acres (> 0) in at least one of 2011-2013, the share still reporting acres in at least one of 2021-2023, by thickness class (< 30, 30-50, >= 50 m; cell mean 2011-2023, capped 70 m), with a 95% interval clustered by county; beside it, for the clear-link units' cells, the share of cells irrigated in 2011-2013 that the maps still show irrigated at the end of each map's record (LANID 2018-2020; AIM-HPA last three years), same classes. Descriptive; exploratory | Requested by the analyst on 2026-11-25 |
| 2026-11-25 (AFTER the results were read; before this was run) | Soil-moisture contrast, Texas and Nebraska (registered secondary test, section 6; sm_contrast.py): Option B form with S of the county-year's peak month (rep_monthly county_month_S, supported months only) in place of D in every drought term; registered and completed (S x Irr added, REP_DXIRR=1) versions; contrast beta x (20 - 70) x (S 10th percentile - median), percentiles over the sample's county-years with valid peak-month S; uncorrected; rows without valid S left out and counted | Registered in section 6 but not run (S had not been joined to the cell-years); run now on the analyst's request of 2026-11-25. Its definition is as registered |
| 2026-11-25 (AFTER the results were read; before these were run) | Pilot monthly models P1 and T1 for Kansas 2011-2015 (rep_monthly.py, region kansas_2011_2015): OpenET v2.0 May and September extracted as June-August were (rep_et.py, REP_ET_MONTHS=5,9); weather, peak month and masks as for Texas and Nebraska with years 2011-2015; no SMAP, so C1 and J1 are not run and the S masks are empty; main_models.estimate and timing unchanged, thickness error corrected per cell | Next steps listed these as not run; requested by the analyst on 2026-11-25. Exploratory, as the pilot's models are in every replication sample |
| 2026-11-25 (AFTER the results were read; before this was run) | Like-for-like Ott check, Kansas (ott_check.py): clear-link WIMAS units in cohort cells, clean unit-years 2016-2023; ET = May-September ensemble ET over baseline-irrigated pixels (rep_et kansas_2016_2024 with May and September added, REP_ET_MONTHS=5,9), all five months valid; effective rain Pe per month by the simplified USDA-SCS rule (FAO CROPWAT): Pe = P(125 - 0.2P)/125 for P < 250 mm, else 125 + 0.1P, on county gridMET monthly rain, summed May-September (rule chosen by the analyst on 2026-11-25); Net ET = ET - Pe; Ott's rule: unit-years with applied depth below 0.7 or above 1.5 times Net ET removed (share removed reported). Fits of applied depth on Net ET (OLS with intercept), all unit-years and after the rule: slope, intercept, R2, county-clustered intervals; implied efficiency = mean Net ET / mean applied depth | Requested by the analyst on 2026-11-25, to compare like for like with Ott et al. (2024). Exploratory |
| 2026-11-25 (AFTER the results were read; before this was run) | Extensive-margin model, Kansas (extensive_drought.py). (a) LANID: cells irrigated (share >= D04) in each of 2011-2013; outcome = irrigated in year t (x 100, percentage points), 2014-2020. (b) WIMAS: units reporting acres > 0 in each of 2011-2013; outcome = acres > 0 in year t, 2014-2023. Both: cell (unit) effects and county-by-year effects; Abar x D_t (Abar = cell mean thickness 2011-2023, Check 2.4, poor cell-years out, capped 70 m; D_t = May-September deficit, D01), LEMA (D36) alone and x D_t; county clusters, t(G-1); contrast beta x (20 - 70) x 200 mm in percentage points. Secondary: D of the previous year in place of D_t. Uncorrected | Task 12 found thin-aquifer fields retire more; this asks whether drought speeds it. Requested by the analyst on 2026-11-25. Exploratory |
| 2026-11-25 (AFTER the results were read; before this was run) | Demand-tracking slope by thickness (demand_tracking.py), after Zhang et al. (2026), in Kansas 2011-2015, SW Nebraska, Texas High Plains and Kansas 2016-2024 (exploratory): per cohort and rainfed cell, slope of the deseasonalised May-September monthly whole-cell ensemble ET anomaly (cell x calendar-month mean removed) on the county gridMET reference-ET anomaly (county x calendar-month mean removed), cells with >= 20 valid months. Across cells: slope on Abar, Irr and Abar x Irr with county effects, county clusters; contrast (20 - 70) x beta[Abar x Irr] (how much less a 20 m irrigated field's ET follows demand than a 70 m one's, beyond rainfed); also mean slope by thickness class and role. Uncorrected | Requested by the analyst on 2026-11-25. Exploratory in every sample (not a registered test) |
| 2026-11-25 (AFTER the results were read; before this was run) | WIMAS task 11 models corrected for thickness error (wimas_models.py, REP_CORRECT=1): per-cell errors drawn with the Stage 1 Kansas correlograms (KGS base-error share 0.5, D28 seed, 50 draws) as stage2_primary; G from stage1.gram on each model's design; corrected contrast reported only when the smallest eigenvalue of S - G is positive, with diag(G)/diag(S). Same outcomes and samples as the uncorrected run, which stays on file | Requested by the analyst on 2026-11-25 |
| 2026-11-25 (AFTER the results were read; before this was run) | Year-to-year gap, all four samples (yearly_gap.py; Next stpes.docx task 7 carried to the replication samples): outcome W (July-August whole-cell ensemble ET) as cell anomalies (each cell's mean removed); thickness thirds cut on cohort uncapped thickness (tertiles; amended after the first run, whose capped-Abar cut points tied at 70 m in Nebraska and left no thick third), same cuts for rainfed cells. Per year: (i) cohort thin minus thick (Stage 1 form, no fixed effects, county clusters); (ii) beyond rainfed: anomaly on thin x Irr, thin and Irr with county effects, county clusters, the thin x Irr coefficient. Across years: OLS of each yearly gap on the year's mean seasonal deficit (counties with cohort cells), slope per 200 mm with a t(years - 2) interval. Figure 17 | Requested by the analyst on 2026-11-25. Exploratory |
| 2026-11-25 (AFTER the results were read; before this was run) | Contribution of factors, linear and non-linear (factor_importance.py), all four samples, cohort cells: outcome = each cell's drought sensitivity, the within-cell OLS slope of July-August whole-cell ensemble ET on the county seasonal deficit (mm per 100 mm; cells with >= 4 valid years). Factors: thickness (uncapped Abar), depth to water (land surface minus mean water table), root-zone storage, corn years, irrigated years (baseline), irrigated fraction of the cell (baseline-irrigated pixels / all pixels), the county's mean seasonal deficit, share of years under a pumping limit, and the county's mean rainfed sensitivity (the place effect). Linear: OLS on standardised factors, county-clustered intervals, and the LMG (Shapley) split of R2 over the factors. Non-linear: gradient boosting (scikit-learn HistGradientBoostingRegressor, default settings, random_state = D28 seed), out-of-fold R2 with 5 county-grouped folds, permutation importance on the held-out folds (drop in R2, 5 repeats), and the partial dependence of sensitivity on thickness | Requested by the analyst on 2026-11-25 (after Lamb et al. 2021). Exploratory, descriptive: importance is association, not cause |
| 2026-11-25 (AFTER the results were read; before this was run) | Report on the `Next stpes.docx` primary test (cohort cells, outcome A; option_a.py), in Kansas 2011-2015, SW Nebraska, Texas High Plains and Kansas 2016-2024 (exploratory), with its secondary tests run in the same cohort-only form: peak-month ET, each of the six ET models, the thermal mean, thickness uncapped, whole-cell ET, the soil-moisture contrast (S of the peak month for D; Texas, Nebraska and Kansas 2016-2024), the test without pumping-limit cells, the rainfed placebo; leave one county and one year out; the test by month (May-September ET over baseline-irrigated pixels on the month's deficit, contrast 20 vs 70 m at the month's 90th minus 50th percentile deficit); the yearly cohort thin-minus-thick gap (Stage 1 form, thirds on uncapped thickness) and its trend on deficit; descriptive curves as the pilot summary: peak-month ET by deciles of S (Texas, Nebraska) for rainfed, thin and thick cells, a year-effects-only quadratic surface of July-August ET in deficit and thickness at 10/20/40/70/100 m (20 m added after the first draw, which left Texas with one level) within each sample's 5-95% thickness range, and the share of cohort among cohort and rainfed cells by thickness. Inverse-variance pool of the three confirmatory samples with Q and I2. Corrected (share 0.5) for the primary where S - G is positive | Requested by the analyst on 2026-11-25 for a report in the form of pilot_test_summary.docx with the Next stpes.docx primary. Uses the registered Nebraska thickness (NWIS) |
