# Nov27 plan: results and inferences (living record)

Built by `report_builders/nov27_report.py` from the result CSVs (tables are generated, numbers are never typed
by hand); rebuild after any rerun. Plan: `06_Aquifer Thickness and Evapotranspiration_Nov27.docx`. Status of the
work (2026-12-01): Tasks 1-3 complete, including the Task 2 supporting-evidence audit and the Task 1 extension
(Nebraska extension and NE Colorado: own rows in Tables 1-2 and Figures 2, 3, S1, never pooled; section 3b).
All of this is exploratory follow-up, recorded in `pilot/analysis_plan.md` section 10 (rows of 2026-11-29 on).

## 0. The headline in plain words

1. **Model c's between-group contrast is not trustworthy in this design.** The recovery simulation (Task 2), whose
   baseline keeps the data's own group-specific county-by-year differences, shows model c reporting an effect when
   none was planted: bias -1.6 mm (Kansas 2011-15), -1.0 (Kansas 2016-24), -4.2 (SW Nebraska), -2.7 (Texas). The
   observed Nebraska c contrast (-4.82 mm) is the same size as that bias. Null rejection of c reaches 30% in
   Nebraska.
2. **Model d, which gives each group its own county-by-year effects, behaves well** (bias within 0.2 mm without
   thickness error, coverage 0.90-0.97) and finds no between-group thickness effect: pooled d -1.20 mm
   [-4.52, 2.13] against pooled c -3.06 mm [-5.65, -0.47].
3. **Thickness error weakens uncorrected estimates by about 35% in Kansas and about 90% in Texas** (share 0.5);
   the correction restores them in Kansas and Nebraska and is unstable in Texas.
4. **Power (model d, corrected, strict calibration rule):** Kansas 2011-15 detects 5-10 mm (pass in every error
   case); Kansas 2016-24 5-10 mm without error, 10-20 mm with error (pass); Nebraska 10-20 mm (pass at share
   0.5 only); Texas cannot detect even 30 mm (fail everywhere). So the Kansas null for model d is an
   informative null: an effect of 10 mm or more would very likely have been seen.
5. **Group-specific slopes are negative in every sample** (cohort slope a: -2.34, -5.66, -7.62, -5.75 mm;
   rainfed slope b: -0.74, -4.68, -16.89, -3.96), and are similar between the groups. Thinner aquifer goes with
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
Nebraska is the opposite: thick cohort cells (median 86 m; 5,647 above 50 m) but few below 30 m (343).

Table 1. *Kansas 2016–24 exploratory. †Extension (step 4.4), not pooled; NE Colorado descriptive (G = 2).

| sample | et | years | cohort_cells | rainfed_cells | cell_years | dry_county_years | excluded_cohort_cell_years | excluded_rainfed_cell_years | cohort_thk_p10_p50_p90 | cohort_below30_above50 | rainfed_below30_above50 | thk_se_p50_m_cohort_rainfed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | OpenET v2.0 | 2011–2015 | 8352 | 12618 | 101271 | 56 | 2940 | 26209 | 15 / 40 / 85 | 2682 / 3016 | 8494 / 1205 | 11.9 / 11.8 |
| SW Nebraska | OpenET v2.1 | 2016–2024 | 6743 | 2325 | 73785 | 35 | 7125 | 4545 | 42 / 86 / 167 | 343 / 5647 | 895 / 813 | 8.6 / 7.6 |
| Texas High Plains | OpenET v2.1 | 2016–2024 | 3522 | 4027 | 26510 | 51 | 113237 | 60575 | 12 / 17 / 40 | 3125 / 229 | 3529 / 81 | 14.0 / 13.9 |
| Kansas 2016–2024* | OpenET v2.1 | 2016–2024 | 7583 | 12576 | 171708 | 96 | 5950 | 46964 | 15 / 38 / 81 | 2647 / 2534 | 8683 / 970 | 11.8 / 11.7 |
| Nebraska extension† | OpenET v2.1 | 2016–2024 | 11955 | 1824 | 116936 | 80 | 22439 | 6794 | 32 / 62 / 97 | 1001 / 8574 | 813 / 670 | 10.9 / 9.9 |
| NE Colorado† | OpenET v2.1 | 2016–2024 | 1532 | 932 | 21894 | 6 | 855 | 19182 | 20 / 45 / 71 | 385 / 676 | 702 / 11 | 9.6 / 9.5 |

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
| sw_nebraska | cohort | 3 | thickness usable (not poor, D25) | 54984 | 6936 |
| sw_nebraska | cohort | 4 | with deficit, limit and all controls | 54984 | 0 |
| sw_nebraska | cohort | 5 | with valid whole-cell July-August ET (W) | 54795 | 189 |
| sw_nebraska | rainfed | 1 | cohort/rainfed cell-years in the panel years | 23535 | 0 |
| sw_nebraska | rainfed | 2 | with a thickness estimate | 23535 | 0 |
| sw_nebraska | rainfed | 3 | thickness usable (not poor, D25) | 19196 | 4339 |
| sw_nebraska | rainfed | 4 | with deficit, limit and all controls | 19196 | 0 |
| sw_nebraska | rainfed | 5 | with valid whole-cell July-August ET (W) | 18990 | 206 |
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
| colorado_ext | cohort | 1 | cohort/rainfed cell-years in the panel years | 14580 | 0 |
| colorado_ext | cohort | 2 | with a thickness estimate | 14580 | 0 |
| colorado_ext | cohort | 3 | thickness usable (not poor, D25) | 13725 | 855 |
| colorado_ext | cohort | 4 | with deficit, limit and all controls | 13725 | 0 |
| colorado_ext | cohort | 5 | with valid whole-cell July-August ET (W) | 13725 | 0 |
| colorado_ext | rainfed | 1 | cohort/rainfed cell-years in the panel years | 27351 | 0 |
| colorado_ext | rainfed | 2 | with a thickness estimate | 27351 | 0 |
| colorado_ext | rainfed | 3 | thickness usable (not poor, D25) | 8169 | 19182 |
| colorado_ext | rainfed | 4 | with deficit, limit and all controls | 8169 | 0 |
| colorado_ext | rainfed | 5 | with valid whole-cell July-August ET (W) | 8169 | 0 |
| nebraska_ext | cohort | 1 | cohort/rainfed cell-years in the panel years | 123777 | 0 |
| nebraska_ext | cohort | 2 | with a thickness estimate | 123777 | 0 |
| nebraska_ext | cohort | 3 | thickness usable (not poor, D25) | 101731 | 22046 |
| nebraska_ext | cohort | 4 | with deficit, limit and all controls | 101731 | 0 |
| nebraska_ext | cohort | 5 | with valid whole-cell July-August ET (W) | 101338 | 393 |
| nebraska_ext | rainfed | 1 | cohort/rainfed cell-years in the panel years | 22392 | 0 |
| nebraska_ext | rainfed | 2 | with a thickness estimate | 22392 | 0 |
| nebraska_ext | rainfed | 3 | thickness usable (not poor, D25) | 15598 | 6794 |
| nebraska_ext | rainfed | 4 | with deficit, limit and all controls | 15598 | 0 |
| nebraska_ext | rainfed | 5 | with valid whole-cell July-August ET (W) | 15598 | 0 |

