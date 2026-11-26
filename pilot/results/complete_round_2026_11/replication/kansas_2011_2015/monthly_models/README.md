# Monthly models C1, P1, J1, T1 - kansas_2011_2015 (EXPLORATORY; re-run 2026-11-26)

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
    mask_sm            0      0         0
  mask_peak        36736   8216        37
mask_common            0      0         0
mask_timing       184967   8218        37

## Contrasts (ensemble, fixest SE)

model       term                 version  contrast_mm  lo_mm  hi_mm  min_eig_S_minus_G     n  cells  dry_county_years
   P1 A:D_season             uncorrected        -9.55 -19.08  -0.02                NaN 36736   8216                56
   P1   A:D_peak             uncorrected         3.86  -7.60  15.33                NaN 36736   8216                56
   P1 A:D_season independent (share 0.5)       -16.12 -34.02   1.78         1601920.09 36736   8216                56
   P1   A:D_peak independent (share 0.5)         6.24 -16.60  29.08         1601920.09 36736   8216                56
   P1 A:D_season     spatial (share 0.5)       -15.40 -32.29   1.49         1603197.50 36736   8216                56
   P1   A:D_peak     spatial (share 0.5)         5.97 -15.47  27.40         1603197.50 36736   8216                56
   P1 A:D_season    spatial (share 0.25)       -13.36 -27.36   0.64         1606887.03 36736   8216                56
   P1   A:D_peak    spatial (share 0.25)         5.36 -11.98  22.69         1606887.03 36736   8216                56
   P1 A:D_season     spatial (share 1.0)       -22.08 -51.76   7.60         1586791.53 36736   8216                56
   P1   A:D_peak     spatial (share 1.0)         7.17 -33.36  47.71         1586791.53 36736   8216                56

## T1 timing model

model            term                        version se_type   beta    se     lo    hi  min_eig_S_minus_G  diagG_over_S      n  cells  counties  dry_county_years
   T1      A:exposure                    uncorrected  fixest  0.000 0.000 -0.000 0.000         266400.052         0.389 184967   8218        37                56
   T1      A:exposure                    uncorrected current  0.000 0.000 -0.000 0.000         266400.052         0.389 184967   8218        37                56
   T1          A:peak                    uncorrected  fixest -0.172 0.111 -0.397 0.054         266400.052         0.382 184967   8218        37                56
   T1          A:peak                    uncorrected current -0.172 0.126 -0.428 0.085         266400.052         0.382 184967   8218        37                56
   T1 A:exposure:peak                    uncorrected  fixest  0.001 0.001 -0.000 0.002         266400.052         0.375 184967   8218        37                56
   T1 A:exposure:peak                    uncorrected current  0.001 0.001 -0.000 0.002         266400.052         0.375 184967   8218        37                56
   T1      A:exposure corrected (spatial, share 0.5)  fixest  0.000 0.000 -0.000 0.001         266400.052         0.389 184967   8218        37                56
   T1      A:exposure corrected (spatial, share 0.5) current  0.000 0.000 -0.000 0.001         266400.052         0.389 184967   8218        37                56
   T1          A:peak corrected (spatial, share 0.5)  fixest -0.275 0.182 -0.645 0.095         266400.052         0.382 184967   8218        37                56
   T1          A:peak corrected (spatial, share 0.5) current -0.275 0.208 -0.696 0.146         266400.052         0.382 184967   8218        37                56
   T1 A:exposure:peak corrected (spatial, share 0.5)  fixest  0.002 0.001 -0.000 0.004         266400.052         0.375 184967   8218        37                56
   T1 A:exposure:peak corrected (spatial, share 0.5) current  0.002 0.001 -0.001 0.004         266400.052         0.375 184967   8218        37                56

## Support of the evaluation points

       variable third  eval_point    p05    p95  inside
deficit_peak_mm  thin      270.24 147.03 277.37    True
deficit_peak_mm thick      270.24 147.92 277.98    True
