# Monthly models C1, P1, J1, T1 - sw_nebraska (EXPLORATORY)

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
    mask_sm        22983   3958        10
  mask_peak        49007   6716        13
mask_common        22983   3958        10
mask_timing       242294   6716        13

## Contrasts (ensemble, base error per cell)

     contrast model sample  corrected  value_mm  lo_mm  hi_mm     n  cells  clusters
soil moisture    C1     sm       True      2.29  -1.07   5.65 22983   3958        10
soil moisture    C1     sm      False      1.90  -0.91   4.71 22983   3958        10
  peak demand    P1   peak       True      3.63  -8.63  15.89 49007   6716        13
  peak demand    P1   peak      False      2.93  -7.27  13.14 49007   6716        13
soil moisture    C1 common       True      2.29  -1.07   5.65 22983   3958        10
soil moisture    C1 common      False      1.90  -0.91   4.71 22983   3958        10
  peak demand    P1 common       True      2.19  -5.10   9.48 22983   3958        10
  peak demand    P1 common      False      2.55  -3.51   8.61 22983   3958        10
soil moisture    J1 common       True      2.02  -2.37   6.40 22983   3958        10
soil moisture    J1 common      False      1.48  -2.11   5.07 22983   3958        10
  peak demand    J1 common       True      1.34  -7.04   9.73 22983   3958        10
  peak demand    J1 common      False      1.91  -4.95   8.76 22983   3958        10

## T1 timing model (corrected)

               term  beta_corrected  lo_corrected  hi_corrected      n  clusters
                  A          -0.012        -0.045         0.021 242294        13
         A:exposure           0.000        -0.000         0.001 242294        13
             A:peak          -0.081        -0.248         0.086 242294        13
    A:exposure:peak           0.000        -0.001         0.002 242294        13
      rzws:exposure          -0.000        -0.000         0.000 242294        13
corn_years:exposure           0.005        -0.000         0.011 242294        13

## Support of the evaluation points

       variable third  eval_point   p05    p95  inside
deficit_peak_mm  thin      200.62 96.82 215.22    True
deficit_peak_mm thick      200.62 65.44 192.29   False
              S  thin       -1.48 -1.48   1.01    True
              S thick       -1.48 -1.55   0.95    True