### 1.2 Models a-d (Table 2)

Contrast: July-August ET of a 20 m cell minus a 70 m cell, per 200 mm more seasonal deficit (mm); negative = thin
aquifer loses more ET in drought. Fixest-type standard errors, county clusters, t(G - 1).
Model c reproduces the earlier completed Option B (Kansas 2011-15 -2.32, Texas +2.59; Nebraska -4.79 before the
2026-12-02 well fix, -4.82 after it, the fix restoring 2024). In model d
the group-specific slopes equal models a and b exactly (each group gets its own county-by-year effects), and the
between-group contrast shrinks towards zero (Kansas 2011-15 -1.59, Nebraska -0.98, Texas +9.26, Kansas 2016-24
-1.79; all intervals include zero). Absorbed terms: D x Irr in model d (all samples), limit and limit x Irr in
Nebraska (constant within cells), limit in a and b for Nebraska and in a for Texas, limit x Irr in Texas d.

**Inference.** Most of model c's between-group difference comes from irrigated and rainfed cells in the same
county responding differently in the same year, not from thickness. Once that is absorbed (model d), there is no
evidence that thickness matters more for irrigated than for rainfed cells.

Corrected estimates (share 0.5) move away from zero as expected (Kansas 2011-15 a -5.47, c -2.64; Nebraska a -7.12,
c -5.35); Texas has no corrected rows (S - G not positive definite, and the plan's section 7 rule). In Kansas
2016-24 the corrected d between-group contrast is unstable (+451.71 mm, interval -287 to 1191): S - G is close to
singular there; do not interpret it.

Table 2 (uncorrected and corrected share 0.5; fixest SE). *Kansas 2016–24 exploratory. †Extension (step 4.4), not pooled; NE Colorado descriptive (G = 2).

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
| SW Nebraska | a | cohort slope | uncorrected | -5.66 | 2.05 | -10.13 | -1.19 | 13 | 54795 |
| SW Nebraska | a | cohort slope | corrected (share 0.5) | -7.12 | 2.58 | -12.75 | -1.49 | 13 | 54795 |
| SW Nebraska | b | rainfed slope | uncorrected | -4.68 | 3.62 | -12.56 | 3.20 | 13 | 18990 |
| SW Nebraska | c | between groups (cohort minus rainfed) | uncorrected | -4.82 | 2.34 | -9.92 | 0.28 | 13 | 73785 |
| SW Nebraska | c | rainfed slope | uncorrected | -1.95 | 3.24 | -9.01 | 5.10 | 13 | 73785 |
| SW Nebraska | c | cohort slope | uncorrected | -6.77 | 2.46 | -12.14 | -1.40 | 13 | 73785 |
| SW Nebraska | c | between groups (cohort minus rainfed) | corrected (share 0.5) | -5.35 | 2.80 | -11.46 | 0.76 | 13 | 73785 |
| SW Nebraska | c | rainfed slope | corrected (share 0.5) | -3.00 | 4.23 | -12.22 | 6.23 | 13 | 73785 |
| SW Nebraska | c | cohort slope | corrected (share 0.5) | -8.35 | 3.14 | -15.19 | -1.51 | 13 | 73785 |
| SW Nebraska | d | between groups (cohort minus rainfed) | uncorrected | -0.98 | 3.01 | -7.54 | 5.58 | 13 | 73785 |
| SW Nebraska | d | rainfed slope | uncorrected | -4.68 | 3.62 | -12.56 | 3.20 | 13 | 73785 |
| SW Nebraska | d | cohort slope | uncorrected | -5.66 | 2.05 | -10.13 | -1.19 | 13 | 73785 |
| SW Nebraska | d | between groups (cohort minus rainfed) | corrected (share 0.5) | -0.62 | 4.17 | -9.69 | 8.46 | 13 | 73785 |
| SW Nebraska | d | rainfed slope | corrected (share 0.5) | -6.47 | 5.00 | -17.36 | 4.43 | 13 | 73785 |
| SW Nebraska | d | cohort slope | corrected (share 0.5) | -7.08 | 2.57 | -12.68 | -1.48 | 13 | 73785 |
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
| NE Colorado† | a | cohort slope | uncorrected | -10.72 | 1.41 | -28.67 | 7.22 | 2 | 13725 |
| NE Colorado† | a | cohort slope | corrected (share 0.5) | -15.67 | 2.06 | -41.89 | 10.55 | 2 | 13725 |
| NE Colorado† | b | rainfed slope | uncorrected | 4.18 | 10.09 | -124.04 | 132.40 | 2 | 8169 |
| NE Colorado† | c | between groups (cohort minus rainfed) | uncorrected | -12.59 | 7.65 | -109.80 | 84.62 | 2 | 21894 |
| NE Colorado† | c | rainfed slope | uncorrected | 0.37 | 9.43 | -119.45 | 120.18 | 2 | 21894 |
| NE Colorado† | c | cohort slope | uncorrected | -12.22 | 1.78 | -34.83 | 10.38 | 2 | 21894 |
| NE Colorado† | d | between groups (cohort minus rainfed) | uncorrected | -14.90 | 8.68 | -125.17 | 95.37 | 2 | 21894 |
| NE Colorado† | d | rainfed slope | uncorrected | 4.18 | 10.09 | -124.04 | 132.40 | 2 | 21894 |
| NE Colorado† | d | cohort slope | uncorrected | -10.72 | 1.41 | -28.67 | 7.22 | 2 | 21894 |
| NE Colorado† | d | between groups (cohort minus rainfed) | corrected (share 0.5) | -77.15 | 146.14 | -1934.04 | 1779.74 | 2 | 21894 |
| NE Colorado† | d | rainfed slope | corrected (share 0.5) | 61.35 | 148.22 | -1821.98 | 1944.68 | 2 | 21894 |
| NE Colorado† | d | cohort slope | corrected (share 0.5) | -15.80 | 2.08 | -42.24 | 10.64 | 2 | 21894 |
| Nebraska extension† | a | cohort slope | uncorrected | 0.06 | 1.40 | -2.81 | 2.92 | 32 | 101338 |
| Nebraska extension† | a | cohort slope | corrected (share 0.5) | 0.11 | 2.72 | -5.44 | 5.66 | 32 | 101338 |
| Nebraska extension† | b | rainfed slope | uncorrected | 1.46 | 1.39 | -1.83 | 4.75 | 8 | 15598 |
| Nebraska extension† | c | between groups (cohort minus rainfed) | uncorrected | -1.34 | 1.85 | -5.12 | 2.43 | 32 | 116936 |
| Nebraska extension† | c | rainfed slope | uncorrected | 1.47 | 1.36 | -1.30 | 4.23 | 32 | 116936 |
| Nebraska extension† | c | cohort slope | uncorrected | 0.12 | 1.37 | -2.67 | 2.92 | 32 | 116936 |
| Nebraska extension† | c | between groups (cohort minus rainfed) | corrected (share 0.5) | -1.54 | 2.87 | -7.40 | 4.32 | 32 | 116936 |
| Nebraska extension† | c | rainfed slope | corrected (share 0.5) | 1.79 | 1.66 | -1.59 | 5.17 | 32 | 116936 |
| Nebraska extension† | c | cohort slope | corrected (share 0.5) | 0.25 | 2.59 | -5.03 | 5.53 | 32 | 116936 |
| Nebraska extension† | d | between groups (cohort minus rainfed) | uncorrected | -1.40 | 1.92 | -5.31 | 2.51 | 32 | 116936 |
| Nebraska extension† | d | rainfed slope | uncorrected | 1.46 | 1.32 | -1.24 | 4.16 | 32 | 116936 |
| Nebraska extension† | d | cohort slope | uncorrected | 0.06 | 1.40 | -2.81 | 2.92 | 32 | 116936 |
| Nebraska extension† | d | between groups (cohort minus rainfed) | corrected (share 0.5) | -1.68 | 3.14 | -8.09 | 4.72 | 32 | 116936 |
| Nebraska extension† | d | rainfed slope | corrected (share 0.5) | 1.80 | 1.63 | -1.53 | 5.12 | 32 | 116936 |
| Nebraska extension† | d | cohort slope | corrected (share 0.5) | 0.11 | 2.71 | -5.41 | 5.64 | 32 | 116936 |

Model rows and absorbed terms:

| sample | model | n | cells | counties | absorbed_dropped |
| --- | --- | --- | --- | --- | --- |
| kansas_2011_2015 | a | 40285 | 8352 | 37 | none |
| kansas_2011_2015 | b | 60986 | 12618 | 37 | none |
| kansas_2011_2015 | c | 101271 | 20970 | 37 | none |
| kansas_2011_2015 | d | 101271 | 20970 | 37 | D_Irr |
| sw_nebraska | a | 54795 | 6743 | 13 | limit |
| sw_nebraska | b | 18990 | 2325 | 13 | limit |
| sw_nebraska | c | 73785 | 9068 | 13 | limit limit_Irr |
| sw_nebraska | d | 73785 | 9068 | 13 | limit limit_Irr D_Irr |
| texas_high_plains | a | 11206 | 3522 | 29 | limit |
| texas_high_plains | b | 15304 | 4027 | 35 | none |
| texas_high_plains | c | 26510 | 7549 | 36 | none |
| texas_high_plains | d | 26510 | 7549 | 36 | limit_Irr D_Irr |
| kansas_2016_2024 | a | 64610 | 7583 | 37 | none |
| kansas_2016_2024 | b | 107098 | 12576 | 37 | none |
| kansas_2016_2024 | c | 171708 | 20159 | 37 | none |
| kansas_2016_2024 | d | 171708 | 20159 | 37 | D_Irr |
| colorado_ext | a | 13725 | 1532 | 2 | limit limit_D |
| colorado_ext | b | 8169 | 932 | 2 | limit limit_D |
| colorado_ext | c | 21894 | 2464 | 2 | limit limit_D limit_Irr |
| colorado_ext | d | 21894 | 2464 | 2 | limit limit_D limit_Irr limit_D_Irr D_Irr |
| nebraska_ext | a | 101338 | 11955 | 32 | limit |
| nebraska_ext | b | 15598 | 1824 | 8 | limit limit_D |
| nebraska_ext | c | 116936 | 13779 | 32 | limit limit_Irr |
| nebraska_ext | d | 116936 | 13779 | 32 | limit limit_Irr D_Irr |

Pooled c and d (three confirmatory samples; weights; leave one region out):

| model | effect | left_out | contrast_mm | lo_mm | hi_mm | weight_kansas_2011_2015 | weight_sw_nebraska | weight_texas_high_plains |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c | between groups (cohort minus rainfed) | none | -3.06 | -5.65 | -0.47 | 0.67 | 0.32 | 0.01 |
| c | between groups (cohort minus rainfed) | kansas_2011_2015 | -4.57 | -9.08 | -0.06 |  | 0.97 | 0.03 |
| c | between groups (cohort minus rainfed) | sw_nebraska | -2.24 | -5.38 | 0.90 | 0.98 |  | 0.02 |
| c | between groups (cohort minus rainfed) | texas_high_plains | -3.13 | -5.73 | -0.52 | 0.68 | 0.32 |  |
| c | cohort slope | none | -4.37 | -6.95 | -1.80 | 0.69 | 0.28 | 0.02 |
| c | cohort slope | kansas_2011_2015 | -7.25 | -11.88 | -2.61 |  | 0.92 | 0.08 |
| c | cohort slope | sw_nebraska | -3.42 | -6.47 | -0.37 | 0.97 |  | 0.03 |
| c | cohort slope | texas_high_plains | -4.16 | -6.77 | -1.55 | 0.71 | 0.29 |  |
| c | rainfed slope | none | -1.28 | -3.67 | 1.11 | 0.83 | 0.14 | 0.02 |
| c | rainfed slope | kansas_2011_2015 | -3.89 | -9.76 | 1.98 |  | 0.86 | 0.14 |
| c | rainfed slope | sw_nebraska | -1.17 | -3.75 | 1.41 | 0.97 |  | 0.03 |
| c | rainfed slope | texas_high_plains | -0.94 | -3.36 | 1.48 | 0.85 | 0.15 |  |
| d | between groups (cohort minus rainfed) | none | -1.20 | -4.52 | 2.13 | 0.66 | 0.32 | 0.02 |
| d | between groups (cohort minus rainfed) | kansas_2011_2015 | -0.41 | -6.14 | 5.33 |  | 0.94 | 0.06 |
| d | between groups (cohort minus rainfed) | sw_nebraska | -1.30 | -5.32 | 2.73 | 0.97 |  | 0.03 |
| d | between groups (cohort minus rainfed) | texas_high_plains | -1.40 | -4.75 | 1.96 | 0.68 | 0.32 |  |
| d | cohort slope | none | -3.51 | -5.77 | -1.25 | 0.66 | 0.31 | 0.02 |
| d | cohort slope | kansas_2011_2015 | -5.80 | -9.68 | -1.92 |  | 0.93 | 0.07 |
| d | cohort slope | sw_nebraska | -2.52 | -5.25 | 0.20 | 0.97 |  | 0.03 |
| d | cohort slope | texas_high_plains | -3.41 | -5.69 | -1.13 | 0.68 | 0.32 |  |
| d | rainfed slope | none | -2.02 | -5.12 | 1.07 | 0.78 | 0.19 | 0.03 |
| d | rainfed slope | kansas_2011_2015 | -6.47 | -13.02 | 0.09 |  | 0.85 | 0.15 |
| d | rainfed slope | sw_nebraska | -1.40 | -4.84 | 2.04 | 0.96 |  | 0.04 |
| d | rainfed slope | texas_high_plains | -1.52 | -4.67 | 1.63 | 0.80 | 0.20 |  |

### 1.3 Whole cell (W) against baseline-irrigated pixels (A), model a, identical cohort rows

The two outcomes agree in sign everywhere; A is larger in Texas (-13.00 against -7.62) and smaller in Nebraska
(-4.62 against -5.61), with wider intervals.

| sample | outcome | contrast_mm | lo_mm | hi_mm | n |
| --- | --- | --- | --- | --- | --- |
| kansas_2011_2015 | whole cell (W) | -2.33 | -5.19 | 0.54 | 40277 |
| kansas_2011_2015 | baseline-irrigated pixels (A) | -2.59 | -5.86 | 0.68 | 40277 |
| sw_nebraska | whole cell (W) | -5.61 | -10.16 | -1.07 | 54776 |
| sw_nebraska | baseline-irrigated pixels (A) | -4.62 | -9.24 | -0.00 | 54776 |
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
| SW Nebraska | a | corrected | none | -20.000 | -20.000 | 500 | 0 | 0.302 | 3.505 | 0.862 | 1.000 |  |
| SW Nebraska | a | corrected | none | -10.000 | -10.000 | 500 | 0 | 0.302 | 3.505 | 0.862 | 0.794 |  |
| SW Nebraska | a | corrected | none | 0.000 | 0.000 | 500 | 0 | 0.302 | 3.505 | 0.862 | 0.058 | 0.138 |
| SW Nebraska | a | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.437 | 4.021 | 0.862 | 1.000 |  |
| SW Nebraska | a | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.069 | 3.873 | 0.836 | 0.730 |  |
| SW Nebraska | a | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.298 | 3.836 | 0.838 | 0.076 | 0.162 |
| SW Nebraska | a | uncorrected | none | -20.000 | -20.000 | 500 | 0 | 0.302 | 3.505 | 0.862 | 1.000 |  |
| SW Nebraska | a | uncorrected | none | -10.000 | -10.000 | 500 | 0 | 0.302 | 3.505 | 0.862 | 0.794 |  |
| SW Nebraska | a | uncorrected | none | 0.000 | 0.000 | 500 | 0 | 0.302 | 3.505 | 0.862 | 0.058 | 0.138 |
| SW Nebraska | a | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 3.273 | 4.574 | 0.754 | 1.000 |  |
| SW Nebraska | a | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 1.760 | 3.605 | 0.820 | 0.730 |  |
| SW Nebraska | a | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.247 | 3.140 | 0.838 | 0.076 | 0.162 |
| SW Nebraska | c | corrected | none | -20.000 | -20.000 | 500 | 0 | -4.178 | 4.677 | 0.704 | 1.000 |  |
| SW Nebraska | c | corrected | none | -10.000 | -10.000 | 500 | 0 | -4.178 | 4.677 | 0.704 | 1.000 |  |
| SW Nebraska | c | corrected | none | 0.000 | 0.000 | 500 | 0 | -4.178 | 4.677 | 0.704 | 0.296 | 0.296 |
| SW Nebraska | c | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -4.983 | 5.573 | 0.672 | 1.000 |  |
| SW Nebraska | c | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -4.674 | 5.272 | 0.702 | 0.998 |  |
| SW Nebraska | c | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -4.365 | 4.989 | 0.742 | 0.258 | 0.258 |
| SW Nebraska | c | uncorrected | none | -20.000 | -20.000 | 500 | 0 | -4.178 | 4.677 | 0.704 | 1.000 |  |
| SW Nebraska | c | uncorrected | none | -10.000 | -10.000 | 500 | 0 | -4.178 | 4.677 | 0.704 | 1.000 |  |
| SW Nebraska | c | uncorrected | none | 0.000 | 0.000 | 500 | 0 | -4.178 | 4.677 | 0.704 | 0.296 | 0.296 |
| SW Nebraska | c | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -1.922 | 2.850 | 0.906 | 1.000 |  |
| SW Nebraska | c | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -2.835 | 3.509 | 0.840 | 0.998 |  |
| SW Nebraska | c | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | -3.748 | 4.273 | 0.736 | 0.264 | 0.264 |
| SW Nebraska | d | corrected | none | -20.000 | -20.000 | 500 | 0 | 0.097 | 3.485 | 0.974 | 1.000 |  |
| SW Nebraska | d | corrected | none | -10.000 | -10.000 | 500 | 0 | 0.097 | 3.485 | 0.974 | 0.696 |  |
| SW Nebraska | d | corrected | none | 0.000 | 0.000 | 500 | 0 | 0.097 | 3.485 | 0.974 | 0.010 | 0.026 |
| SW Nebraska | d | corrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | -0.656 | 4.193 | 0.940 | 0.994 |  |
| SW Nebraska | d | corrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | -0.286 | 4.090 | 0.952 | 0.618 |  |
| SW Nebraska | d | corrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.084 | 4.094 | 0.954 | 0.024 | 0.046 |
| SW Nebraska | d | uncorrected | none | -20.000 | -20.000 | 500 | 0 | 0.097 | 3.485 | 0.974 | 1.000 |  |
| SW Nebraska | d | uncorrected | none | -10.000 | -10.000 | 500 | 0 | 0.097 | 3.485 | 0.974 | 0.696 |  |
| SW Nebraska | d | uncorrected | none | 0.000 | 0.000 | 500 | 0 | 0.097 | 3.485 | 0.974 | 0.010 | 0.026 |
| SW Nebraska | d | uncorrected | share 0.5 | -20.000 | -20.000 | 500 | 0 | 3.105 | 4.444 | 0.882 | 0.996 |  |
| SW Nebraska | d | uncorrected | share 0.5 | -10.000 | -10.000 | 500 | 0 | 1.592 | 3.538 | 0.934 | 0.646 |  |
| SW Nebraska | d | uncorrected | share 0.5 | 0.000 | 0.000 | 500 | 0 | 0.080 | 3.175 | 0.952 | 0.026 | 0.048 |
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
  1.0%, Nebraska 29.6%, Texas 0.4% (no error). Low rejection in Kansas 2016-24 and Texas means its intervals are
  also too wide there; c is not calibrated in 14 of its 16 corrected runs.
- *Model d is unbiased* without error (|bias| <= 0.2 mm) with coverage 0.90-0.97.
- *Uncorrected estimates are attenuated by thickness error*: at share 0.5 and C = -10 the bias is about +3.5 mm in
  Kansas (a, d), +1.6 to +1.8 mm in Nebraska and about +9 mm in Texas, and coverage drops to 0.13-0.56 in Kansas
  and Texas.
- *The correction restores Kansas and Nebraska* (bias within about 0.5 mm, coverage about 0.93-0.95) but not
  Texas (RMSE 50-200 mm; 10-45 of 500 corrected fits fail at shares 0.5-1.0).
- *Nebraska's 13 county clusters are too few* for honest intervals in the single-group models: null rejection
  14% (a) and 16% (b), coverage 0.86 and 0.84.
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
| SW Nebraska | c | corrected | none | <= 5 mm | fail | 0.296 | 0.704 | 0.936 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | share 0.25 | <= 5 mm | fail | 0.286 | 0.672 | 0.908 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | share 0.5 | <= 5 mm | fail | 0.258 | 0.656 | 0.890 | 0.998 | 1.000 | 1.000 |
| SW Nebraska | c | corrected | share 1.0 | <= 5 mm | fail | 0.252 | 0.658 | 0.858 | 0.998 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | none | <= 5 mm | fail | 0.296 | 0.704 | 0.936 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | share 0.25 | <= 5 mm | fail | 0.278 | 0.722 | 0.912 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | share 0.5 | <= 5 mm | fail | 0.264 | 0.736 | 0.902 | 0.998 | 1.000 | 1.000 |
| SW Nebraska | c | uncorrected | share 1.0 | <= 5 mm | fail | 0.254 | 0.746 | 0.882 | 1.000 | 1.000 | 1.000 |
| SW Nebraska | d | corrected | none | 10-20 mm | fail | 0.026 | 0.974 | 0.230 | 0.696 | 1.000 | 1.000 |
| SW Nebraska | d | corrected | share 0.25 | 10-20 mm | fail | 0.028 | 0.962 | 0.212 | 0.652 | 0.998 | 1.000 |
| SW Nebraska | d | corrected | share 0.5 | 10-20 mm | pass | 0.046 | 0.938 | 0.190 | 0.618 | 0.994 | 1.000 |
| SW Nebraska | d | corrected | share 1.0 | 10-20 mm | fail | 0.050 | 0.908 | 0.174 | 0.530 | 0.992 | 1.000 |
| SW Nebraska | d | uncorrected | none | 10-20 mm | fail | 0.026 | 0.974 | 0.230 | 0.696 | 1.000 | 1.000 |
| SW Nebraska | d | uncorrected | share 0.25 | 10-20 mm | fail | 0.026 | 0.886 | 0.224 | 0.678 | 1.000 | 1.000 |
| SW Nebraska | d | uncorrected | share 0.5 | 10-20 mm | fail | 0.048 | 0.778 | 0.194 | 0.646 | 0.996 | 1.000 |
| SW Nebraska | d | uncorrected | share 1.0 | 10-20 mm | fail | 0.040 | 0.404 | 0.188 | 0.604 | 1.000 | 1.000 |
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
- **Thickness validation (Figure S1).** Water-table RMSE at held-out wells: Kansas about 7-8 m, Nebraska about
  2.4 m (2.76 m in 2024 after the fix below; 31.5 m before it), Texas about 8 m in 2011-2015 and about 12.5 m from
  2016. **Cause of the former Nebraska 2024 value (checked and fixed 2026-12-02):** one NWIS record, well USGS:410733099573201 (sample cells within 40 km lie in
  Custer, Dawson and Lincoln counties), gives a 2024 depth to water of 2,976.7 ft, a water table 56 m below sea level; its own held-out error is
  855 m (RMSE 14.7 m without it, 8.9 m without the three worst wells; median absolute error 1.05 m, as other years).
  Kept in the 2024 kriging, it inflated the 2024 water-table standard error (median 23.0 m against 2-3 m in other
  years), so 95% of 2024 cell-years failed the 15 m rule (D25) and left the models: SW Nebraska lacked 2024 rather
  than carrying biased thickness. **Fix (analyst's decision, post-results, analysis_plan s10 2026-12-02):** a
  well-year with the water table below sea level is not used (removes this record only, in all five samples); SW
  Nebraska thickness, support sheet, Task 1 and its Task 2 recovery parts were rerun (the other samples reproduce
  exactly). With 2024 back (65,904 -> 73,785 cell-years) every conclusion holds: pooled d -0.88 -> -1.20 mm, model
  d between groups +0.27 -> -0.98 (intervals include zero), cohort slope a -6.00 -> -5.66 (below zero).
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
50 m (Haacker 2015 thickness), and irrigation-source records. Thresholds chosen by the analyst on 2026-11-30
(>= 10 wells, >= 10 km2 irrigated below 30 m and >= 10 km2 above 50 m). **43 non-study counties pass the screen:** Nebraska 13 with ET on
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

## 3b. Extension step 4.4: frozen models a-d on the qualifying regions (`task1_ext/`)

Status per region: **NE Colorado** (Yuma, Washington, Phillips) run with the frozen models a-d (805 m grid cells;
CDSS parcels for surface water; pumping limit = 1; thickness from Colorado DWR and NWIS wells, method A of R12).
**Oklahoma panhandle** does not qualify: the two base maps differ by a median 25 m, so almost every cell-year fails
the 15 m SE limit (D25). **Nebraska extension** (36 counties, 32 county clusters with cohort cells) run with the
frozen models a-d; NRD limits as confirmed by the analyst on 2026-12-01 (`extension/ne_limits_draft.md`): South
Platte, Lower Republican and, coded over the whole district, North Platte, Upper Niobrara-White and Lower Platte North
(their caps hold only in sub-areas whose maps were not fetched). Sensitivity `task1_ext_lim0/`: those three set to 0.
In the main coding 2,487 of 2,488 rainfed cells are limited, so the limit terms barely vary within the rainfed group.
Nebraska uses t(G-1) intervals (G = 32); the wild-cluster enumeration is run only for G <= 12. Only Phillips and Yuma have cohort cells with usable thickness (Washington
none), so the Colorado models have G = 2 county clusters: the results are DESCRIPTIVE, t(G-1) has 1 degree of
freedom, and the wild-cluster p-value enumerates all 2^G = 4 sign patterns, so it cannot be smaller than 0.5. Corrected versions follow the section 7 rule
(projected diag(G)/diag(S) above 0.9 -> uncorrected only), read from the region's support sheet.

Models a-d (fixest SE, t(G-1); mm per season, 20 vs 70 m at 200 mm deficit):

| sample | model | effect | version | contrast_mm | lo_mm | hi_mm | n | counties | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| colorado_ext | a | cohort slope | uncorrected | -10.72 | -28.67 | 7.22 | 13725.00 | 2.00 |  |
| colorado_ext | a | cohort slope | corrected (share 0.5) | -15.67 | -41.89 | 10.55 | 13725.00 | 2.00 |  |
| colorado_ext | b | rainfed slope | uncorrected | 4.18 | -124.04 | 132.40 | 8169.00 | 2.00 |  |
| colorado_ext | c | between groups (cohort minus rainfed) | uncorrected | -12.59 | -109.80 | 84.62 | 21894.00 | 2.00 |  |
| colorado_ext | c | rainfed slope | uncorrected | 0.37 | -119.45 | 120.18 | 21894.00 | 2.00 |  |
| colorado_ext | c | cohort slope | uncorrected | -12.22 | -34.83 | 10.38 | 21894.00 | 2.00 |  |
| colorado_ext | d | between groups (cohort minus rainfed) | uncorrected | -14.90 | -125.17 | 95.37 | 21894.00 | 2.00 |  |
| colorado_ext | d | rainfed slope | uncorrected | 4.18 | -124.04 | 132.40 | 21894.00 | 2.00 |  |
| colorado_ext | d | cohort slope | uncorrected | -10.72 | -28.67 | 7.22 | 21894.00 | 2.00 |  |
| colorado_ext | d | between groups (cohort minus rainfed) | corrected (share 0.5) | -77.15 | -1934.04 | 1779.74 | 21894.00 | 2.00 |  |
| colorado_ext | d | rainfed slope | corrected (share 0.5) | 61.35 | -1821.98 | 1944.68 | 21894.00 | 2.00 |  |
| colorado_ext | d | cohort slope | corrected (share 0.5) | -15.80 | -42.24 | 10.64 | 21894.00 | 2.00 |  |
| nebraska_ext | a | cohort slope | uncorrected | 0.06 | -2.81 | 2.92 | 101338.00 | 32.00 |  |
| nebraska_ext | a | cohort slope | corrected (share 0.5) | 0.11 | -5.44 | 5.66 | 101338.00 | 32.00 |  |
| nebraska_ext | b | rainfed slope | uncorrected | 1.46 | -1.83 | 4.75 | 15598.00 | 8.00 |  |
| nebraska_ext | c | between groups (cohort minus rainfed) | uncorrected | -1.34 | -5.12 | 2.43 | 116936.00 | 32.00 |  |
| nebraska_ext | c | rainfed slope | uncorrected | 1.47 | -1.30 | 4.23 | 116936.00 | 32.00 |  |
| nebraska_ext | c | cohort slope | uncorrected | 0.12 | -2.67 | 2.92 | 116936.00 | 32.00 |  |
| nebraska_ext | c | between groups (cohort minus rainfed) | corrected (share 0.5) | -1.54 | -7.40 | 4.32 | 116936.00 | 32.00 |  |
| nebraska_ext | c | rainfed slope | corrected (share 0.5) | 1.79 | -1.59 | 5.17 | 116936.00 | 32.00 |  |
| nebraska_ext | c | cohort slope | corrected (share 0.5) | 0.25 | -5.03 | 5.53 | 116936.00 | 32.00 |  |
| nebraska_ext | d | between groups (cohort minus rainfed) | uncorrected | -1.40 | -5.31 | 2.51 | 116936.00 | 32.00 |  |
| nebraska_ext | d | rainfed slope | uncorrected | 1.46 | -1.24 | 4.16 | 116936.00 | 32.00 |  |
| nebraska_ext | d | cohort slope | uncorrected | 0.06 | -2.81 | 2.92 | 116936.00 | 32.00 |  |
| nebraska_ext | d | between groups (cohort minus rainfed) | corrected (share 0.5) | -1.68 | -8.09 | 4.72 | 116936.00 | 32.00 |  |
| nebraska_ext | d | rainfed slope | corrected (share 0.5) | 1.80 | -1.53 | 5.12 | 116936.00 | 32.00 |  |
| nebraska_ext | d | cohort slope | corrected (share 0.5) | 0.11 | -5.41 | 5.64 | 116936.00 | 32.00 |  |

Wild-cluster bootstrap (null imposed, all sign patterns):

| sample | model | coefficient | wild_p | sign_patterns | smallest_p |
| --- | --- | --- | --- | --- | --- |
| colorado_ext | a | Abar_D | 0.500 | 4 | 0.500 |
| colorado_ext | b | Abar_D | 1.000 | 4 | 0.500 |
| colorado_ext | c | Abar_D_Irr | 0.500 | 4 | 0.500 |
| colorado_ext | d | Abar_D_Irr | 0.500 | 4 | 0.500 |
| nebraska_ext | a | Abar_D |  | 4294967296 |  |
| nebraska_ext | b | Abar_D | 0.359 | 256 | 0.008 |
| nebraska_ext | c | Abar_D_Irr |  | 4294967296 |  |
| nebraska_ext | d | Abar_D_Irr |  | 4294967296 |  |

Rows and absorbed terms:

| sample | model | n | cells | counties | columns | absorbed_dropped |
| --- | --- | --- | --- | --- | --- | --- |
| colorado_ext | a | 13725 | 1532 | 2 | Abar_D rzws_D corn_D | limit limit_D |
| colorado_ext | b | 8169 | 932 | 2 | Abar_D rzws_D corn_D | limit limit_D |
| colorado_ext | c | 21894 | 2464 | 2 | Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D_Irr D_Irr | limit limit_D limit_Irr |
| colorado_ext | d | 21894 | 2464 | 2 | Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr | limit limit_D limit_Irr limit_D_Irr D_Irr |
| nebraska_ext | a | 101338 | 11955 | 32 | Abar_D rzws_D corn_D limit_D | limit |
| nebraska_ext | b | 15598 | 1824 | 8 | Abar_D rzws_D corn_D | limit limit_D |
| nebraska_ext | c | 116936 | 13779 | 32 | Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D limit_D_Irr D_Irr | limit limit_Irr |
| nebraska_ext | d | 116936 | 13779 | 32 | Abar_D_Irr Abar_D rzws_D rzws_D_Irr corn_D corn_D_Irr limit_D limit_D_Irr | limit limit_Irr D_Irr |

Exclusion ledger:

| sample | group | step | filter | cell_years | dropped |
| --- | --- | --- | --- | --- | --- |
| colorado_ext | cohort | 1 | cohort/rainfed cell-years in the panel years | 14580 | 0 |
| colorado_ext | cohort | 2 | with a thickness estimate | 14580 | 0 |
| colorado_ext | cohort | 3 | thickness usable (not poor, D25) | 13725 | 855 |
| colorado_ext | cohort | 4 | with deficit, limit and all controls | 13725 | 0 |
| colorado_ext | cohort | 5 | with valid whole-cell July-August ET (W) | 13725 | 0 |
| colorado_ext | rainfed | 1 | cohort/rainfed cell-years in the panel years | 27351 | 0 |
| colorado_ext | rainfed | 2 | with a thickness estimate | 27351 | 0 |
| colorado_ext | rainfed | 3 | thickness usable (not poor, D25) | 8169 | 19182 |
| colorado_ext | rainfed | 4 | with deficit, limit and all controls | 8169 | 0 |
| colorado_ext | rainfed | 5 | with valid whole-cell July-August ET (W) | 8169 | 0 |
| nebraska_ext | cohort | 1 | cohort/rainfed cell-years in the panel years | 123777 | 0 |
| nebraska_ext | cohort | 2 | with a thickness estimate | 123777 | 0 |
| nebraska_ext | cohort | 3 | thickness usable (not poor, D25) | 101731 | 22046 |
| nebraska_ext | cohort | 4 | with deficit, limit and all controls | 101731 | 0 |
| nebraska_ext | cohort | 5 | with valid whole-cell July-August ET (W) | 101338 | 393 |
| nebraska_ext | rainfed | 1 | cohort/rainfed cell-years in the panel years | 22392 | 0 |
| nebraska_ext | rainfed | 2 | with a thickness estimate | 22392 | 0 |
| nebraska_ext | rainfed | 3 | thickness usable (not poor, D25) | 15598 | 6794 |
| nebraska_ext | rainfed | 4 | with deficit, limit and all controls | 15598 | 0 |
| nebraska_ext | rainfed | 5 | with valid whole-cell July-August ET (W) | 15598 | 0 |

Nebraska extension sensitivity: North Platte, Upper Niobrara-White and Lower Platte North limit = 0 (uncorrected, fixest):

| sample | model | effect | contrast_mm | lo_mm | hi_mm | n | counties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nebraska_ext | a | cohort slope | 0.12 | -2.76 | 3.01 | 101338 | 32 |
| nebraska_ext | b | rainfed slope | 1.46 | -1.83 | 4.75 | 15598 | 8 |
| nebraska_ext | c | between groups (cohort minus rainfed) | -0.98 | -4.86 | 2.91 | 116936 | 32 |
| nebraska_ext | c | rainfed slope | 1.24 | -1.45 | 3.92 | 116936 | 32 |
| nebraska_ext | c | cohort slope | 0.26 | -2.59 | 3.11 | 116936 | 32 |
| nebraska_ext | d | between groups (cohort minus rainfed) | -1.34 | -5.26 | 2.58 | 116936 | 32 |
| nebraska_ext | d | rainfed slope | 1.46 | -1.24 | 4.16 | 116936 | 32 |
| nebraska_ext | d | cohort slope | 0.12 | -2.76 | 3.01 | 116936 | 32 |

Support sheet, colorado_ext:

| item | value |
| --- | --- |
| cohort cells with usable thickness | 1532 |
| rainfed cells with usable thickness | 932 |
| cell-years in the Option B design | 21894 |
| counties (clusters) with cohort cells | 2 |
| dry county-years, all counties 2016-2024 | 8 |
| dry county-years in counties with cohort cells | 6 |
| cohort cells with mean A < 30 m | 385 |
| cohort cells with mean A > 50 m | 676 |
| projected reliability diag(G)/diag(S), Option B | 0.07641109105264055 |
| smallest eigenvalue of S - G, Option B | 12895936.703796266 |
| projected reliability diag(G)/diag(S), Option A | 0.22256414884902653 |
| smallest eigenvalue of S - G, Option A | 35060062.57454123 |
| projected 95% half-width, Option B (median, mm) | 86.20450257263553 |
| projected 95% half-width, Option B (10th-90th pct, mm) | 22.65-213.99 |
| projected 95% half-width, Option A (median, mm) | 48.379237068744175 |
| projected 95% half-width, Option A (10th-90th pct, mm) | 12.52-117.65 |

Support sheet, nebraska_ext:

| item | value |
| --- | --- |
| cohort cells with usable thickness | 11955 |
| rainfed cells with usable thickness | 1824 |
| cell-years in the Option B design | 117329 |
| counties (clusters) with cohort cells | 32 |
| dry county-years, all counties 2016-2024 | 97 |
| dry county-years in counties with cohort cells | 80 |
| cohort cells with mean A < 30 m | 1001 |
| cohort cells with mean A > 50 m | 8574 |
| projected reliability diag(G)/diag(S), Option B | 0.3609261224577407 |
| smallest eigenvalue of S - G, Option B | 2858140.672164736 |
| projected reliability diag(G)/diag(S), Option A | 0.47361049031570446 |
| smallest eigenvalue of S - G, Option A | 462205138.1165032 |
| projected 95% half-width, Option B (median, mm) | 7.790550531653902 |
| projected 95% half-width, Option B (10th-90th pct, mm) | 5.29-11.86 |
| projected 95% half-width, Option A (median, mm) | 6.501321948829462 |
| projected 95% half-width, Option A (10th-90th pct, mm) | 4.86-9.17 |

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

- Nebraska extension: done (section 3b). NRD sub-area boundaries (North Platte over-appropriated area and Pumpkin
  Creek, Lower Platte North quantity subareas, Upper Niobrara-White sub-areas 4 and 6) were not fetched; the
  whole-district coding and the zero sensitivity bracket them.
- Kansas non-study counties: KGS (WIMAS / WIZARD) water levels would be needed; not recommended (no thick land).

