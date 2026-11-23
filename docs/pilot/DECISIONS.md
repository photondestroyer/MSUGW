# Pilot decision log

Generated from `pilot/decisions.yaml` (`python -m pilot docs`).

| ID | status | decision | value | tasks |
|---|---|---|---|---|
| D01 | fixed | Reference ET for the deficit | `{"variable": "pet", "name": "grass reference ET (gridMET ETo)"}` | 1.1, 2.5, 2.6, 2.9 |
| D02 | fixed | Study counties | `{"state_fips": "20", "min_overlap_km2": 1.0}` | counties, 0.2, 1.1 |
| D03 | fixed | Cells | `{"source": "BLM CadNSDI First Division sections", "split": "four quarters by the section's own axes", "min_ha": 55, "max_ha": 75}` | 0.2 |
| D04 | fixed | Irrigated cell-year | `{"min_share": 0.5}` | 0.2 |
| D05 | fixed | Corn cell-year | `{"min_share": 0.5, "cdl_codes": [1, 12, 13]}` | 0.2 |
| D06 | fixed | Primary irrigation map and disagreement | `{"primary": "LANID", "check": "AIM-HPA", "min_agree_years": 3, "min_map_coverage": 0.9}` | 0.2 |
| D07 | fixed | Rainfed cell | `{"max_irr_share": 0.02, "min_cropland_share": 0.5}` | 0.2 |
| D08 | fixed | Crop history and rainfed matching | `{"dominant_min_share": 0.5, "dominant_min_years": 2, "rzws_tol_mm": 25}` | 0.2, 2.5 |
| D09 | fixed | Surface-water flag | `{"radius_km": 1.6, "sources": ["S"], "irrigation_use": "any AF_USED_IRR or ACRES > 0 in 1990-2023"}` | 0.2 |
| D10 | fixed | Dry episode | `{"within": "one season", "link": "counties sharing a border", "multiyear": "report alongside"}` | 1.1, 2.1, 2.6 |
| D11 | fixed | Footprint value | `{"grid": "EASE-Grid 2.0 36 km", "min_nested_9km": 8}` | 1.2, 1.3 |
| D12 | fixed | Footprint irrigation | `{"map": "AIM-HPA", "years": [2011, 2015], "max_irr_share": 0.05, "min_label_coverage": 0.9}` | 1.2 |
| D13 | fixed | Footprint radius and its one widening | `{"radius_km": 100, "fallback_km": 150, "min_footprints": 3, "min_share_counties": 0.8}` | 1.2, 2.2 |
| D14 | fixed | Similar rainfall and soils | `{"normal_years": [1991, 2020], "rain_tol_frac": 0.2, "rzws_tol_frac": 0.3}` | 1.2 |
| D15 | fixed | Footprint weights | `{"weights": "equal"}` | 1.3 |
| D16 | fixed | SMAP overpass | `{"overpass": "am"}` | 1.3 |
| D17 | fixed | SMAP quality flag | `{"retrieval_qual_flag_bit0": 0}` | 1.3 |
| D18 | fixed | SMAP climatology | `{"years": [2015, 2024], "min_years": 5, "anomaly": "z by footprint and calendar month"}` | 1.3 |
| D19 | fixed | Valid county month of S | `{"min_supported_footprints": 2}` | 1.3, 2.1 |
| D20 | fixed | Dry conditions (blinding) | `{"season_pct": 70, "s_pct": 30, "missing_s_is_dry": true, "months": [5, 6, 7, 8, 9]}` | dry, et_cells, 2.1, 2.6 |
| D21 | fixed | ET model coverage of a cell-month | `{"min_valid_share": 0.8, "min_models": 4}` | 1.4, et_cells, 2.3 |
| D22 | fixed | Wells and water levels | `{"kgs": "winter table", "usgs_months": [1, 2, 3, 4], "usgs_status": ["Static"], "keep_code_prefixes": ["11", "12"], "blank_code": "keep inside KGS HPA extent", "land_surface": "GLO30 DEM at the well"}` | 1.5, 2.4 |
| D23 | fixed | Water-table interpolation | `{"method": "regression kriging", "drift": "land-surface elevation", "variogram": "exponential", "neighbours": 32, "max_km": 40, "per": "year", "se_coverage": 0.95}` | 2.4 |
| D24 | fixed | Aquifer base and its uncertainty | `{"base": "KGS section hpa_bedrock", "se": "1.4826 x MAD of (USGS bottom - KGS base) by GMD, times sqrt(kgs_variance_share)", "kgs_variance_share": 0.5}` | 2.4 |
| D25 | fixed | Poor thickness estimate | `{"max_se_m": 15, "third_z": 1.96, "max_well_km": 8}` | 2.4, 1.7 |
| D26 | fixed | Thickness thirds | `{"true": "cohort cell mean A over 2016-2024", "quantiles": [0.3333333, 0.6666667]}` | 2.4, 2.9 |
| D27 | fixed | Processing-test counties (Stage 2) | `{"n_counties": 4, "cells_per_county": 75, "cohort_per_county": 50, "rainfed_per_county": 25, "seed": 20261114, "min_cohort_cells": 300}` | 1.6 |
| D28 | fixed | Precision simulation | `{"n_sim": 200, "dry_variance_factors": [1.5, 2.0], "seed": 20261114}` | 2.6 |
| D29 | fixed | ET value of a cell-month | `{"variable": "et_ensemble_mad", "models": "sensitivity", "cell_value": "mean of valid pixels when D21 holds"}` | et_cells, 2.5, 2.6 |
| D30 | fixed | Model formulas (main analysis) | `{"unit": "cohort cell-year, peak month of its county-year (Task 1.1)", "outcome": "peak-month ET in mm, et_ensemble_mad (D29); each OpenET model refitted as sensitivity", "fixed_effects": ["cell", "county x year"], "every_model": ["A", "A x seasonal deficit", "root-zone storage x each drought term", "corn years 2013-2015 (2 or 3) x each drought term"], "C1": "every_model + A x S (peak month); sample: soil-moisture mask (Task 1.7)", "P1": "every_model + A x peak-month deficit; sample: peak-demand mask", "J1": "every_model + A x S + A x peak-month deficit; sample: common mask", "T1": "monthly ET May-Sep; cell x month and county x month x year effects; A x monthly exposure, A x peak-month indicator (required), A x monthly exposure x peak-month indicator; sample: timing mask", "T1_monthly_exposure": "monthly deficit (reference ET - precipitation)", "A": "continuous, cell-year value of Check 2.4; cell-years flagged poor (D25) left out", "A_error": "attenuation correction of all A terms with the D23 (per cell-year) and D24 (per cell) errors, as in Check 2.6; the uncorrected estimate reported beside it", "estimator": "OLS with the fixed effects absorbed (within transformation)"}` | main |
| D31 | fixed | Contrasts and how they are read | `{"soil_moisture_contrast": "(thin - thick) peak-month ET at S = 10th percentile minus the same at median S, from C1", "peak_demand_contrast": "(thin - thick) at peak-month deficit = 90th percentile minus the same at its median, from P1", "percentiles_over": "the model's own sample", "thin_thick_A": "mean cell A of the thin and thick thirds (D26) in that sample", "support": "evaluation points inside the range observed in both thirds (Check 2.9); both contrasts also on the common sample (J1); peak-demand also on its full sample", "interval": "95%, SE clustered by county (10 km blocks if fewer than 10 counties); t with G-1 df below 50 clusters", "expected_sign": "negative (thin cells lose more peak-month ET as conditions dry)", "evidence": "a contrast whose 95% interval excludes zero; both contrasts reported whatever their result", "per_model": "each of the six OpenET models reported; their range is not a confidence interval", "sensitivity": ["base error per district (Check 2.6 scenario)", "uncorrected for thickness error", "J1 against C1 and P1"]}` | main |
| D32 | fixed | Estimand and scope of the main analysis | `{"cells": "all cohort cells in every panel year, whatever their irrigation status after the 2011-2015 labels (intent to treat)", "secondary": "the same models on cell-years known to be irrigated (LANID to 2020, Check 2.8 links to 2023)", "outcome_scope": "ET only; surface temperature is left to a later addendum with its own decisions, fixed before any surface temperature is extracted"}` | main |
| D33 | fixed | Replication regions | `{"regions": ["texas_high_plains", "sw_nebraska"], "rule": "the frozen workflow, unchanged, applied once to each region; each reported on its own, never pooled with Kansas or with each other", "cohort_years": "the same label years as Kansas (2011-2015) and panel 2016-2024", "note": "SW Nebraska is low-power (13 counties, 35 dry county-years, 6 with clean footprints); its precision is projected with Check 2.6 before its result is read"}` | main |
| D34 | fixed | Round 2 primary outcome and contrast (Next steps.docx) | `{"outcome": "July + August ET summed (mm), OpenET ensemble; each of the six models as a secondary test", "pixels": "baseline-irrigated pixels only: LANID irrigated in >= 4 of 2011-2015 (Kansas), the LANID pixel nearest each OpenET pixel centre", "cell_value": "mean over the cell's baseline-irrigated pixels with a valid value; missing unless >= 80% of them are valid (the D21 share)", "thickness": "cell mean A over the sample years, capped at 70 m", "contrast": "July-August ET of a field over 20 m minus one over 70 m, per 200 mm more seasonal deficit; expected sign negative"}` | round2 |
| D35 | fixed | WIMAS panel, Kansas 2011-2023 (round 2) | `{"rights": "irrigation (IRR), groundwater (G), appropriated or vested; WIMAS right-to-point downloads of 2026-11-22/23 (pilot test/WIMAS/raw)", "unit": "points of diversion joined by shared water rights (connected groups, so a point serving several rights is counted once)", "use": "AF_USED_IRR and ACRES per point and year from the KGS points-of-diversion table, summed per unit", "outcomes": "irrigated acres / the unit's largest reported acres; withdrawal (acre-feet); applied depth mm = acre-feet per acre x 304.8", "flags": "missing year, zero use, use without acres, depth above 1000 mm, duplicate point records", "departures": "no places of use (not public in bulk): the quarter section holding each point stands for it; no reported crop: corn units = linked cell corn in >= 2 of 2013-2015 (D05, CDL)"}` | round2 |
| D36 | fixed | Pumping limits in force (round 2) | `{"lemas": ["Sheridan 6", "GMD 4 district-wide", "Wichita County"], "source_list": "Kansas Legislative Research Department, Local Enhanced Management Areas (read 2026-11-23); Rattlesnake/Quivira not approved (discontinued 2019)", "in_force": "cell inside the boundary in a year on or after its start", "boundaries_and_dates": {"Sheridan 6": "KGS layer (255 km2); in force continuously from 2013 (2013-2017, 2018-2022, 2023-2027)", "GMD 4 district-wide": "GMD 4 boundary (its ten counties); in force continuously from 2018 (2018-2022, 2023-2027)", "Wichita County": "the Wichita County boundary; in force 2021-2025 (order of 2 February 2021)", "status": "Sheridan 6 and GMD 4 dates confirmed 2026-11-23 from KDA-DWR pages as indexed by a web search and GMD 4 documents (gmd4.org); Wichita County 2021-2025 still unconfirmed; GMD 4 boundary taken as the district"}}` | round2 |

