# Monthly models C1, P1, J1, T1 - texas_high_plains (EXPLORATORY)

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
    mask_sm        10408   3412        28
  mask_peak        11205   3522        29
mask_common        10408   3412        28
mask_timing        55094   3522        29

## Contrasts (ensemble, base error per cell)

     contrast model sample  corrected  value_mm  lo_mm  hi_mm     n  cells  clusters
soil moisture    C1     sm       True     -2.79  -7.00   1.41 10408   3412        28
soil moisture    C1     sm      False     16.60 -11.61  44.80 10408   3412        28
  peak demand    P1   peak       True     -0.81  -3.49   1.88 11205   3522        29
  peak demand    P1   peak      False      3.94 -15.08  22.97 11205   3522        29
soil moisture    C1 common       True     -2.79  -6.98   1.41 10408   3412        28
soil moisture    C1 common      False     16.60 -11.61  44.80 10408   3412        28
  peak demand    P1 common       True     -1.23  -3.95   1.48 10408   3412        28
  peak demand    P1 common      False      8.71 -15.60  33.01 10408   3412        28
soil moisture    J1 common       True     -2.67  -7.19   1.84 10408   3412        28
soil moisture    J1 common      False     15.53 -14.90  45.96 10408   3412        28
  peak demand    J1 common       True     -0.07  -3.02   2.88 10408   3412        28
  peak demand    J1 common      False      1.24 -25.90  28.38 10408   3412        28

## T1 timing model (corrected)

               term  beta_corrected  lo_corrected  hi_corrected     n  clusters
                  A           0.030         0.006         0.055 55094        29
         A:exposure          -0.000        -0.000        -0.000 55094        29
             A:peak          -0.145        -0.328         0.038 55094        29
    A:exposure:peak           0.001        -0.000         0.002 55094        29
      rzws:exposure          -0.000        -0.001        -0.000 55094        29
corn_years:exposure           0.020         0.005         0.034 55094        29

## Support of the evaluation points

       variable third  eval_point    p05    p95  inside
deficit_peak_mm  thin      253.18 197.91 257.84    True
deficit_peak_mm thick      253.18 172.86 255.11    True
              S  thin       -1.56  -1.71  -0.13    True
              S thick       -1.56  -1.51   0.06   False
