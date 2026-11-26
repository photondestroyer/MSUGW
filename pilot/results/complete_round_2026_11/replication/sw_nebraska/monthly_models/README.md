# Monthly models C1, P1, J1, T1 - sw_nebraska (EXPLORATORY; re-run 2026-11-26)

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
    mask_sm        22983   3958        10
  mask_peak        49007   6716        13
mask_common        22983   3958        10
mask_timing       242294   6716        13

## Contrasts (ensemble, fixest SE)

model       term                 version  contrast_mm  lo_mm  hi_mm  min_eig_S_minus_G     n  cells  dry_county_years
   C1 A:D_season             uncorrected         2.17  -4.83   9.17                NaN 22983   3958                20
   C1        A:S             uncorrected         2.04  -0.35   4.43                NaN 22983   3958                20
   C1 A:D_season independent (share 0.5)         2.63  -5.80  11.05            2097.37 22983   3958                20
   C1        A:S independent (share 0.5)         2.36  -0.47   5.18            2097.37 22983   3958                20
   C1 A:D_season     spatial (share 0.5)         2.57  -5.68  10.81            2097.40 22983   3958                20
   C1        A:S     spatial (share 0.5)         2.32  -0.46   5.09            2097.40 22983   3958                20
   C1 A:D_season    spatial (share 0.25)         2.37  -5.26  10.01            2097.49 22983   3958                20
   C1        A:S    spatial (share 0.25)         2.18  -0.40   4.77            2097.49 22983   3958                20
   C1 A:D_season     spatial (share 1.0)         3.03  -6.67  12.74            2097.17 22983   3958                20
   C1        A:S     spatial (share 1.0)         2.61  -0.60   5.81            2097.17 22983   3958                20
   P1 A:D_season             uncorrected        -6.49 -17.88   4.90                NaN 49007   6716                35
   P1   A:D_peak             uncorrected         2.86  -6.38  12.10                NaN 49007   6716                35
   P1 A:D_season independent (share 0.5)        -8.13 -22.18   5.93         2843774.98 49007   6716                35
   P1   A:D_peak independent (share 0.5)         3.55  -7.71  14.81         2843774.98 49007   6716                35
   P1 A:D_season     spatial (share 0.5)        -7.94 -21.66   5.79         2843781.70 49007   6716                35
   P1   A:D_peak     spatial (share 0.5)         3.46  -7.55  14.47         2843781.70 49007   6716                35
   P1 A:D_season    spatial (share 0.25)        -7.20 -19.76   5.36         2843805.69 49007   6716                35
   P1   A:D_peak    spatial (share 0.25)         3.16  -6.98  13.30         2843805.69 49007   6716                35
   P1 A:D_season     spatial (share 1.0)        -9.92 -26.73   6.89         2843719.02 49007   6716                35
   P1   A:D_peak     spatial (share 1.0)         4.26  -8.96  17.49         2843719.02 49007   6716                35
   J1 A:D_season             uncorrected         1.06  -5.81   7.93                NaN 22983   3958                20
   J1        A:S             uncorrected         1.83  -1.01   4.67                NaN 22983   3958                20
   J1   A:D_peak             uncorrected         1.06  -4.62   6.73                NaN 22983   3958                20
   J1 A:D_season independent (share 0.5)         1.29  -6.71   9.28            1863.16 22983   3958                20
   J1        A:S independent (share 0.5)         2.10  -1.28   5.47            1863.16 22983   3958                20
   J1   A:D_peak independent (share 0.5)         1.31  -5.34   7.95            1863.16 22983   3958                20
   J1 A:D_season     spatial (share 0.5)         1.25  -6.59   9.10            1863.18 22983   3958                20
   J1        A:S     spatial (share 0.5)         2.06  -1.25   5.37            1863.18 22983   3958                20
   J1   A:D_peak     spatial (share 0.5)         1.28  -5.23   7.79            1863.18 22983   3958                20
   J1 A:D_season    spatial (share 0.25)         1.16  -6.22   8.54            1863.25 22983   3958                20
   J1        A:S    spatial (share 0.25)         1.95  -1.13   5.04            1863.25 22983   3958                20
   J1   A:D_peak    spatial (share 0.25)         1.17  -4.95   7.29            1863.25 22983   3958                20
   J1 A:D_season     spatial (share 1.0)         1.48  -7.43  10.38            1863.02 22983   3958                20
   J1        A:S     spatial (share 1.0)         2.29  -1.57   6.14            1863.02 22983   3958                20
   J1   A:D_peak     spatial (share 1.0)         1.56  -5.88   9.00            1863.02 22983   3958                20

## T1 timing model

model            term                        version se_type   beta    se     lo    hi  min_eig_S_minus_G  diagG_over_S      n  cells  counties  dry_county_years
   T1      A:exposure                    uncorrected  fixest  0.000 0.000 -0.000 0.000          965987.06         0.201 242294   6716        13                35
   T1      A:exposure                    uncorrected current  0.000 0.000 -0.000 0.000          965987.06         0.201 242294   6716        13                35
   T1          A:peak                    uncorrected  fixest -0.067 0.057 -0.191 0.058          965987.06         0.195 242294   6716        13                35
   T1          A:peak                    uncorrected current -0.067 0.062 -0.201 0.067          965987.06         0.195 242294   6716        13                35
   T1 A:exposure:peak                    uncorrected  fixest  0.000 0.000 -0.000 0.001          965987.06         0.196 242294   6716        13                35
   T1 A:exposure:peak                    uncorrected current  0.000 0.000 -0.001 0.001          965987.06         0.196 242294   6716        13                35
   T1      A:exposure corrected (spatial, share 0.5)  fixest  0.000 0.000 -0.000 0.001          965987.06         0.201 242294   6716        13                35
   T1      A:exposure corrected (spatial, share 0.5) current  0.000 0.000 -0.000 0.001          965987.06         0.201 242294   6716        13                35
   T1          A:peak corrected (spatial, share 0.5)  fixest -0.080 0.069 -0.231 0.071          965987.06         0.195 242294   6716        13                35
   T1          A:peak corrected (spatial, share 0.5) current -0.080 0.075 -0.243 0.083          965987.06         0.195 242294   6716        13                35
   T1 A:exposure:peak corrected (spatial, share 0.5)  fixest  0.000 0.000 -0.001 0.001          965987.06         0.196 242294   6716        13                35
   T1 A:exposure:peak corrected (spatial, share 0.5) current  0.000 0.000 -0.001 0.001          965987.06         0.196 242294   6716        13                35

## Support of the evaluation points

       variable third  eval_point   p05    p95  inside
deficit_peak_mm  thin      200.62 96.82 215.22    True
deficit_peak_mm thick      200.62 65.44 192.29   False
              S  thin       -1.48 -1.48   1.01    True
              S thick       -1.48 -1.55   0.95    True
