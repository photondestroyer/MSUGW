---
title: "Aquifer thickness and ET: figures and tables (Nov27 plan)"
---

Inputs and code: commit 438015b (working tree with changes); ET versions: Kansas 2011-2015 OpenET v2.0, other samples OpenET v2.1. Kansas 2016-2024 is exploratory and never pooled. Full record: RESULTS.md.

# Figures

![Figure 1. High Plains aquifer saturated thickness (2015, Haacker et al.), the study counties and the extension status of every other aquifer county (ET coverage, wells, thin and thick irrigated land, irrigation-source records; thresholds chosen 2026-11-30). No ET-thickness result of a new county has been examined.](figures/fig1_coverage.png){width=100%}

![Figure 2. Cell-mean saturated thickness (uncapped) and its standard error by sample and group (10th, 50th, 90th percentiles); counts of cells below 30 m and above 50 m.](figures/fig2_thickness.png){width=100%}

![Figure 3. Models a-d: July-August ET of a 20 m cell minus a 70 m cell per 200 mm more deficit, with 95% intervals (county clusters, fixest-type SE, t(G-1)). Group-specific slopes (a, b) and between-group contrasts (c, d) are labelled; the c and d pools are shown apart and are descriptive.](figures/fig3_contrasts.png){width=100%}

![Figure 4. Recovery of a planted -10 mm effect (P = 0): bias, 95% coverage and all-draw detection for models a, c, d, without thickness error and at base share 0.5, uncorrected and corrected (500 paired draws; recovery_plan.md).](figures/fig4_recovery.png){width=100%}

![Figure S1. Water-table validation at held-out well locations by year, and spatial correlation of errors, by region.](figures/figS1_thickness_validation.png){width=100%}

![Figure S2. Sensitivity of the thickness contrast to the ET product, the pixel footprint, uncapped thickness, and leaving out one county or one year.](figures/figS2_sensitivity.png){width=100%}

![Figure S3. Kansas prevalence and retention of irrigation by thickness bin; shares of selected cells, not cropland-area fractions.](figures/figS3_kansas_extensive.png){width=100%}

# Main tables

Table 1. Data products, periods, samples, exclusions, dry county-years and local thickness support.

| sample | et | years | cohort_cells | rainfed_cells | cell_years | dry_county_years | excluded_cohort_cell_years | excluded_rainfed_cell_years | cohort_thk_p10_p50_p90 | cohort_below30_above50 | rainfed_below30_above50 | thk_se_p50_m_cohort_rainfed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | OpenET v2.0 | 2011–2015 | 8352 | 12618 | 101271 | 56 | 2940 | 26209 | 15 / 40 / 85 | 2682 / 3016 | 8494 / 1205 | 11.9 / 11.8 |
| SW Nebraska | OpenET v2.1 | 2016–2024 | 6743 | 2325 | 73785 | 35 | 7125 | 4545 | 42 / 86 / 167 | 343 / 5647 | 895 / 813 | 8.6 / 7.6 |
| Texas High Plains | OpenET v2.1 | 2016–2024 | 3522 | 4027 | 26510 | 51 | 113237 | 60575 | 12 / 17 / 40 | 3125 / 229 | 3529 / 81 | 14.0 / 13.9 |
| Kansas 2016–2024* | OpenET v2.1 | 2016–2024 | 7583 | 12576 | 171708 | 96 | 5950 | 46964 | 15 / 38 / 81 | 2647 / 2534 | 8683 / 970 | 11.8 / 11.7 |
| Nebraska extension† | OpenET v2.1 | 2016–2024 | 11955 | 1824 | 116936 | 80 | 22439 | 6794 | 32 / 62 / 97 | 1001 / 8574 | 813 / 670 | 10.9 / 9.9 |
| NE Colorado† | OpenET v2.1 | 2016–2024 | 1532 | 932 | 21894 | 6 | 855 | 19182 | 20 / 45 / 71 | 385 / 676 | 702 / 11 | 9.6 / 9.5 |

