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
