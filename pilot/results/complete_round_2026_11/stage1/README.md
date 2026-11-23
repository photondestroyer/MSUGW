# Stage 1 (round 2): Kansas 2016-2024, uncertainty corrected. EXPLORATORY

The Kansas result was seen on 17 November, so every result here is exploratory. Ensemble ET, peak month, cell-mean thickness, contrasts as D31 (thin minus thick, dry minus median), mm.

Fitted error correlation: water table c = 0.00, range 0.1 km; aquifer base c = 1.00, range 5.8 km.

## Main contrasts by error version and SE type

| model | term | version | contrast_mm_current | contrast_mm_fixest | hi_mm_current | hi_mm_fixest | lo_mm_current | lo_mm_fixest |
|---|---|---|---|---|---|---|---|---|
| C1 | A:S | independent (share 0.5) | -6.71 | -6.71 | -0.52 | -1 | -12.9 | -12.4 |
| C1 | A:S | spatial (share 0.25) | -5.37 | -5.37 | -0.39 | -0.78 | -10.3 | -9.97 |
| C1 | A:S | spatial (share 0.5) | -6.4 | -6.4 | -0.49 | -0.95 | -12.3 | -11.8 |
| C1 | A:S | spatial (share 1.0) | -10.1 | -10.1 | -0.88 | -1.58 | -19.2 | -18.5 |
| C1 | A:S | uncorrected | -3.63 | -3.63 | -0.25 | -0.51 | -7.02 | -6.76 |
| P1 | A:D_peak | independent (share 0.5) | -0.29 | -0.29 | 3.34 | 3.11 | -3.92 | -3.69 |
| P1 | A:D_peak | spatial (share 0.25) | -0.21 | -0.21 | 2.67 | 2.48 | -3.09 | -2.9 |
| P1 | A:D_peak | spatial (share 0.5) | -0.28 | -0.28 | 3.17 | 2.95 | -3.73 | -3.51 |
| P1 | A:D_peak | spatial (share 1.0) | -0.56 | -0.56 | 4.94 | 4.59 | -6.06 | -5.71 |
| P1 | A:D_peak | uncorrected | -0.12 | -0.12 | 1.88 | 1.75 | -2.12 | -1.99 |

Intervals leave out: the differences between ET models (shown model by model, not combined) and the error in S (soil-moisture state); thickness error enters only where corrected.

## Leave one out (spatial errors, share 0.5)

| model | left_out | min_mm | max_mm |
|---|---|---|---|
| C1 | county | -8.78 | -4.84 |
| C1 | year | -8.76 | -1.34 |
| P1 | county | -1.23 | 1.48 |
| P1 | year | -1.92 | 1.01 |

| model | left_out | moves_most | contrast_without_mm | full_sample_mm |
|---|---|---|---|---|
| C1 | county | 20175 | -8.78 | -6.4 |
| C1 | year | 2018 | -1.34 | -6.4 |
| P1 | county | 20189 | 1.48 | -0.28 |
| P1 | year | 2020 | -1.92 | -0.28 |

Intervals leave out: the differences between ET models (shown model by model, not combined) and the error in S (soil-moisture state); thickness error enters only where corrected.

## Yearly thin-to-thick gap

| year | gap_mm | lo_mm | hi_mm | deficit_mm | counties | cells |
|---|---|---|---|---|---|---|
| 2016 | -25.9 | -38.9 | -13 | 473 | 36 | 4601 |
| 2017 | 37.3 | 23.3 | 51.2 | 540 | 34 | 4179 |
| 2018 | 12 | -0.14 | 24.1 | 472 | 36 | 4548 |
| 2019 | 1.41 | -4.44 | 7.27 | 404 | 37 | 4826 |
| 2020 | -5.89 | -13.7 | 1.87 | 643 | 36 | 4790 |
| 2021 | 5.97 | -4.53 | 16.5 | 582 | 36 | 4876 |
| 2022 | -13.2 | -26.9 | 0.5 | 765 | 36 | 4652 |
| 2023 | 3.71 | -2.51 | 9.93 | 445 | 36 | 4566 |
| 2024 | -13.1 | -32.3 | 5.98 | 588 | 36 | 4664 |

Intervals leave out: the differences between ET models (shown model by model, not combined) and the error in S (soil-moisture state); thickness error enters only where corrected.

Full tables: stage1_contrasts.csv (every model, ET output, version and SE, with n, cells, counties, years, dry county-years and the correction diagnostics), A_x_Dseason_existing.csv, leave_one_out.csv, county_thickness.csv, correlograms.csv.