Table 2. Observed a-d estimates (mm), standard errors, 95% intervals and counties (uncorrected and corrected at base share 0.5).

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

Table 2b. Pooled c and d (descriptive): regional weights and leave-one-region-out.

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

Table 3. Recovery for C = 0, -10, -20 mm, P = 0: bias, RMSE, coverage, detection (all draws), failures; no error and base share 0.5.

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

Table 3b. Detection brackets (80%), every run, strict calibration rule (pass/fail).

| sample | model | version | case | bracket_80pct | calibrated | null_reject_any | min_coverage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kansas 2011–2015 | c | corrected | none | <= 5 mm | pass | 0.038 | 0.962 |
| Kansas 2011–2015 | c | corrected | share 0.25 | <= 5 mm | fail | 0.046 | 0.838 |
| Kansas 2011–2015 | c | corrected | share 0.5 | <= 5 mm | fail | 0.048 | 0.844 |
| Kansas 2011–2015 | c | corrected | share 1.0 | <= 5 mm | fail | 0.046 | 0.844 |
| Kansas 2011–2015 | c | uncorrected | none | <= 5 mm | pass | 0.038 | 0.962 |
| Kansas 2011–2015 | c | uncorrected | share 0.25 | <= 5 mm | fail | 0.050 | 0.270 |
| Kansas 2011–2015 | c | uncorrected | share 0.5 | <= 5 mm | fail | 0.046 | 0.008 |
| Kansas 2011–2015 | c | uncorrected | share 1.0 | <= 5 mm | fail | 0.048 | 0.000 |
| Kansas 2011–2015 | d | corrected | none | 5-10 mm | pass | 0.066 | 0.934 |
| Kansas 2011–2015 | d | corrected | share 0.25 | 5-10 mm | pass | 0.052 | 0.942 |
| Kansas 2011–2015 | d | corrected | share 0.5 | 5-10 mm | pass | 0.066 | 0.928 |
| Kansas 2011–2015 | d | corrected | share 1.0 | 5-10 mm | pass | 0.060 | 0.926 |
| Kansas 2011–2015 | d | uncorrected | none | 5-10 mm | pass | 0.066 | 0.934 |
| Kansas 2011–2015 | d | uncorrected | share 0.25 | 5-10 mm | fail | 0.060 | 0.000 |
| Kansas 2011–2015 | d | uncorrected | share 0.5 | 5-10 mm | fail | 0.070 | 0.000 |
| Kansas 2011–2015 | d | uncorrected | share 1.0 | 5-10 mm | fail | 0.070 | 0.000 |
| Kansas 2016–2024* | c | corrected | none | 5-10 mm | fail | 0.010 | 0.990 |
| Kansas 2016–2024* | c | corrected | share 0.25 | 5-10 mm | fail | 0.020 | 0.936 |
| Kansas 2016–2024* | c | corrected | share 0.5 | 5-10 mm | fail | 0.020 | 0.936 |
| Kansas 2016–2024* | c | corrected | share 1.0 | 5-10 mm | fail | 0.024 | 0.934 |
| Kansas 2016–2024* | c | uncorrected | none | 5-10 mm | fail | 0.010 | 0.990 |
| Kansas 2016–2024* | c | uncorrected | share 0.25 | 5-10 mm | fail | 0.018 | 0.200 |
| Kansas 2016–2024* | c | uncorrected | share 0.5 | 5-10 mm | fail | 0.020 | 0.016 |
| Kansas 2016–2024* | c | uncorrected | share 1.0 | 5-10 mm | fail | 0.024 | 0.000 |
| Kansas 2016–2024* | d | corrected | none | 5-10 mm | pass | 0.056 | 0.944 |
| Kansas 2016–2024* | d | corrected | share 0.25 | 10-20 mm | pass | 0.066 | 0.932 |
| Kansas 2016–2024* | d | corrected | share 0.5 | 10-20 mm | pass | 0.068 | 0.926 |
| Kansas 2016–2024* | d | corrected | share 1.0 | 10-20 mm | pass | 0.056 | 0.940 |
| Kansas 2016–2024* | d | uncorrected | none | 5-10 mm | pass | 0.056 | 0.944 |
| Kansas 2016–2024* | d | uncorrected | share 0.25 | 5-10 mm | fail | 0.062 | 0.008 |
| Kansas 2016–2024* | d | uncorrected | share 0.5 | 5-10 mm | fail | 0.072 | 0.000 |
| Kansas 2016–2024* | d | uncorrected | share 1.0 | 10-20 mm | fail | 0.060 | 0.000 |
| SW Nebraska | c | corrected | none | <= 5 mm | fail | 0.296 | 0.704 |
| SW Nebraska | c | corrected | share 0.25 | <= 5 mm | fail | 0.286 | 0.672 |
| SW Nebraska | c | corrected | share 0.5 | <= 5 mm | fail | 0.258 | 0.656 |
| SW Nebraska | c | corrected | share 1.0 | <= 5 mm | fail | 0.252 | 0.658 |
| SW Nebraska | c | uncorrected | none | <= 5 mm | fail | 0.296 | 0.704 |
| SW Nebraska | c | uncorrected | share 0.25 | <= 5 mm | fail | 0.278 | 0.722 |
| SW Nebraska | c | uncorrected | share 0.5 | <= 5 mm | fail | 0.264 | 0.736 |
| SW Nebraska | c | uncorrected | share 1.0 | <= 5 mm | fail | 0.254 | 0.746 |
| SW Nebraska | d | corrected | none | 10-20 mm | fail | 0.026 | 0.974 |
| SW Nebraska | d | corrected | share 0.25 | 10-20 mm | fail | 0.028 | 0.962 |
| SW Nebraska | d | corrected | share 0.5 | 10-20 mm | pass | 0.046 | 0.938 |
| SW Nebraska | d | corrected | share 1.0 | 10-20 mm | fail | 0.050 | 0.908 |
| SW Nebraska | d | uncorrected | none | 10-20 mm | fail | 0.026 | 0.974 |
| SW Nebraska | d | uncorrected | share 0.25 | 10-20 mm | fail | 0.026 | 0.886 |
| SW Nebraska | d | uncorrected | share 0.5 | 10-20 mm | fail | 0.048 | 0.778 |
| SW Nebraska | d | uncorrected | share 1.0 | 10-20 mm | fail | 0.040 | 0.404 |
| Texas High Plains | c | corrected | none | > 30 mm | fail | 0.004 | 0.996 |
| Texas High Plains | c | corrected | share 0.25 | > 30 mm | pass | 0.054 | 0.936 |
| Texas High Plains | c | corrected | share 0.5 | > 30 mm | fail | 0.064 | 0.915 |
| Texas High Plains | c | corrected | share 1.0 | > 30 mm | fail | 0.062 | 0.899 |
| Texas High Plains | c | uncorrected | none | > 30 mm | fail | 0.004 | 0.996 |
| Texas High Plains | c | uncorrected | share 0.25 | > 30 mm | fail | 0.054 | 0.000 |
| Texas High Plains | c | uncorrected | share 0.5 | > 30 mm | fail | 0.056 | 0.000 |
| Texas High Plains | c | uncorrected | share 1.0 | > 30 mm | fail | 0.062 | 0.000 |
| Texas High Plains | d | corrected | none | > 30 mm | fail | 0.100 | 0.900 |
| Texas High Plains | d | corrected | share 0.25 | > 30 mm | fail | 0.076 | 0.910 |
| Texas High Plains | d | corrected | share 0.5 | > 30 mm | fail | 0.092 | 0.908 |
| Texas High Plains | d | corrected | share 1.0 | > 30 mm | fail | 0.075 | 0.897 |
| Texas High Plains | d | uncorrected | none | > 30 mm | fail | 0.100 | 0.900 |
| Texas High Plains | d | uncorrected | share 0.25 | > 30 mm | fail | 0.076 | 0.000 |
| Texas High Plains | d | uncorrected | share 0.5 | > 30 mm | fail | 0.078 | 0.000 |
| Texas High Plains | d | uncorrected | share 1.0 | > 30 mm | fail | 0.074 | 0.000 |
# Supplementary tables

