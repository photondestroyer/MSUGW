# Monthly models C1, P1, J1, T1 - texas_high_plains (EXPLORATORY; re-run 2026-11-26)

The pilot's monthly models C1, P1, J1, T1 for SW Nebraska and Texas High Plains (GW_ET_High_Plains_pilot.docx,
Section 8; Kansas: phase3/main_models). EXPLORATORY for these regions: the committed round-2 plan names Option B as
the primary test (primary_b); these are reported as the pilot's tests carried to the new regions.

The Kansas tasks, ported with each region's inputs and the Kansas decision values (D01-D21, D25, D28-D31):
  weather   (Task 1.1) May-September monthly deficit (gridMET D01 variable minus rain, county-area weighted),
            season deficit, peak month (June-August, largest deficit), peak-month deficit, dry seasons (D20)
  footprints(Task 1.2) 36 km EASE reference footprints within 100 km (150 km fallback, D13) of each county,
            irrigation-free by AIM-HPA 2011-2015 (D12), similar rainfall normal and root-zone storage (D14), equal
            weights (D15); SMAP file: the TX/NE L3E extraction (SPL3SMP_E_TX_NE_rep_20261119.nc)
  S         (Task 1.3) daily footprint values (overpass D16, quality D17, >= 8 of 16 nested 9 km cells D11),
            supported months, climatology anomalies (D18), county S over supported footprints (D19)
  masks     (Task 1.7) definitions.sample_masks: ET supported (>= 4 of 6 models, D21; whole cell), S valid, a well
            within 8 km (D25), the peak month
  models    main_models.estimate / timing unchanged: C1 (A x S), P1 (A x peak deficit), J1 (both), T1 (monthly);
            thickness A per cell-year (R12), its error corrected (E[U'U]); contrasts D31; base-error groups
            ('district' version): the pumping-limit district of R13
Writes pilot_out/_main/replication/<region>/monthly/ and
       pilot/results/complete_round_2026_11/replication/<region>/monthly_models/.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.rep_monthly


Re-run with each cell's mean thickness and Stage 1's fit (Next stpes.docx items 2-6): every error version, the eigenvalue check and both SE types (fixest shown). main_contrasts.csv and main_estimates.csv are the superseded first run.

## Masks

       mask  cell_months  cells  counties
    mask_sm        10408   3412        28
  mask_peak        11205   3522        29
mask_common        10408   3412        28
mask_timing        55094   3522        29

## Contrasts (ensemble, fixest SE)

model       term     version  contrast_mm  lo_mm  hi_mm  min_eig_S_minus_G     n  cells  dry_county_years
   C1 A:D_season uncorrected        -1.55 -16.37  13.27                NaN 10408   3412                48
   C1        A:S uncorrected        19.47  -0.64  39.59                NaN 10408   3412                48
   P1 A:D_season uncorrected         0.83 -18.94  20.59                NaN 11205   3522                51
   P1   A:D_peak uncorrected         8.65  -7.21  24.51                NaN 11205   3522                51
   J1 A:D_season uncorrected        -4.09 -31.81  23.63                NaN 10408   3412                48
   J1        A:S uncorrected        16.75  -4.44  37.93                NaN 10408   3412                48
   J1   A:D_peak uncorrected         4.61 -17.23  26.45                NaN 10408   3412                48

## T1 timing model

model            term                        version se_type   beta    se     lo     hi  min_eig_S_minus_G  diagG_over_S       n  cells  counties  dry_county_years                                                         note
   T1      A:exposure                    uncorrected  fixest  0.002 0.001  0.000  0.003      -4.087557e+10         7.776 55094.0 3522.0      29.0              51.0                                                          NaN
   T1      A:exposure                    uncorrected current  0.002 0.001 -0.000  0.003      -4.087557e+10         7.776 55094.0 3522.0      29.0              51.0                                                          NaN
   T1          A:peak                    uncorrected  fixest  1.313 0.609  0.066  2.561      -4.087557e+10         6.715 55094.0 3522.0      29.0              51.0                                                          NaN
   T1          A:peak                    uncorrected current  1.313 0.745 -0.212  2.839      -4.087557e+10         6.715 55094.0 3522.0      29.0              51.0                                                          NaN
   T1 A:exposure:peak                    uncorrected  fixest -0.007 0.003 -0.012 -0.001      -4.087557e+10         6.634 55094.0 3522.0      29.0              51.0                                                          NaN
   T1 A:exposure:peak                    uncorrected current -0.007 0.003 -0.014  0.000      -4.087557e+10         6.634 55094.0 3522.0      29.0              51.0                                                          NaN
   T1             NaN corrected (spatial, share 0.5)     NaN    NaN   NaN    NaN    NaN      -4.087557e+10           NaN     NaN    NaN       NaN               NaN S - G not positive definite: corrected estimate not reported

## Support of the evaluation points

       variable third  eval_point    p05    p95  inside
deficit_peak_mm  thin      253.18 197.91 257.84    True
deficit_peak_mm thick      253.18 172.86 255.11    True
              S  thin       -1.56  -1.71  -0.13    True
              S thick       -1.56  -1.51   0.06   False
