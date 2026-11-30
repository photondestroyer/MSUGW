# Nov27 plan: results and inferences (living record)

Built by `report_builders/nov27_report.py` from the result CSVs (tables are generated, numbers are never typed
by hand); rebuild after any rerun. Plan: `06_Aquifer Thickness and Evapotranspiration_Nov27.docx`. Status of the
work: Task 1 core and Task 2 complete; Task 3 started (Tables 1-3, Figures 2-4); Task 1 extension and Task 2
supporting-evidence audit not done yet. All of this is exploratory follow-up, recorded in
`pilot/analysis_plan.md` section 10 (rows of 2026-11-29).

## 0. The headline in plain words

1. **Model c's between-group contrast is not trustworthy in this design.** The recovery simulation (Task 2), whose
   baseline keeps the data's own group-specific county-by-year differences, shows model c reporting an effect when
   none was planted: bias -1.6 mm (Kansas 2011-15), -1.0 (Kansas 2016-24), -4.9 (SW Nebraska), -2.7 (Texas). The
   observed Nebraska c contrast (-4.79 mm) is the same size as that bias. Null rejection of c reaches 28% in
   Nebraska.
2. **Model d, which gives each group its own county-by-year effects, behaves well** (bias within 0.2 mm without
   thickness error, coverage 0.90-0.94) and finds no between-group thickness effect: pooled d -0.88 mm
   [-4.34, 2.57] against pooled c -3.03 mm [-5.64, -0.41].
3. **Thickness error weakens uncorrected estimates by about 35% in Kansas and about 90% in Texas** (share 0.5);
   the correction restores them in Kansas and Nebraska and is unstable in Texas.
4. **Power (model d, corrected, strict calibration rule):** Kansas 2011-15 detects 5-10 mm (pass in every error
   case); Kansas 2016-24 5-10 mm without error, 10-20 mm with error (pass); Nebraska 10-20 mm (pass at shares
   0.25 and 0.5 only); Texas cannot detect even 30 mm (fail everywhere). So the Kansas null for model d is an
   informative null: an effect of 10 mm or more would very likely have been seen.
5. **Group-specific slopes are negative in every sample** (cohort slope a: -2.34, -6.00, -7.62, -5.75 mm;
   rainfed slope b: -0.74, -6.27, -16.89, -3.96), and are similar between the groups. Thinner aquifer goes with
   lower drought ET in both irrigated and rainfed cells, so most of it is not specific to irrigation.


## 1. Task 1: panels, support and models a-d

### 1.1 Samples and support (Table 1)

Panel: cell-years with valid whole-cell July-August ensemble ET (W), usable thickness (D25), May-September deficit
and all controls; groups fixed from the baseline years, so cohort cells that later stopped irrigating are kept.
Thickness is capped at 70 m for the models; counts below 30 m and above 50 m are of uncapped cell means.

**Inference.** Texas is limited by thickness quality, not by ET: the usable-thickness rule (D25) removes 113,225 of
124,443 cohort cell-years (91%) and 60,518 of 75,879 rainfed cell-years (80%), leaving 11,206 and 15,304. Texas
cells are also thin (cohort median 17 m; 3,125 of 3,522 cohort cells below 30 m) with the largest thickness errors
(median standard error 14.0 m), so the 20-70 m contrast rests on few cells above 50 m (229 cohort, 81 rainfed).
Nebraska is the opposite: thick cohort cells (median 86 m; 5,625 above 50 m) but few below 30 m (341).

Table 1.

| sample | et | years | cohort_cells | rainfed_cells | cell_years | dry_county_years | excluded_cohort_cell_years | excluded_rainfed_cell_years | cohort_thk_p10_p50_p90 | cohort_below30_above50 | rainfed_below30_above50 | thk_se_p50_m_cohort_rainfed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | OpenET v2.0 | 2011–2015 | 8352 | 12618 | 101271 | 56 | 2940 | 26209 | 15 / 40 / 85 | 2682 / 3016 | 8494 / 1205 | 11.9 / 11.8 |
| SW Nebraska | OpenET v2.1 | 2016–2024 | 6716 | 2324 | 65904 | 35 | 12906 | 6645 | 42 / 86 / 167 | 341 / 5625 | 892 / 815 | 8.6 / 7.6 |
| Texas High Plains | OpenET v2.1 | 2016–2024 | 3522 | 4027 | 26510 | 51 | 113237 | 60575 | 12 / 17 / 40 | 3125 / 229 | 3529 / 81 | 14.0 / 13.9 |
| Kansas 2016–2024* | OpenET v2.1 | 2016–2024 | 7583 | 12576 | 171708 | 96 | 5950 | 46964 | 15 / 38 / 81 | 2647 / 2534 | 8683 / 970 | 11.8 / 11.7 |

Exclusion ledger (cell-years kept at each filter):

| sample | group | step | filter | cell_years | dropped |
| --- | --- | --- | --- | --- | --- |
| kansas_2011_2015 | cohort | 1 | cohort/rainfed cell-years in the panel years | 43225 | 0 |
| kansas_2011_2015 | cohort | 2 | with a thickness estimate | 43225 | 0 |
| kansas_2011_2015 | cohort | 3 | thickness usable (not poor, D25) | 40584 | 2641 |
| kansas_2011_2015 | cohort | 4 | with deficit, limit and all controls | 40584 | 0 |
| kansas_2011_2015 | cohort | 5 | with valid whole-cell July-August ET (W) | 40285 | 299 |
| kansas_2011_2015 | rainfed | 1 | cohort/rainfed cell-years in the panel years | 87195 | 0 |
| kansas_2011_2015 | rainfed | 2 | with a thickness estimate | 87195 | 0 |
| kansas_2011_2015 | rainfed | 3 | thickness usable (not poor, D25) | 61631 | 25564 |
| kansas_2011_2015 | rainfed | 4 | with deficit, limit and all controls | 61631 | 0 |
| kansas_2011_2015 | rainfed | 5 | with valid whole-cell July-August ET (W) | 60986 | 645 |
| sw_nebraska | cohort | 1 | cohort/rainfed cell-years in the panel years | 61920 | 0 |
| sw_nebraska | cohort | 2 | with a thickness estimate | 61920 | 0 |
| sw_nebraska | cohort | 3 | thickness usable (not poor, D25) | 49185 | 12735 |
| sw_nebraska | cohort | 4 | with deficit, limit and all controls | 49185 | 0 |
| sw_nebraska | cohort | 5 | with valid whole-cell July-August ET (W) | 49014 | 171 |
| sw_nebraska | rainfed | 1 | cohort/rainfed cell-years in the panel years | 23535 | 0 |
| sw_nebraska | rainfed | 2 | with a thickness estimate | 23535 | 0 |
| sw_nebraska | rainfed | 3 | thickness usable (not poor, D25) | 17074 | 6461 |
| sw_nebraska | rainfed | 4 | with deficit, limit and all controls | 17074 | 0 |
| sw_nebraska | rainfed | 5 | with valid whole-cell July-August ET (W) | 16890 | 184 |
| texas_high_plains | cohort | 1 | cohort/rainfed cell-years in the panel years | 124443 | 0 |
| texas_high_plains | cohort | 2 | with a thickness estimate | 124443 | 0 |
| texas_high_plains | cohort | 3 | thickness usable (not poor, D25) | 11218 | 113225 |
| texas_high_plains | cohort | 4 | with deficit, limit and all controls | 11218 | 0 |
| texas_high_plains | cohort | 5 | with valid whole-cell July-August ET (W) | 11206 | 12 |
| texas_high_plains | rainfed | 1 | cohort/rainfed cell-years in the panel years | 75879 | 0 |
| texas_high_plains | rainfed | 2 | with a thickness estimate | 75879 | 0 |
| texas_high_plains | rainfed | 3 | thickness usable (not poor, D25) | 15361 | 60518 |
| texas_high_plains | rainfed | 4 | with deficit, limit and all controls | 15361 | 0 |
| texas_high_plains | rainfed | 5 | with valid whole-cell July-August ET (W) | 15304 | 57 |
| kansas_2016_2024 | cohort | 1 | cohort/rainfed cell-years in the panel years | 70560 | 0 |
| kansas_2016_2024 | cohort | 2 | with a thickness estimate | 70560 | 0 |
| kansas_2016_2024 | cohort | 3 | thickness usable (not poor, D25) | 65938 | 4622 |
| kansas_2016_2024 | cohort | 4 | with deficit, limit and all controls | 65938 | 0 |
| kansas_2016_2024 | cohort | 5 | with valid whole-cell July-August ET (W) | 64610 | 1328 |
| kansas_2016_2024 | rainfed | 1 | cohort/rainfed cell-years in the panel years | 154062 | 0 |
| kansas_2016_2024 | rainfed | 2 | with a thickness estimate | 154062 | 0 |
| kansas_2016_2024 | rainfed | 3 | thickness usable (not poor, D25) | 108454 | 45608 |
| kansas_2016_2024 | rainfed | 4 | with deficit, limit and all controls | 108454 | 0 |
| kansas_2016_2024 | rainfed | 5 | with valid whole-cell July-August ET (W) | 107098 | 1356 |