Table S1. Inputs (sampled MD5, bytes); formulas and filters in task1/formulas.md; variable definitions in pilot/replication/DATA_DICTIONARY.md.

| file | md5_sampled | bytes |
| --- | --- | --- |
| replication/kansas_2011_2015/cells.parquet | 2edff26f6686a266e7f5c94f904cffe3 | 14357811 |
| replication/kansas_2011_2015/thickness_cell_year.parquet | c55c49e92d7e5485f6ae26e73921ae4f | 24293739 |
| replication/kansas_2011_2015/limits_cell_year.parquet | fff06828d0a02d72a4f34899e8dcb1b8 | 371646 |
| replication/kansas_2011_2015/weather_county_year.parquet | eef9d691f6a5e38925745bdcb5e8dbe7 | 4848 |
| replication/kansas_2011_2015/et_cell_year.parquet | aa34a114d924ad9f4efd63f461467b49 | 68313719 |
| replication/sw_nebraska/cells.parquet | 1822e0cccc809c65b6c8c4df14ac28f0 | 18731921 |
| replication/sw_nebraska/thickness_cell_year.parquet | 7632c2bde73c49e220271e6d442c2327 | 6452193 |
| replication/sw_nebraska/limits_cell_year.parquet | e770d0854b1f172c80fdab57a2b01b1e | 201901 |
| replication/sw_nebraska/weather_county_year.parquet | 986668775c4a2e5adc8bb6dc6741941f | 4029 |
| replication/sw_nebraska/et_cell_year.parquet | d0a744f4d324b1af10cd366659b30fcd | 61570240 |
| replication/texas_high_plains/cells.parquet | 005398195fd2b204969b327db37eac61 | 56083013 |
| replication/texas_high_plains/thickness_cell_year.parquet | a9897d39d9f221d55a7a1cf59bc76a5e | 14366151 |
| replication/texas_high_plains/limits_cell_year.parquet | 966664cbd2411b5f79a0635968ab4cf2 | 593722 |
| replication/texas_high_plains/weather_county_year.parquet | 10e073597cae63c22f0a700d6fc94595 | 7367 |
| replication/texas_high_plains/et_cell_year.parquet | 706891820a67a208b6112e9c31963670 | 129801179 |
| replication/kansas_2016_2024/cells.parquet | 8a8bae5e1e0fe54484109ada5475c3a1 | 37104250 |
| replication/kansas_2016_2024/thickness_cell_year.parquet | 579350a17fc118e49728f5f55529bd43 | 43743204 |
| replication/kansas_2016_2024/limits_cell_year.parquet | d84ff95b00fe5d917786940bd0ac60f5 | 544381 |
| replication/kansas_2016_2024/weather_county_year.parquet | 3854df6da7bb0b93d61eaf6327948824 | 6264 |
| replication/kansas_2016_2024/et_cell_year.parquet | c79b393a14c502f8d51067a7f278f344 | 113457930 |

Table S2. Observed correction scenarios and matrix diagnostics, wild-cluster checks and the soil-moisture secondary test: tables/tableS2_*.csv.


Table S3. All recovery scenarios with Monte Carlo uncertainty: tables/tableS3_recovery_all.csv.


Table S4. WIMAS task 11 under the two zero rules (uncorrected, outcome units).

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