## D01 Reference ET for the deficit

The pilot asks to choose grass or alfalfa once. Grass reference ET is the FAO-56 standard and the reference OpenET uses for its ET fraction, so deficit and any ET/ETo ratio share one reference.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D02 Study counties

The pilot covers "all Kansas counties over the High Plains aquifer (GMD 1 to 5)". A county is in when its polygon overlaps a GMD polygon by at least 1 km2, which drops boundary slivers from digitising.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D03 Cells

No full quarter-section layer exists for Kansas (the BLM Second Division layer holds only 17,084 surveyed lots). Each section is split into four quarters through its centre along its own axes. A regular quarter is 64.7 ha; quarters outside 55-75 ha (short sections, correction lines) are kept but flagged and excluded from the cohort and rainfed sets.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D04 Irrigated cell-year

A cell counts as irrigated in a year when at least half of its mapped pixels are irrigated. A full centre pivot covers about 78% of a quarter section and a corner-system pivot about 90%, so 50% keeps pivots and rejects small irrigated corners.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D05 Corn cell-year

A cell counts as corn in a year when at least half of its pixels are CDL corn (field corn, sweet corn, popcorn). Same share as D04 so a pivot of corn qualifies.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D06 Primary irrigation map and disagreement

LANID is the primary map (changed from AIM-HPA on 2026-11-15 at the user's instruction, before any cell label was used). One product then gives the 2011-2015 labels, the later-irrigation check of 2016-2020 and the footprint check of 2018-2020. AIM-HPA (built for the High Plains aquifer, on disk for 2011-2017) is the secondary check: a cell whose irrigated/not-irrigated label (D04 applied to each map) agrees between the maps in fewer than 3 of 2011-2015 is excluded with reason "irrigation maps disagree". The LANID file holds labels only inside the aquifer polygon, so a yearly share counts as known only when the map labels at least 90% of the cell's pixels (min_map_coverage); a cell cut by the aquifer boundary is otherwise labelled from a sliver.

Status: fixed (proposed by ishan sinha (primary map); on 2026-11-15; fixed by ishan sinha on 2026-11-17)

## D07 Rainfed cell

"No irrigation in 2011-2015": at most 2% irrigated pixels in every year in both maps (allows edge pixels of a neighbouring pivot). "Cropland": at least half the cell is CDL cropland or fallow in every year.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D08 Crop history and rainfed matching

A cell's crop class is the CDL class (corn, soybean, sorghum, wheat, ...) dominant (>= 50% of the cell) in at least 2 of 2013-2015; otherwise "rotation". A rainfed cell is matched when a cohort cell of the same county and crop class has root-zone available water storage within 25 mm (about one soil-texture class).

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D09 Surface-water flag

A cell is "served by surface water" when a WIMAS surface-water point of diversion with irrigation use lies within 1.6 km (one mile) of its centre. One mile covers a ditch lateral reaching neighbouring quarters.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D10 Dry episode

"A drought that covers neighbouring counties in the same period counts as one episode": dry seasons (D20) of counties that share a border in the same year form one episode. A second count that also merges consecutive dry years sharing a county is reported next to it, never instead of it.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D11 Footprint value

A footprint is a 36 km EASE-Grid 2.0 cell, the radiometer's native resolution. Its value on a date is the mean of its valid nested 9 km retrievals, required for at least 8 of the 16 so half the footprint is seen.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D12 Footprint irrigation

"Less than 5% irrigated area", read as the largest yearly irrigated share in 2011-2015 under 5%. AIM-HPA must cover at least 90% of the footprint, so an unmapped part cannot hide irrigation.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

- replaced 2026-11-17: was `{"map": "AIM-HPA", "years": [2011, 2015], "max_irr_share": 0.05, "min_label_coverage": 0.9}` (Value unchanged; reason added. AIM-HPA stays the map for reference footprints although LANID is the primary map for cells (D06): the LANID 1997-2020 file holds labels only inside the aquifer polygon, and reference footprints lie mostly outside it, so LANID would leave them unlabelled. The footprints are checked against the LANID 2018-2020 CONUS maps (Task 1.2).)
## D13 Footprint radius and its one widening

The pilot allows "one widening to 150 km if it is decided beforehand". Rule fixed now: footprint centres within 100 km of the county centroid; if fewer than 80% of counties then have at least 3 reference footprints, 150 km is used for every county (not county by county).

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D14 Similar rainfall and soils

Normal May-September rainfall (gridMET 1991-2020) of the footprint within 20% of the county's, and mean root-zone storage within 30% where gSSURGO covers at least half the footprint. Outside that coverage soils are "unknown" and the footprint is kept but counted as soil-unknown.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D15 Footprint weights

Equal weights among a county's supported reference footprints. Distance weights would let one near footprint dominate; footprints are already restricted by distance and similarity.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D16 SMAP overpass

The 6 am descending overpass is closest to thermal equilibrium of soil and canopy and is the SMAP team's baseline; in the files PM is far sparser (about 1% valid against 19% AM).

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D17 SMAP quality flag

Keep retrievals whose retrieval_qual_flag bit 0 is 0 ("recommended quality", SPL3SMP_E user guide).

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D18 SMAP climatology

S is standardised by calendar month. SMAP starts 2015-04, so 2015-2024 is the longest record that ends with the panel; at least 5 supported years per footprint-month are needed for a mean and SD.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D19 Valid county month of S

A county's monthly S needs at least 2 supported reference footprints, so one footprint's noise or gap never stands for the county.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D20 Dry conditions (blinding)

The pilot's own definition. Percentiles over all Kansas county-years (seasons) and county-months (S) of 2016-2024. A month is dry when its season is dry or its S is below the 30th percentile or missing.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D21 ET model coverage of a cell-month

A model counts for a cell-month when at least 80% of the cell's pixels hold a value with a positive observation count (count 0 means OpenET filled the month from other dates). A cell-month is supported with at least 4 of the 6 models (pilot target).

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D22 Wells and water levels

KGS winter levels are measured when pumps are idle (recovered). USGS records add only January-April "Static" levels. Aquifer codes 11x/12x (Quaternary, Pleistocene, Ogallala) are the High Plains aquifer; other codes (Dakota, Permian, bedrock) are excluded; a blank code is kept inside the KGS HPA extent. Land-surface elevation for every well comes from one source (GLO30 DEM) because reported altitudes mix NGVD29 and NAVD88.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D23 Water-table interpolation

Water-table elevation follows land surface closely in the High Plains; regression on land-surface elevation removes that trend and the residual is kriged (exponential variogram fitted each year on lags up to 60 km), 32 wells within 40 km. The kriging SE is calibrated each year on wells held out by location so that 95% of them lie within +-1.96 SE (the raw SE covered 75-82%). The fitted range sits on its 500 km bound; lifting the bound changes held-out errors by under 0.2 m, so it is kept.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

- replaced 2026-11-17: was `{"method": "regression kriging", "drift": "land-surface elevation", "variogram": "exponential", "neighbours": 32, "max_km": 40, "per": "year"}` (Kriging SE calibrated each year on location-held-out wells so that 95% of them lie within +-1.96 SE. The raw kriging SE (median 2.6-3.9 m) covered only 75-82% of held-out errors (RMSE 7-8 m): the variogram is fitted on lags of 2-60 km and has no information on very short-range variation. Found in the Stage 3 thickness check (no ET seen). The variogram range sits on its 500 km fitting bound every year; refitting without the bound changed held-out RMSE and SE by under 0.2 m (2011, 2020), so the bound is kept.)
## D24 Aquifer base and its uncertainty

The KGS base is built from 37,026 Kansas bedrock picks and is the most local surface. Its error comes from the robust spread (1.4826 x MAD, the SD of normally distributed data) of its difference with the independent USGS 1998 surface, by GMD. That spread holds both surfaces' errors, so half of its variance is assigned to KGS (SE / sqrt 2).

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

- replaced 2026-11-17: was `{"base": "KGS section hpa_bedrock", "se": "1.4826 x MAD of (USGS bottom - KGS base) by GMD"}` (The USGS-KGS difference holds the errors of both surfaces (Var = Var_KGS + Var_USGS); charging all of it to KGS overstated the base error. With no independent measure of either, the variance is split equally (KGS SE = robust SD / sqrt 2). Thickness only; no ET seen.)
## D25 Poor thickness estimate

A cell-year is excluded ("poor thickness") when (1) the SE of A exceeds 15 m (a 95% interval wider than +-29 m, wider than the whole thin third); or (2) it is in the thin third and A + 1.96 SE reaches the thick cut, or in the thick third and A - 1.96 SE reaches the thin cut (it could belong to the opposite extreme); or (3) the nearest measured well of that pre-season is farther than 8 km; or A is not positive. Middle-third cells are not tested by (2): the models use A as continuous.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

- replaced 2026-11-17: was `{"max_rel_se": 0.5, "max_well_km": 8}` (The relative rule (SE > 0.5 A) excluded every cell-year under 15 m and 49% of the thin third, because the base error is roughly constant in metres; it selected on A itself. Replaced by two rules: an absolute test (SE above 15 m: a 95% interval wider than +-29 m, wider than the whole thin third) and a third-confidence test (a thin cell-year whose 95% interval reaches the thick cut, or a thick one reaching the thin cut). Middle cells are not third-tested: testing them would drop about 91% of them, and the models use A as continuous. Well-distance (8 km) and A <= 0 rules unchanged. Thickness only; no ET seen.)
## D26 Thickness thirds

Thirds are cut once, on each cohort cell's mean thickness over the panel, so a cell keeps its third in every year and the cut does not move with drought years. For display only; models use A as continuous.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D27 Processing-test counties (Stage 2)

Four counties from thin to thick aquifer: counties with at least 300 cohort cells are split into thickness quartiles (KGS 2019-2021 section thickness), and from each quartile the county most different in normal rainfall and soil from those already chosen is taken. 75 cells per county (50 cohort, 25 rainfed) drawn with the recorded seed.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D28 Precision simulation

200 simulations per scenario give the half-width of the 95% interval to about 5%. The higher-variance drought scenarios multiply the residual variance in dry conditions by 1.5 and 2.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D29 ET value of a cell-month

The OpenET ensemble is the main value; each model's cell mean is kept for the per-model results the pilot plans in Figure 3.

Status: fixed (proposed by ishan on 2026-11-14; fixed by ishan sinha on 2026-11-17)

## D30 Model formulas (main analysis)

Pilot Section 8, term by term: every model holds peak-month ET, cell and county-by-year effects, A as a continuous variable, A x seasonal deficit and root-zone storage and crop-history interactions (crop history = corn years in 2013-2015, 2 or 3: every cohort cell is crop class corn, so the class itself would be constant) with the drought terms; C1 adds A x S, P1 adds A x peak-month deficit, J1 both; T1 as written there. Choices added where Section 8 leaves them open: the outcome series (D29), T1's 'monthly exposure' read as the monthly deficit, the attenuation correction used in Check 2.6, and leaving poor-thickness cell-years out.

Status: fixed (proposed by ishan on 2026-11-17; fixed by ishan sinha on 2026-11-17)

## D31 Contrasts and how they are read

Pilot Section 8 defines the two contrasts (10th percentile of S and 90th of the peak-month deficit, each against the median), the support rule and the common-sample comparison; Figure 3 asks for 95% intervals for each ET model. Added: clustering as in Checks 2.5-2.6, the expected sign written down before the result, and what counts as evidence, so neither can be chosen after seeing the result.

Status: fixed (proposed by ishan on 2026-11-17; fixed by ishan sinha on 2026-11-17)

## D32 Estimand and scope of the main analysis

Thin-aquifer cells are the most likely to stop irrigating, so keeping only cells still irrigated would condition on an outcome of thickness and bias the contrast; status after 2020 is also unknown for about 45% of cohort cells (2021-2023) and all of 2024. Surface temperature was never extracted in the pilot, so it stays blind and can be planned separately (choices by the user, 2026-11-17).

Status: fixed (proposed by (choices: ishan sinha) on 2026-11-17; fixed by ishan sinha on 2026-11-17)

## D33 Replication regions

Both candidate regions from the metadata screen (rep_screen) are kept, at the user's choice: Texas High Plains (49 counties, 132 dry county-years, thickness 3-65 m) tests a thin aquifer like western Kansas; SW Nebraska (13 counties, thickness 16-147 m) tests a thick one. Fixed before any result is seen.

Status: fixed (proposed by (ishan sinha) on 2026-11-17; fixed by ishan sinha on 2026-11-17)

## D34 Round 2 primary outcome and contrast (Next steps.docx)

Next steps.docx primary test; pixel rule and July+August sum chosen by the user on 2026-11-23. Kansas 2016-2024 results under it are exploratory (the Kansas result was seen on 2026-11-17).

Status: fixed (proposed by ishan (choices 2026-11-23) on 2026-11-23; fixed by ishan sinha on 2026-11-23)

## D35 WIMAS panel, Kansas 2011-2023 (round 2)

Next steps.docx Stage 2 WIMAS panel; places of use and crop by right were not obtainable in time (KDA-DWR site inaccessible; no public bulk files), recorded here before any WIMAS result is computed.

Status: fixed (proposed by ishan (choices 2026-11-23) on 2026-11-23; fixed by ishan sinha on 2026-11-23)

## D36 Pumping limits in force (round 2)

Next steps.docx pumping-limit terms; the boundaries and start dates are to be taken from the orders before the pumping-limit models are run.

Status: fixed (proposed by ishan (choices 2026-11-23) on 2026-11-23; fixed by ishan sinha on 2026-11-23)