### 1.2 Models a-d (Table 2)

Contrast: July-August ET of a 20 m cell minus a 70 m cell, per 200 mm more seasonal deficit (mm); negative = thin
aquifer loses more ET in drought. Fixest-type standard errors, county clusters, t(G - 1).
Model c reproduces the earlier completed Option B (Kansas 2011-15 -2.32, Nebraska -4.79, Texas +2.59). In model d
the group-specific slopes equal models a and b exactly (each group gets its own county-by-year effects), and the
between-group contrast shrinks towards zero (Kansas 2011-15 -1.59, Nebraska +0.27, Texas +9.26, Kansas 2016-24
-1.79; all intervals include zero). Absorbed terms: D x Irr in model d (all samples), limit and limit x Irr in
Nebraska (constant within cells), limit in a and b for Nebraska and in a for Texas, limit x Irr in Texas d.

**Inference.** Most of model c's between-group difference comes from irrigated and rainfed cells in the same
county responding differently in the same year, not from thickness. Once that is absorbed (model d), there is no
evidence that thickness matters more for irrigated than for rainfed cells.

Corrected estimates (share 0.5) move away from zero as expected (Kansas 2011-15 a -5.47, c -2.64; Nebraska a -7.60,
c -5.27); Texas has no corrected rows (S - G not positive definite, and the plan's section 7 rule). In Kansas
2016-24 the corrected d between-group contrast is unstable (+451.71 mm, interval -287 to 1191): S - G is close to
singular there; do not interpret it.

Table 2 (uncorrected and corrected share 0.5; fixest SE).

| sample | model | effect | version | contrast_mm | se_mm | lo_mm | hi_mm | counties | n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | a | cohort slope | uncorrected | -2.34 | 1.42 | -5.21 | 0.53 | 37 | 40285 |
| Kansas 2011–2015 | a | cohort slope | corrected (share 0.5) | -5.47 | 3.31 | -12.19 | 1.25 | 37 | 40285 |
| Kansas 2011–2015 | b | rainfed slope | uncorrected | -0.74 | 1.79 | -4.38 | 2.89 | 37 | 60986 |
| Kansas 2011–2015 | c | between groups (cohort minus rainfed) | uncorrected | -2.32 | 1.62 | -5.60 | 0.95 | 37 | 101271 |
| Kansas 2011–2015 | c | rainfed slope | uncorrected | -0.77 | 1.34 | -3.47 | 1.94 | 37 | 101271 |
| Kansas 2011–2015 | c | cohort slope | uncorrected | -3.09 | 1.58 | -6.30 | 0.12 | 37 | 101271 |
| Kansas 2011–2015 | c | between groups (cohort minus rainfed) | corrected (share 0.5) | -2.64 | 2.56 | -7.84 | 2.56 | 37 | 101271 |
| Kansas 2011–2015 | c | rainfed slope | corrected (share 0.5) | -4.04 | 4.30 | -12.77 | 4.68 | 37 | 101271 |
| Kansas 2011–2015 | c | cohort slope | corrected (share 0.5) | -6.68 | 3.76 | -14.30 | 0.94 | 37 | 101271 |
| Kansas 2011–2015 | d | between groups (cohort minus rainfed) | uncorrected | -1.59 | 2.08 | -5.82 | 2.63 | 37 | 101271 |
| Kansas 2011–2015 | d | rainfed slope | uncorrected | -0.74 | 1.79 | -4.38 | 2.89 | 37 | 101271 |
| Kansas 2011–2015 | d | cohort slope | uncorrected | -2.34 | 1.42 | -5.21 | 0.53 | 37 | 101271 |
| Kansas 2011–2015 | d | between groups (cohort minus rainfed) | corrected (share 0.5) | -0.29 | 12.20 | -25.03 | 24.45 | 37 | 101271 |
| Kansas 2011–2015 | d | rainfed slope | corrected (share 0.5) | -5.12 | 12.33 | -30.12 | 19.88 | 37 | 101271 |
| Kansas 2011–2015 | d | cohort slope | corrected (share 0.5) | -5.41 | 3.28 | -12.06 | 1.23 | 37 | 101271 |
| SW Nebraska | a | cohort slope | uncorrected | -6.00 | 2.19 | -10.78 | -1.22 | 13 | 49014 |
| SW Nebraska | a | cohort slope | corrected (share 0.5) | -7.60 | 2.78 | -13.66 | -1.54 | 13 | 49014 |
| SW Nebraska | b | rainfed slope | uncorrected | -6.27 | 4.11 | -15.32 | 2.78 | 12 | 16890 |
| SW Nebraska | c | between groups (cohort minus rainfed) | uncorrected | -4.79 | 2.40 | -10.03 | 0.44 | 13 | 65904 |
| SW Nebraska | c | rainfed slope | uncorrected | -2.72 | 3.45 | -10.23 | 4.79 | 13 | 65904 |
| SW Nebraska | c | cohort slope | uncorrected | -7.51 | 2.73 | -13.45 | -1.57 | 13 | 65904 |
| SW Nebraska | c | between groups (cohort minus rainfed) | corrected (share 0.5) | -5.27 | 2.89 | -11.57 | 1.03 | 13 | 65904 |
| SW Nebraska | c | rainfed slope | corrected (share 0.5) | -4.04 | 4.55 | -13.95 | 5.86 | 13 | 65904 |
| SW Nebraska | c | cohort slope | corrected (share 0.5) | -9.32 | 3.48 | -16.90 | -1.73 | 13 | 65904 |
| SW Nebraska | d | between groups (cohort minus rainfed) | uncorrected | 0.27 | 3.43 | -7.20 | 7.74 | 13 | 65904 |
| SW Nebraska | d | rainfed slope | uncorrected | -6.27 | 4.10 | -15.20 | 2.66 | 13 | 65904 |
| SW Nebraska | d | cohort slope | uncorrected | -6.00 | 2.19 | -10.78 | -1.22 | 13 | 65904 |
| SW Nebraska | d | between groups (cohort minus rainfed) | corrected (share 0.5) | 1.04 | 4.74 | -9.30 | 11.37 | 13 | 65904 |
| SW Nebraska | d | rainfed slope | corrected (share 0.5) | -8.65 | 5.66 | -20.98 | 3.67 | 13 | 65904 |
| SW Nebraska | d | cohort slope | corrected (share 0.5) | -7.62 | 2.79 | -13.69 | -1.55 | 13 | 65904 |
| Texas High Plains | a | cohort slope | uncorrected | -7.62 | 7.48 | -22.95 | 7.71 | 29 | 11206 |
| Texas High Plains | b | rainfed slope | uncorrected | -16.89 | 8.74 | -34.65 | 0.87 | 35 | 15304 |
| Texas High Plains | c | between groups (cohort minus rainfed) | uncorrected | 2.59 | 12.57 | -22.93 | 28.12 | 36 | 26510 |
| Texas High Plains | c | rainfed slope | uncorrected | -15.44 | 7.91 | -31.50 | 0.62 | 36 | 26510 |
| Texas High Plains | c | cohort slope | uncorrected | -12.85 | 8.43 | -29.97 | 4.28 | 36 | 26510 |
| Texas High Plains | d | between groups (cohort minus rainfed) | uncorrected | 9.26 | 12.39 | -15.88 | 34.41 | 36 | 26510 |
| Texas High Plains | d | rainfed slope | uncorrected | -16.89 | 8.74 | -34.62 | 0.85 | 36 | 26510 |
| Texas High Plains | d | cohort slope | uncorrected | -7.62 | 7.46 | -22.76 | 7.52 | 36 | 26510 |
| Kansas 2016–2024* | a | cohort slope | uncorrected | -5.75 | 2.18 | -10.18 | -1.32 | 37 | 64610 |
| Kansas 2016–2024* | a | cohort slope | corrected (share 0.5) | -15.80 | 6.00 | -27.97 | -3.63 | 37 | 64610 |
| Kansas 2016–2024* | b | rainfed slope | uncorrected | -3.96 | 3.10 | -10.24 | 2.32 | 37 | 107098 |
| Kansas 2016–2024* | c | between groups (cohort minus rainfed) | uncorrected | -2.19 | 2.47 | -7.21 | 2.82 | 37 | 171708 |
| Kansas 2016–2024* | c | rainfed slope | uncorrected | -3.73 | 2.31 | -8.40 | 0.95 | 37 | 171708 |
| Kansas 2016–2024* | c | cohort slope | uncorrected | -5.92 | 2.45 | -10.89 | -0.94 | 37 | 171708 |
| Kansas 2016–2024* | c | between groups (cohort minus rainfed) | corrected (share 0.5) | 2.68 | 5.80 | -9.09 | 14.45 | 37 | 171708 |
| Kansas 2016–2024* | c | rainfed slope | corrected (share 0.5) | -24.67 | 12.86 | -50.76 | 1.42 | 37 | 171708 |
| Kansas 2016–2024* | c | cohort slope | corrected (share 0.5) | -21.99 | 9.20 | -40.66 | -3.32 | 37 | 171708 |
| Kansas 2016–2024* | d | between groups (cohort minus rainfed) | uncorrected | -1.79 | 3.45 | -8.78 | 5.20 | 37 | 171708 |
| Kansas 2016–2024* | d | rainfed slope | uncorrected | -3.96 | 3.10 | -10.24 | 2.32 | 37 | 171708 |
| Kansas 2016–2024* | d | cohort slope | uncorrected | -5.75 | 2.18 | -10.18 | -1.32 | 37 | 171708 |
| Kansas 2016–2024* | d | between groups (cohort minus rainfed) | corrected (share 0.5) | 451.71 | 364.39 | -287.31 | 1190.74 | 37 | 171708 |
| Kansas 2016–2024* | d | rainfed slope | corrected (share 0.5) | -467.50 | 365.44 | -1208.65 | 273.65 | 37 | 171708 |
| Kansas 2016–2024* | d | cohort slope | corrected (share 0.5) | -15.79 | 6.00 | -27.96 | -3.62 | 37 | 171708 |

Model rows and absorbed terms:

| sample | model | n | cells | counties | absorbed_dropped |
| --- | --- | --- | --- | --- | --- |
| kansas_2011_2015 | a | 40285 | 8352 | 37 | none |
| kansas_2011_2015 | b | 60986 | 12618 | 37 | none |
| kansas_2011_2015 | c | 101271 | 20970 | 37 | none |
| kansas_2011_2015 | d | 101271 | 20970 | 37 | D_Irr |
| sw_nebraska | a | 49014 | 6716 | 13 | limit |
| sw_nebraska | b | 16890 | 2324 | 12 | limit |
| sw_nebraska | c | 65904 | 9040 | 13 | limit limit_Irr |
| sw_nebraska | d | 65904 | 9040 | 13 | limit limit_Irr D_Irr |
| texas_high_plains | a | 11206 | 3522 | 29 | limit |
| texas_high_plains | b | 15304 | 4027 | 35 | none |
| texas_high_plains | c | 26510 | 7549 | 36 | none |
| texas_high_plains | d | 26510 | 7549 | 36 | limit_Irr D_Irr |
| kansas_2016_2024 | a | 64610 | 7583 | 37 | none |
| kansas_2016_2024 | b | 107098 | 12576 | 37 | none |
| kansas_2016_2024 | c | 171708 | 20159 | 37 | none |
| kansas_2016_2024 | d | 171708 | 20159 | 37 | D_Irr |

Pooled c and d (three confirmatory samples; weights; leave one region out):

| model | effect | left_out | contrast_mm | lo_mm | hi_mm | weight_kansas_2011_2015 | weight_sw_nebraska | weight_texas_high_plains |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c | between groups (cohort minus rainfed) | none | -3.03 | -5.64 | -0.41 | 0.68 | 0.31 | 0.01 |
| c | between groups (cohort minus rainfed) | kansas_2011_2015 | -4.53 | -9.16 | 0.09 |  | 0.96 | 0.04 |
| c | between groups (cohort minus rainfed) | sw_nebraska | -2.24 | -5.38 | 0.90 | 0.98 |  | 0.02 |
| c | between groups (cohort minus rainfed) | texas_high_plains | -3.09 | -5.72 | -0.46 | 0.69 | 0.31 |  |
| c | cohort slope | none | -4.42 | -7.07 | -1.78 | 0.73 | 0.25 | 0.03 |
| c | cohort slope | kansas_2011_2015 | -8.02 | -13.10 | -2.93 |  | 0.91 | 0.09 |
| c | cohort slope | sw_nebraska | -3.42 | -6.47 | -0.37 | 0.97 |  | 0.03 |
| c | cohort slope | texas_high_plains | -4.20 | -6.88 | -1.52 | 0.75 | 0.25 |  |
| c | rainfed slope | none | -1.37 | -3.78 | 1.04 | 0.85 | 0.13 | 0.02 |
| c | rainfed slope | kansas_2011_2015 | -4.75 | -10.94 | 1.44 |  | 0.84 | 0.16 |
| c | rainfed slope | sw_nebraska | -1.17 | -3.75 | 1.41 | 0.97 |  | 0.03 |
| c | rainfed slope | texas_high_plains | -1.02 | -3.46 | 1.42 | 0.87 | 0.13 |  |
| d | between groups (cohort minus rainfed) | none | -0.88 | -4.34 | 2.57 | 0.72 | 0.26 | 0.02 |
| d | between groups (cohort minus rainfed) | kansas_2011_2015 | 0.91 | -5.57 | 7.39 |  | 0.93 | 0.07 |
| d | between groups (cohort minus rainfed) | sw_nebraska | -1.30 | -5.32 | 2.73 | 0.97 |  | 0.03 |
| d | between groups (cohort minus rainfed) | texas_high_plains | -1.09 | -4.58 | 2.40 | 0.73 | 0.27 |  |
| d | cohort slope | none | -3.52 | -5.82 | -1.22 | 0.69 | 0.29 | 0.02 |
| d | cohort slope | kansas_2011_2015 | -6.13 | -10.25 | -2.00 |  | 0.92 | 0.08 |
| d | cohort slope | sw_nebraska | -2.52 | -5.25 | 0.20 | 0.97 |  | 0.03 |
| d | cohort slope | texas_high_plains | -3.42 | -5.75 | -1.08 | 0.71 | 0.29 |  |
| d | rainfed slope | none | -2.15 | -5.32 | 1.01 | 0.81 | 0.16 | 0.03 |
| d | rainfed slope | kansas_2011_2015 | -8.18 | -15.45 | -0.91 |  | 0.82 | 0.18 |
| d | rainfed slope | sw_nebraska | -1.40 | -4.84 | 2.04 | 0.96 |  | 0.04 |
| d | rainfed slope | texas_high_plains | -1.63 | -4.85 | 1.59 | 0.84 | 0.16 |  |

### 1.3 Whole cell (W) against baseline-irrigated pixels (A), model a, identical cohort rows

The two outcomes agree in sign everywhere; A is larger in Texas (-13.00 against -7.62) and smaller in Nebraska
(-4.81 against -5.95), with wider intervals.

| sample | outcome | contrast_mm | lo_mm | hi_mm | n |
| --- | --- | --- | --- | --- | --- |
| kansas_2011_2015 | whole cell (W) | -2.33 | -5.19 | 0.54 | 40277 |
| kansas_2011_2015 | baseline-irrigated pixels (A) | -2.59 | -5.86 | 0.68 | 40277 |
| sw_nebraska | whole cell (W) | -5.95 | -10.81 | -1.10 | 48997 |
| sw_nebraska | baseline-irrigated pixels (A) | -4.81 | -9.73 | 0.10 | 48997 |
| texas_high_plains | whole cell (W) | -7.62 | -22.97 | 7.74 | 11202 |
| texas_high_plains | baseline-irrigated pixels (A) | -13.00 | -34.89 | 8.89 | 11202 |
| kansas_2016_2024 | whole cell (W) | -5.74 | -10.17 | -1.31 | 64596 |
| kansas_2016_2024 | baseline-irrigated pixels (A) | -6.06 | -11.07 | -1.05 | 64596 |

## 2. Task 2: recovery simulation

Design (`pilot/recovery_plan.md`, committed 3322973 before any draw; seed amendment 8ef96d6): 500 paired draws per
sample and error case; baseline = model d without its thickness terms, fitted values plus residuals times one
Rademacher sign per county; planted (C x I + P) x (70 - Tc)/50 x D/200, C in {0, -5, -10, -20, -30}, P in {0, -5};
targets a = C + P, b = P, c = d = C; thickness error before capping at base shares 0.25, 0.5, 1.0 with the sample's
correlograms; corrected fits recompute S - G from the simulated measurements. Checks passed: exact recovery with no
baseline, noise or error (1e-6 mm), combined-scenario fits equal to direct fits on the first 5 draws of every case.

### 2.1 Bias, coverage and detection (Table 3: C = 0, -10, -20; P = 0; no error and share 0.5)

| sample | model | version | case | C | target | valid | failed | bias | rmse | coverage | detect_all | reject_any |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | a | corrected | none | -20.000 | -20.000 | 500 | 0 | -0.145 | 1.441 | 0.938 | 1.000 |  |
| Kansas 2011–2015 | a | corrected | none | -10.000 | -10.000 | 500 | 0 | -0.145 | 1.441 | 0.938 | 1.000 |  |
| Kansas 2011–2015 | a | corrected | none | 0.000 | 0.000 | 500 | 0 | -0.145 | 1.441 | 0.938 | 0.032 | 0.062 |
| Kansas 2011–2015 | a | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.867 | 2.082 | 0.928 | 1.000 |  |
| Kansas 2011–2015 | a | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.500 | 1.859 | 0.928 | 1.000 |  |
| Kansas 2011–2015 | a | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.133 | 1.770 | 0.936 | 0.046 | 0.064 |
| Kansas 2011–2015 | a | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -0.145 | 1.441 | 0.938 | 1.000 |  |
| Kansas 2011–2015 | a | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -0.145 | 1.441 | 0.938 | 1.000 |  |
| Kansas 2011–2015 | a | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -0.145 | 1.441 | 0.938 | 0.032 | 0.062 |
| Kansas 2011–2015 | a | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 7.048 | 7.134 | 0.000 | 1.000 |  |
| Kansas 2011–2015 | a | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 3.483 | 3.650 | 0.138 | 1.000 |  |
| Kansas 2011–2015 | a | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.083 | 1.096 | 0.936 | 0.046 | 0.064 |
| Kansas 2011–2015 | c | corrected | none | -20.000 | -20.000 | 500 | 0 | -1.632 | 1.943 | 0.962 | 1.000 |  |
| Kansas 2011–2015 | c | corrected | none | -10.000 | -10.000 | 500 | 0 | -1.632 | 1.943 | 0.962 | 1.000 |  |
| Kansas 2011–2015 | c | corrected | none | 0.000 | 0.000 | 500 | 0 | -1.632 | 1.943 | 0.962 | 0.038 | 0.038 |
| Kansas 2011–2015 | c | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -2.401 | 2.740 | 0.868 | 1.000 |  |
| Kansas 2011–2015 | c | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -2.020 | 2.388 | 0.910 | 1.000 |  |
| Kansas 2011–2015 | c | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -1.639 | 2.069 | 0.952 | 0.048 | 0.048 |
| Kansas 2011–2015 | c | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -1.632 | 1.943 | 0.962 | 1.000 |  |
| Kansas 2011–2015 | c | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -1.632 | 1.943 | 0.962 | 1.000 |  |
| Kansas 2011–2015 | c | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -1.632 | 1.943 | 0.962 | 0.038 | 0.038 |
| Kansas 2011–2015 | c | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 3.089 | 3.226 | 0.450 | 1.000 |  |
| Kansas 2011–2015 | c | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 0.931 | 1.309 | 0.974 | 1.000 |  |
| Kansas 2011–2015 | c | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -1.227 | 1.532 | 0.954 | 0.046 | 0.046 |
| Kansas 2011–2015 | d | corrected | none | -20.000 | -20.000 | 500 | 0 | -0.202 | 2.245 | 0.934 | 1.000 |  |
| Kansas 2011–2015 | d | corrected | none | -10.000 | -10.000 | 500 | 0 | -0.202 | 2.245 | 0.934 | 0.998 |  |
| Kansas 2011–2015 | d | corrected | none | 0.000 | 0.000 | 500 | 0 | -0.202 | 2.245 | 0.934 | 0.030 | 0.066 |
| Kansas 2011–2015 | d | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.905 | 2.813 | 0.936 | 1.000 |  |
| Kansas 2011–2015 | d | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.534 | 2.667 | 0.930 | 0.976 |  |
| Kansas 2011–2015 | d | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.162 | 2.622 | 0.934 | 0.032 | 0.066 |
| Kansas 2011–2015 | d | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -0.202 | 2.245 | 0.934 | 1.000 |  |
| Kansas 2011–2015 | d | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -0.202 | 2.245 | 0.934 | 0.998 |  |
| Kansas 2011–2015 | d | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -0.202 | 2.245 | 0.934 | 0.030 | 0.066 |
| Kansas 2011–2015 | d | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 7.034 | 7.190 | 0.000 | 1.000 |  |
| Kansas 2011–2015 | d | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 3.468 | 3.772 | 0.406 | 0.988 |  |
| Kansas 2011–2015 | d | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.098 | 1.488 | 0.930 | 0.034 | 0.070 |
| Kansas 2016–2024* | a | corrected | none | -20.000 | -20.000 | 500 | 0 | 0.084 | 2.217 | 0.968 | 1.000 |  |
| Kansas 2016–2024* | a | corrected | none | -10.000 | -10.000 | 500 | 0 | 0.084 | 2.217 | 0.968 | 0.994 |  |
| Kansas 2016–2024* | a | corrected | none | 0.000 | 0.000 | 500 | 0 | 0.084 | 2.217 | 0.968 | 0.008 | 0.032 |
| Kansas 2016–2024* | a | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.571 | 2.880 | 0.954 | 1.000 |  |
| Kansas 2016–2024* | a | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.264 | 2.744 | 0.952 | 0.958 |  |
| Kansas 2016–2024* | a | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.043 | 2.696 | 0.948 | 0.020 | 0.052 |
| Kansas 2016–2024* | a | uncorrected | none | -20.000 | -20.000 | 500 | 0 | 0.084 | 2.217 | 0.968 | 1.000 |  |
| Kansas 2016–2024* | a | uncorrected | none | -10.000 | -10.000 | 500 | 0 | 0.084 | 2.217 | 0.968 | 0.994 |  |
| Kansas 2016–2024* | a | uncorrected | none | 0.000 | 0.000 | 500 | 0 | 0.084 | 2.217 | 0.968 | 0.008 | 0.032 |
| Kansas 2016–2024* | a | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 7.682 | 7.853 | 0.000 | 1.000 |  |
| Kansas 2016–2024* | a | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 3.854 | 4.180 | 0.388 | 0.958 |  |
| Kansas 2016–2024* | a | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.026 | 1.612 | 0.948 | 0.020 | 0.052 |
| Kansas 2016–2024* | c | corrected | none | -20.000 | -20.000 | 500 | 0 | -0.986 | 2.098 | 0.990 | 1.000 |  |
| Kansas 2016–2024* | c | corrected | none | -10.000 | -10.000 | 500 | 0 | -0.986 | 2.098 | 0.990 | 1.000 |  |
| Kansas 2016–2024* | c | corrected | none | 0.000 | 0.000 | 500 | 0 | -0.986 | 2.098 | 0.990 | 0.010 | 0.010 |
| Kansas 2016–2024* | c | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -1.684 | 2.768 | 0.942 | 1.000 |  |
| Kansas 2016–2024* | c | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -1.347 | 2.551 | 0.964 | 0.994 |  |
| Kansas 2016–2024* | c | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -1.009 | 2.388 | 0.980 | 0.018 | 0.020 |
| Kansas 2016–2024* | c | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -0.986 | 2.098 | 0.990 | 1.000 |  |
| Kansas 2016–2024* | c | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -0.986 | 2.098 | 0.990 | 1.000 |  |
| Kansas 2016–2024* | c | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -0.986 | 2.098 | 0.990 | 0.010 | 0.010 |
| Kansas 2016–2024* | c | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 4.565 | 4.792 | 0.332 | 1.000 |  |
| Kansas 2016–2024* | c | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 1.928 | 2.413 | 0.920 | 0.998 |  |
| Kansas 2016–2024* | c | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.710 | 1.616 | 0.980 | 0.018 | 0.020 |
| Kansas 2016–2024* | d | corrected | none | -20.000 | -20.000 | 500 | 0 | 0.081 | 3.460 | 0.944 | 1.000 |  |
| Kansas 2016–2024* | d | corrected | none | -10.000 | -10.000 | 500 | 0 | 0.081 | 3.460 | 0.944 | 0.802 |  |
| Kansas 2016–2024* | d | corrected | none | 0.000 | 0.000 | 500 | 0 | 0.081 | 3.460 | 0.944 | 0.032 | 0.056 |
| Kansas 2016–2024* | d | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.464 | 4.094 | 0.928 | 1.000 |  |
| Kansas 2016–2024* | d | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.156 | 4.024 | 0.926 | 0.706 |  |
| Kansas 2016–2024* | d | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.152 | 4.017 | 0.932 | 0.028 | 0.068 |
| Kansas 2016–2024* | d | uncorrected | none | -20.000 | -20.000 | 500 | 0 | 0.081 | 3.460 | 0.944 | 1.000 |  |
| Kansas 2016–2024* | d | uncorrected | none | -10.000 | -10.000 | 500 | 0 | 0.081 | 3.460 | 0.944 | 0.802 |  |
| Kansas 2016–2024* | d | uncorrected | none | 0.000 | 0.000 | 500 | 0 | 0.081 | 3.460 | 0.944 | 0.032 | 0.056 |
| Kansas 2016–2024* | d | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 7.734 | 8.027 | 0.046 | 1.000 |  |
| Kansas 2016–2024* | d | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 3.906 | 4.455 | 0.560 | 0.814 |  |
| Kansas 2016–2024* | d | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.078 | 2.142 | 0.928 | 0.030 | 0.072 |
| SW Nebraska | a | corrected | none | -20.000 | -20.000 | 500 | 0 | 0.322 | 3.726 | 0.870 | 1.000 |  |
| SW Nebraska | a | corrected | none | -10.000 | -10.000 | 500 | 0 | 0.322 | 3.726 | 0.870 | 0.650 |  |
| SW Nebraska | a | corrected | none | 0.000 | 0.000 | 500 | 0 | 0.322 | 3.726 | 0.870 | 0.056 | 0.130 |
| SW Nebraska | a | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.356 | 4.142 | 0.862 | 1.000 |  |
| SW Nebraska | a | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 0.001 | 4.002 | 0.864 | 0.656 |  |
| SW Nebraska | a | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.358 | 3.972 | 0.864 | 0.060 | 0.136 |
| SW Nebraska | a | uncorrected | none | -20.000 | -20.000 | 500 | 0 | 0.322 | 3.726 | 0.870 | 1.000 |  |
| SW Nebraska | a | uncorrected | none | -10.000 | -10.000 | 500 | 0 | 0.322 | 3.726 | 0.870 | 0.650 |  |
| SW Nebraska | a | uncorrected | none | 0.000 | 0.000 | 500 | 0 | 0.322 | 3.726 | 0.870 | 0.056 | 0.130 |
| SW Nebraska | a | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 3.361 | 4.713 | 0.750 | 1.000 |  |
| SW Nebraska | a | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 1.827 | 3.729 | 0.838 | 0.656 |  |
| SW Nebraska | a | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.293 | 3.243 | 0.864 | 0.060 | 0.136 |
| SW Nebraska | c | corrected | none | -20.000 | -20.000 | 500 | 0 | -4.891 | 5.474 | 0.716 | 1.000 |  |
| SW Nebraska | c | corrected | none | -10.000 | -10.000 | 500 | 0 | -4.891 | 5.474 | 0.716 | 1.000 |  |
| SW Nebraska | c | corrected | none | 0.000 | 0.000 | 500 | 0 | -4.891 | 5.474 | 0.716 | 0.284 | 0.284 |
| SW Nebraska | c | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -5.685 | 6.345 | 0.696 | 1.000 |  |
| SW Nebraska | c | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -5.382 | 6.050 | 0.718 | 0.996 |  |
| SW Nebraska | c | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -5.079 | 5.773 | 0.736 | 0.264 | 0.264 |
| SW Nebraska | c | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -4.891 | 5.474 | 0.716 | 1.000 |  |
| SW Nebraska | c | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -4.891 | 5.474 | 0.716 | 1.000 |  |
| SW Nebraska | c | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -4.891 | 5.474 | 0.716 | 0.284 | 0.284 |
| SW Nebraska | c | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -2.515 | 3.439 | 0.886 | 1.000 |  |
| SW Nebraska | c | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -3.438 | 4.145 | 0.830 | 0.998 |  |
| SW Nebraska | c | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -4.361 | 4.933 | 0.736 | 0.264 | 0.264 |
| SW Nebraska | d | corrected | none | -20.000 | -20.000 | 500 | 0 | 0.025 | 4.091 | 0.930 | 1.000 |  |
| SW Nebraska | d | corrected | none | -10.000 | -10.000 | 500 | 0 | 0.025 | 4.091 | 0.930 | 0.570 |  |
| SW Nebraska | d | corrected | none | 0.000 | 0.000 | 500 | 0 | 0.025 | 4.091 | 0.930 | 0.032 | 0.070 |
| SW Nebraska | d | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.735 | 4.650 | 0.936 | 0.990 |  |
| SW Nebraska | d | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.373 | 4.586 | 0.936 | 0.522 |  |
| SW Nebraska | d | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.010 | 4.621 | 0.932 | 0.038 | 0.068 |
| SW Nebraska | d | uncorrected | none | -20.000 | -20.000 | 500 | 0 | 0.025 | 4.091 | 0.930 | 1.000 |  |
| SW Nebraska | d | uncorrected | none | -10.000 | -10.000 | 500 | 0 | 0.025 | 4.091 | 0.930 | 0.570 |  |
| SW Nebraska | d | uncorrected | none | 0.000 | 0.000 | 500 | 0 | 0.025 | 4.091 | 0.930 | 0.032 | 0.070 |
| SW Nebraska | d | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 3.065 | 4.663 | 0.874 | 0.996 |  |
| SW Nebraska | d | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 1.531 | 3.839 | 0.916 | 0.552 |  |
| SW Nebraska | d | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.003 | 3.557 | 0.938 | 0.034 | 0.062 |
| Texas High Plains | a | corrected | none | -20.000 | -20.000 | 500 | 0 | -0.176 | 8.524 | 0.930 | 0.644 |  |
| Texas High Plains | a | corrected | none | -10.000 | -10.000 | 500 | 0 | -0.176 | 8.524 | 0.930 | 0.258 |  |
| Texas High Plains | a | corrected | none | 0.000 | 0.000 | 500 | 0 | -0.176 | 8.524 | 0.930 | 0.044 | 0.070 |
| Texas High Plains | a | corrected | share 0.5 | -20.000 | -20.000 | 490 | 10 | -4.392 | 59.757 | 0.910 | 0.142 |  |
| Texas High Plains | a | corrected | share 0.5 | -10.000 | -10.000 | 490 | 10 | 0.193 | 57.709 | 0.918 | 0.086 |  |
| Texas High Plains | a | corrected | share 0.5 | 0.000 | 0.000 | 490 | 10 | 4.778 | 60.841 | 0.927 | 0.038 | 0.073 |
| Texas High Plains | a | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -0.176 | 8.524 | 0.930 | 0.644 |  |
| Texas High Plains | a | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -0.176 | 8.524 | 0.930 | 0.258 |  |
| Texas High Plains | a | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -0.176 | 8.524 | 0.930 | 0.044 | 0.070 |
| Texas High Plains | a | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 18.079 | 18.314 | 0.000 | 0.146 |  |
| Texas High Plains | a | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 9.076 | 9.532 | 0.126 | 0.088 |  |
| Texas High Plains | a | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.072 | 2.907 | 0.926 | 0.040 | 0.074 |
| Texas High Plains | c | corrected | none | -20.000 | -20.000 | 500 | 0 | -2.747 | 9.998 | 0.996 | 0.350 |  |
| Texas High Plains | c | corrected | none | -10.000 | -10.000 | 500 | 0 | -2.747 | 9.998 | 0.996 | 0.056 |  |
| Texas High Plains | c | corrected | none | 0.000 | 0.000 | 500 | 0 | -2.747 | 9.998 | 0.996 | 0.004 | 0.004 |
| Texas High Plains | c | corrected | share 0.5 | -20.000 | -20.000 | 497 | 3 | -10.358 | 59.281 | 0.934 | 0.148 |  |
| Texas High Plains | c | corrected | share 0.5 | -10.000 | -10.000 | 497 | 3 | -6.457 | 53.383 | 0.938 | 0.060 |  |
| Texas High Plains | c | corrected | share 0.5 | 0.000 | 0.000 | 497 | 3 | -2.555 | 50.260 | 0.936 | 0.038 | 0.064 |
| Texas High Plains | c | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -2.747 | 9.998 | 0.996 | 0.350 |  |
| Texas High Plains | c | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -2.747 | 9.998 | 0.996 | 0.056 |  |
| Texas High Plains | c | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -2.747 | 9.998 | 0.996 | 0.004 | 0.004 |
| Texas High Plains | c | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 17.388 | 17.773 | 0.008 | 0.120 |  |
| Texas High Plains | c | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 8.655 | 9.400 | 0.378 | 0.044 |  |
| Texas High Plains | c | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -0.078 | 3.657 | 0.944 | 0.030 | 0.056 |
| Texas High Plains | d | corrected | none | -20.000 | -20.000 | 500 | 0 | -0.035 | 13.166 | 0.900 | 0.366 |  |
| Texas High Plains | d | corrected | none | -10.000 | -10.000 | 500 | 0 | -0.035 | 13.166 | 0.900 | 0.154 |  |
| Texas High Plains | d | corrected | none | 0.000 | 0.000 | 500 | 0 | -0.035 | 13.166 | 0.900 | 0.042 | 0.100 |
| Texas High Plains | d | corrected | share 0.5 | -20.000 | -20.000 | 489 | 11 | -12.842 | 229.602 | 0.920 | 0.128 |  |
| Texas High Plains | d | corrected | share 0.5 | -10.000 | -10.000 | 489 | 11 | -7.263 | 196.695 | 0.920 | 0.064 |  |
| Texas High Plains | d | corrected | share 0.5 | 0.000 | 0.000 | 489 | 11 | -1.684 | 166.377 | 0.908 | 0.036 | 0.092 |
| Texas High Plains | d | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -0.035 | 13.166 | 0.900 | 0.366 |  |
| Texas High Plains | d | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -0.035 | 13.166 | 0.900 | 0.154 |  |
| Texas High Plains | d | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -0.035 | 13.166 | 0.900 | 0.042 | 0.100 |
| Texas High Plains | d | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 18.029 | 18.424 | 0.004 | 0.110 |  |
| Texas High Plains | d | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 9.025 | 9.787 | 0.306 | 0.066 |  |
| Texas High Plains | d | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.022 | 3.781 | 0.922 | 0.036 | 0.078 |

**Inferences.**

- *Model c is biased under this baseline* (see section 0). Its null rejection: Kansas 2011-15 3.8%, Kansas 2016-24
  1.0%, Nebraska 28.4%, Texas 0.4% (no error). Low rejection in Kansas 2016-24 and Texas means its intervals are
  also too wide there; c is not calibrated in 14 of its 16 corrected runs.
- *Model d is unbiased* without error (|bias| <= 0.2 mm) with coverage 0.90-0.94.
- *Uncorrected estimates are attenuated by thickness error*: at share 0.5 and C = -10 the bias is about +3.5 mm in
  Kansas (a, d), +1.5 to +1.8 mm in Nebraska and about +9 mm in Texas, and coverage drops to 0.13-0.56 in Kansas
  and Texas.
- *The correction restores Kansas and Nebraska* (bias within about 0.5 mm, coverage about 0.93-0.95) but not
  Texas (RMSE 50-200 mm; 10-45 of 500 corrected fits fail at shares 0.5-1.0).
- *Nebraska's 13 county clusters are too few* for honest intervals in the single-group models: null rejection
  13% (a) and 17% (b), coverage 0.87 and 0.83.
- *Kansas thickness errors are large relative to thickness*: 1,100-1,700 cells get negative measured thickness at
  shares 0.25-1.0 (kept as drawn).
- *Condition:* the baseline is model d's fit, so d's structure is the assumed truth; c's bias is what c gives if
  the group-specific county-by-year differences are real, not proof that they are.

### 2.2 Detection brackets, every run, strict calibration rule

Rule (chosen 2026-11-29, before any draw): pass when null any-sign rejection lies inside its 95% Monte Carlo band
around 5% (about 3.1-6.9% with 500 valid draws) and coverage is at least 92.5% at every tested C. Failed brackets
stay in the table and are not quoted as detection limits.

| sample | model | version | case | bracket_80pct | calibrated | null_reject_any | min_coverage | detect_all_C5 | detect_all_C10 | detect_all_C20 | detect_all_C30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | c | corrected | none | <= 5 mm | pass | 0.038 | 0.962 | 0.998 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | corrected | share 0.25 | <= 5 mm | fail | 0.046 | 0.838 | 0.992 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | corrected | share 0.5 | <= 5 mm | fail | 0.048 | 0.844 | 0.990 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | corrected | share 1.0 | <= 5 mm | fail | 0.046 | 0.844 | 0.974 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | uncorrected | none | <= 5 mm | pass | 0.038 | 0.962 | 0.998 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | uncorrected | share 0.25 | <= 5 mm | fail | 0.050 | 0.270 | 0.996 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | uncorrected | share 0.5 | <= 5 mm | fail | 0.046 | 0.008 | 0.990 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | c | uncorrected | share 1.0 | <= 5 mm | fail | 0.048 | 0.000 | 0.980 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | corrected | none | 5-10 mm | pass | 0.066 | 0.934 | 0.640 | 0.998 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | corrected | share 0.25 | 5-10 mm | pass | 0.052 | 0.942 | 0.552 | 0.984 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | corrected | share 0.5 | 5-10 mm | pass | 0.066 | 0.928 | 0.554 | 0.976 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | corrected | share 1.0 | 5-10 mm | pass | 0.060 | 0.926 | 0.468 | 0.954 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | uncorrected | none | 5-10 mm | pass | 0.066 | 0.934 | 0.640 | 0.998 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | uncorrected | share 0.25 | 5-10 mm | fail | 0.060 | 0.000 | 0.626 | 1.000 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | uncorrected | share 0.5 | 5-10 mm | fail | 0.070 | 0.000 | 0.614 | 0.988 | 1.000 | 1.000 |
| Kansas 2011–2015 | d | uncorrected | share 1.0 | 5-10 mm | fail | 0.070 | 0.000 | 0.512 | 0.972 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | corrected | none | 5-10 mm | fail | 0.010 | 0.990 | 0.624 | 1.000 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | corrected | share 0.25 | 5-10 mm | fail | 0.020 | 0.936 | 0.602 | 1.000 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | corrected | share 0.5 | 5-10 mm | fail | 0.020 | 0.936 | 0.568 | 0.994 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | corrected | share 1.0 | 5-10 mm | fail | 0.024 | 0.934 | 0.540 | 0.990 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | uncorrected | none | 5-10 mm | fail | 0.010 | 0.990 | 0.624 | 1.000 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | uncorrected | share 0.25 | 5-10 mm | fail | 0.018 | 0.200 | 0.648 | 1.000 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | uncorrected | share 0.5 | 5-10 mm | fail | 0.020 | 0.016 | 0.616 | 0.998 | 1.000 | 1.000 |
| Kansas 2016–2024* | c | uncorrected | share 1.0 | 5-10 mm | fail | 0.024 | 0.000 | 0.566 | 0.992 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | corrected | none | 5-10 mm | pass | 0.056 | 0.944 | 0.298 | 0.802 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | corrected | share 0.25 | 10-20 mm | pass | 0.066 | 0.932 | 0.298 | 0.744 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | corrected | share 0.5 | 10-20 mm | pass | 0.068 | 0.926 | 0.248 | 0.706 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | corrected | share 1.0 | 10-20 mm | pass | 0.056 | 0.940 | 0.216 | 0.676 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | uncorrected | none | 5-10 mm | pass | 0.056 | 0.944 | 0.298 | 0.802 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | uncorrected | share 0.25 | 5-10 mm | fail | 0.062 | 0.008 | 0.330 | 0.840 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | uncorrected | share 0.5 | 5-10 mm | fail | 0.072 | 0.000 | 0.288 | 0.814 | 1.000 | 1.000 |
| Kansas 2016–2024* | d | uncorrected | share 1.0 | 10-20 mm | fail | 0.060 | 0.000 | 0.248 | 0.746 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | none | <= 5 mm | fail | 0.284 | 0.716 | 0.916 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | share 0.25 | <= 5 mm | fail | 0.272 | 0.694 | 0.876 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | share 0.5 | <= 5 mm | fail | 0.264 | 0.676 | 0.858 | 0.996 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | share 1.0 | <= 5 mm | fail | 0.256 | 0.634 | 0.810 | 0.998 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | none | <= 5 mm | fail | 0.284 | 0.716 | 0.916 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | share 0.25 | <= 5 mm | fail | 0.274 | 0.726 | 0.884 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | share 0.5 | <= 5 mm | fail | 0.264 | 0.736 | 0.868 | 0.998 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | share 1.0 | <= 5 mm | fail | 0.256 | 0.744 | 0.832 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | d | corrected | none | 10-20 mm | fail | 0.070 | 0.930 | 0.202 | 0.570 | 1.000 | 1.000 |
| SW Nebraska | d | corrected | share 0.25 | 10-20 mm | pass | 0.066 | 0.934 | 0.188 | 0.532 | 0.998 | 1.000 |
| SW Nebraska | d | corrected | share 0.5 | 10-20 mm | pass | 0.068 | 0.932 | 0.192 | 0.522 | 0.990 | 1.000 |
| SW Nebraska | d | corrected | share 1.0 | 10-20 mm | fail | 0.086 | 0.902 | 0.160 | 0.476 | 0.978 | 1.000 |
| SW Nebraska | d | uncorrected | none | 10-20 mm | fail | 0.070 | 0.930 | 0.202 | 0.570 | 1.000 | 1.000 |
| SW Nebraska | d | uncorrected | share 0.25 | 10-20 mm | fail | 0.058 | 0.894 | 0.194 | 0.558 | 1.000 | 1.000 |
| SW Nebraska | d | uncorrected | share 0.5 | 10-20 mm | fail | 0.062 | 0.792 | 0.198 | 0.552 | 0.996 | 1.000 |
| SW Nebraska | d | uncorrected | share 1.0 | 10-20 mm | fail | 0.080 | 0.462 | 0.166 | 0.530 | 0.994 | 1.000 |
| Texas High Plains | c | corrected | none | > 30 mm | fail | 0.004 | 0.996 | 0.014 | 0.056 | 0.350 | 0.752 |
| Texas High Plains | c | corrected | share 0.25 | > 30 mm | pass | 0.054 | 0.936 | 0.046 | 0.064 | 0.150 | 0.254 |
| Texas High Plains | c | corrected | share 0.5 | > 30 mm | fail | 0.064 | 0.915 | 0.044 | 0.060 | 0.148 | 0.236 |
| Texas High Plains | c | corrected | share 1.0 | > 30 mm | fail | 0.062 | 0.899 | 0.042 | 0.058 | 0.098 | 0.156 |
| Texas High Plains | c | uncorrected | none | > 30 mm | fail | 0.004 | 0.996 | 0.014 | 0.056 | 0.350 | 0.752 |
| Texas High Plains | c | uncorrected | share 0.25 | > 30 mm | fail | 0.054 | 0.000 | 0.036 | 0.056 | 0.106 | 0.188 |
| Texas High Plains | c | uncorrected | share 0.5 | > 30 mm | fail | 0.056 | 0.000 | 0.036 | 0.044 | 0.120 | 0.178 |
| Texas High Plains | c | uncorrected | share 1.0 | > 30 mm | fail | 0.062 | 0.000 | 0.044 | 0.056 | 0.088 | 0.140 |
| Texas High Plains | d | corrected | none | > 30 mm | fail | 0.100 | 0.900 | 0.082 | 0.154 | 0.366 | 0.630 |
| Texas High Plains | d | corrected | share 0.25 | > 30 mm | fail | 0.076 | 0.910 | 0.044 | 0.072 | 0.118 | 0.204 |
| Texas High Plains | d | corrected | share 0.5 | > 30 mm | fail | 0.092 | 0.908 | 0.050 | 0.064 | 0.128 | 0.192 |
| Texas High Plains | d | corrected | share 1.0 | > 30 mm | fail | 0.075 | 0.897 | 0.050 | 0.062 | 0.080 | 0.116 |
| Texas High Plains | d | uncorrected | none | > 30 mm | fail | 0.100 | 0.900 | 0.082 | 0.154 | 0.366 | 0.630 |
| Texas High Plains | d | uncorrected | share 0.25 | > 30 mm | fail | 0.076 | 0.000 | 0.052 | 0.072 | 0.120 | 0.168 |
| Texas High Plains | d | uncorrected | share 0.5 | > 30 mm | fail | 0.078 | 0.000 | 0.044 | 0.066 | 0.110 | 0.160 |
| Texas High Plains | d | uncorrected | share 1.0 | > 30 mm | fail | 0.074 | 0.000 | 0.048 | 0.062 | 0.078 | 0.114 |

### 2.3 Supporting evidence audit (Table S4; `replication/support_audit.py`, `task2_support/`)

Checked against the Nov27 rules. **Findings:**

- **Zeros.** The KGS points-of-diversion table holds no blanks: every point-year has a number, and about 62% of
  point-years are 0 acre-feet on 0 acres. A reported zero therefore cannot be told from a missing report in this
  table. The 2026-11-25 WIMAS models dropped every zero-use unit-year (50,072); the Nov27 rule keeps reported zeros
  in the withdrawal and acreage models. Refitted with zeros kept (assuming each 0 is a reported zero; Kansas
  requires annual reports), the withdrawal contrast strengthens from -4.92 to -8.27 acre-feet per unit (20 m minus
  70 m, per 200 mm deficit; both intervals below zero), because thin-aquifer units more often report no use in
  drought. Applied depth is unchanged (-2.64 against -2.71 mm; includes zero), as it is defined only on positive
  acres. Corn units: no thickness effect under either rule.
- **Applied depth formula** is as required: withdrawal / that year's positive reported acres x 304.8 mm, undefined
  at zero acres (`wimas_panel.py`); 272 unit-years above 1,000 mm are screened from the depth model only.
- **Linkage.** 21,205 units (points joined by shared rights); 14,138 with all points in one quarter section;
  5,615 linked points are absent from the use table. Of 11,728 active one-cell units, 3,331 (28%) report more
  acres than their quarter section holds (856 more than twice): a diversion point's cell is not its place of use.
  In the 50-unit hand check, 35 were consistent with mapped irrigation, 9 had acres differing from the map and 6
  were not on mapped irrigation.
- **Populations and denominators** of the retention/prevalence results are listed below; every share is a share
  of selected cells or units, not a cropland-area fraction.
- **Pumping-ET associations** (WIMAS (b)-(d)) remain exploratory: annual pumping and July-August ET do not
  identify irrigation efficiency.

WIMAS task 11 under the two zero rules (uncorrected; outcome units):

| zero_rule | sample | outcome | outcome_mean | contrast | lo | hi | n | units | counties | zero_unit_years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| zeros kept | all units | acres_share | 0.840 | 0.012 | 0.003 | 0.021 | 189410 | 14570 | 37 | 11467 |
| zeros kept | all units | af | 165.389 | -8.271 | -12.865 | -3.677 | 221234 | 17018 | 37 | 43388 |
| zeros kept | all units | depth_mm | 337.848 | -2.639 | -8.164 | 2.886 | 177719 | 14568 | 37 | 126 |
| zeros kept | corn units | acres_share | 0.903 | 0.003 | -0.002 | 0.007 | 73515 | 5655 | 37 | 919 |
| zeros kept | corn units | af | 223.058 | -1.988 | -7.835 | 3.859 | 74906 | 5762 | 37 | 2327 |
| zeros kept | corn units | depth_mm | 368.971 | -0.698 | -6.524 | 5.127 | 72545 | 5655 | 37 | 25 |
| zeros dropped | all units | acres_share | 0.894 | 0.001 | -0.001 | 0.003 | 177593 | 14560 | 37 | 0 |
| zeros dropped | all units | af | 205.702 | -4.924 | -8.451 | -1.396 | 177593 | 14560 | 37 | 0 |
| zeros dropped | all units | depth_mm | 338.088 | -2.709 | -8.091 | 2.674 | 177593 | 14560 | 37 | 0 |
| zeros dropped | corn units | acres_share | 0.915 | -0.001 | -0.004 | 0.002 | 72520 | 5654 | 37 | 0 |
| zeros dropped | corn units | af | 230.090 | -1.789 | -8.002 | 4.423 | 72520 | 5654 | 37 | 0 |
| zeros dropped | corn units | depth_mm | 369.099 | -0.818 | -6.465 | 4.829 | 72520 | 5654 | 37 | 0 |

Linkage counts:

| step | n |
| --- | --- |
| link rows, 37 study counties | 48783 |
| IRR, groundwater, A/V right-point pairs | 48030 |
| points serving more than one right | 7609 |
| units | 21205 |
| duplicate point records (dropped, all copies) | 0 |
| linked points found in the use table | 32565 |
| linked points NOT in the use table | 5615 |
| units with a clear one-cell link | 14138 |
| units with thickness | 17018 |
| corn units | 5862 |
| unit-years flagged: missing | 0 |
| unit-years flagged: zero_use | 50072 |
| unit-years flagged: use_no_acres | 35 |
| unit-years flagged: depth_gt_1000 | 272 |
| clear-link units with any reported acres > 0 | 11728 |
| ... largest reported acres above the linked quarter section's area | 3331 |
| ... above 2 x the quarter section's area | 856 |
| median largest reported acres, active clear-link units | 130 |
| median quarter-section area (acres) | 160 |
| 50-unit hand check: consistent | 35 |
| 50-unit hand check: acres differ from map | 9 |
| 50-unit hand check: not on mapped irrigation | 6 |

Populations, endpoints and denominators:

| result | population | denominator_unit | n | endpoint | note |
| --- | --- | --- | --- | --- | --- |
| extensive drought (a), LANID | cells irrigated (LANID, D04 share) in each of 2011-2013, with thickness | cell | 11862 | irrigated in year t, 2014-2020 (pp of cells) | share of selected cells, not a cropland-area fraction |
| extensive drought (b), WIMAS | WIMAS units reporting acres > 0 in each of 2011-2013, with thickness and a cell location | unit (points of diversion joined by shared rights) | 13532 | acres > 0 in year t, 2014-2023 (pp of units) | a reported 0 counts as not irrigated; a missing report cannot be told from 0 in the KGS table |
| extensive margin 2011-2020 S1 | baseline cropland cells of the 2016-2020 analysis (cell-years 2011-2020, A bins) | cell-year | 533731 | share of cells irrigated (LANID), % | share of selected cells, not a cropland-area fraction; within-county effects relative to the 0-10 m bin |
| extensive margin 2011-2020 S2 | cohort F: cells irrigated in >= 4 of 2006-2010, maps agreeing, not surface-water served | cell-year | 133985 | share of cohort F cells still irrigated, % | share of selected cells, not a cropland-area fraction; within-county effects relative to the 0-10 m bin |

## 3. Whole-High-Plains extension: screening (steps 4.1-4.2; Figure 1; `extension/screen.csv`)

No ET-thickness result of any new county has been examined. Every county overlapping the aquifer was screened on
ET coverage, wells for thickness validation (>= 2 readings 2016-2024), LANID-irrigated area below 30 m and above
50 m (Haacker 2015 thickness), and irrigation-source records. Thresholds are PROPOSED, not decided (>= 10 wells,
>= 10 km2 thin and thick irrigated). **43 non-study counties pass the proposed screen:** Nebraska 13 with ET on
disk and 23 after the extension export; Colorado 3 and Oklahoma 4 with ET on disk. Kansas's 19 non-study counties
fail only because the merged well file holds USGS wells alone there (median 0 wells); KGS water levels would change
that. New Mexico, Wyoming and South Dakota counties fail on wells or thickness contrast.

| STATEFP | et_status | counties | aquifer_km2 | wells | irr_below30_km2 | irr_above50_km2 | pass_proposed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 08 | export ready | 3 | 1129 | 0 | 35 | 0 | 0 |
| 08 | on disk | 13 | 33361 | 260 | 2832 | 564 | 3 |
| 20 | on disk | 19 | 10441 | 1 | 795 | 7 | 0 |
| 31 | export ready | 34 | 52897 | 3594 | 5210 | 6227 | 23 |
| 31 | on disk | 37 | 77533 | 4722 | 3026 | 12795 | 13 |
| 35 | export ready | 4 | 896 | 0 | 0 | 0 | 0 |
| 35 | on disk | 6 | 23220 | 238 | 1599 | 1 | 0 |
| 40 | on disk | 9 | 19164 | 130 | 621 | 1002 | 4 |
| 46 | export ready | 7 | 12551 | 124 | 59 | 78 | 0 |
| 56 | export ready | 6 | 20962 | 6 | 1242 | 152 | 0 |

## 4. Earlier exploratory analyses of this period (28-29 November; numbers from their own outputs)

- **Drought timing** (`replication/drought_timing.py`; results `replication/drought_timing/`): irrigated ET in
  Kansas 2011-15 rose in June-July of dry seasons (+16, +18 mm) and fell below normal by September (-20 mm); in
  Texas irrigated ET fell with rainfed ET from July (extra ET about 0 after June); no decline of extra ET per
  100 mm deficit from the first to later dry seasons (Kansas 2011-15 20.8 vs 23.4; Nebraska 18.2 vs 27.8).
- **Rainfed cropland, shallow vs deep water table**: no groundwater signal (gaps within about +-5 mm).
- **Natural vegetation near wells** (`replication/natural_spell.py`; `results/natural_vegetation_buffer/`): SW
  Nebraska shows a buffer that rises and plateaus through a dry spell (+1, +9, +12, +15 mm at 0, 1, 2, 3+ months;
  2022 +6, +14, +15, +15); shallow-site ET falls about 13 mm and holds while deep sites keep falling; Texas none;
  Kansas not testable (too few deep wells in the merged well file).
- **GDE thickness** (`replication/gde_thickness.py`; `results/gde_thickness/`): no consistent effect of aquifer
  thickness on ET of groundwater-dependent vegetation at fixed depth (ECOSTRESS +0.03 mm/day per 100 m at 0-2 m
  only; SSEBop mostly negative, thin-aquifer GDEs being high-ET edge valleys; OpenET 30 m not significant).

## 5. Still to do (from the Nov27 plan)

- Extension step 4.3 (needs the analyst's yes per item): run the OpenET export (19 tiles, May-Sep 2016-2024, about
  31 GB; `Colab notebooks/OpenET_v2_1_HP_extension.ipynb`); fix the screening thresholds; download for the
  qualifying regions: Nebraska irrigation-source and pumping-limit (NRD) records, Colorado CDSS and well levels,
  Oklahoma OWRB levels and permits, KGS water levels for Kansas, PLSS sections outside KS/NE/TX
  (`pilot/extension_downloads.md`). Step 4.4: cells, thickness (kriging test), then the frozen models a-d.
- Task 3: Figures S1-S3, Tables S1, S2, captions and the editable docx.

