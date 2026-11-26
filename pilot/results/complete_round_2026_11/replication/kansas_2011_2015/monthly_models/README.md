# Monthly models C1, P1, J1, T1 - kansas_2011_2015 (EXPLORATORY)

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


## Masks

       mask  cell_months  cells  counties
    mask_sm            0      0         0
  mask_peak        36736   8216        37
mask_common            0      0         0
mask_timing       184967   8218        37

## Contrasts (ensemble, base error per cell)

   contrast model sample corrected  value_mm  lo_mm  hi_mm     n  cells  clusters
peak demand    P1   peak      True      7.36 -19.27  33.99 36736 8216.0      37.0
peak demand    P1   peak     False      3.30 -10.24  16.84 36736 8216.0      37.0
        NaN    P1 common       NaN       NaN    NaN    NaN     0    NaN       NaN

## T1 timing model (corrected)

               term  beta_corrected  lo_corrected  hi_corrected      n  clusters
                  A          -0.052        -0.091        -0.013 184967        37
         A:exposure           0.000        -0.000         0.001 184967        37
             A:peak          -0.291        -0.731         0.150 184967        37
    A:exposure:peak           0.002        -0.001         0.004 184967        37
      rzws:exposure           0.000        -0.000         0.000 184967        37
corn_years:exposure           0.013         0.006         0.020 184967        37

## Support of the evaluation points

       variable third  eval_point    p05    p95  inside
deficit_peak_mm  thin      270.24 147.03 277.37    True
deficit_peak_mm thick      270.24 147.92 277.98    True
