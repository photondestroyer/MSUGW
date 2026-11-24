# Kansas 2011-2015 sample (no 2011-2015 ET read)

Kansas 2011-2015 sample (analysis_plan.md section 2; admitted by the version check). NO 2011-2015 ET IS READ.

Cells: the Kansas quarter sections of Task 0.2 (D03; surface-water flag D09 and regularity as there).
Labels from 2006-2010 (decisions_rep.yaml R11), the Kansas rules shifted five years:
  cohort   LANID irrigated (D04) in >= 4 of 2006-2010, LANID known in all five, LANID and AIM-HPA agreeing (D06),
           corn (D05) in >= 2 of 2008-2010, regular, not served by surface water
  rainfed  cropland in every baseline year with CDL (2008-2010; CDL begins 2008), irrigated <= 2% in every year of
           2006-2010 in both maps (D07)
  controls root-zone storage (gSSURGO), corn years 2008-2010
Thickness: the frozen Kansas Check 2.4 cell-years 2011-2015 (KGS base, D24 SE); thirds re-cut on this cohort's
2011-2015 mean (D26) and poor cell-years re-flagged with those cuts (D25, 15 m).
Deficit: May-September D01, county-area weighted, 2011-2015; dry seasons within these years.
Support sheet as support_sheet.py (Kansas noise and county term; Kansas Stage 1 correlograms, error through the cap).
Writes H:/MSU_GWB/pilot_out/_main/replication/kansas_2011_2015/ and
       pilot/results/complete_round_2026_11/replication/kansas_2011_2015/.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.ks_2011_2015


Roles: {'excluded': 102072, 'rainfed': 17439, 'cohort': 8645}; thirds [30.21382712273362, 52.05535392669063].

                                                  item             value
                    cohort cells with usable thickness              8414
                   rainfed cells with usable thickness             12760
                     cell-years in the Option B design            102215
                 counties (clusters) with cohort cells                37
       dry county-years 2011-2015, all Kansas counties                56
        dry county-years in counties with cohort cells                56
                       cohort cells with mean A < 30 m              2707
                       cohort cells with mean A > 50 m              3016
                                        thirds cut (m)       30.2 / 52.1
       projected reliability diag(G)/diag(S), Option B          0.103642
                smallest eigenvalue of S - G, Option B  175941841.465238
       projected 95% half-width, Option B (median, mm)          9.723991
projected 95% half-width, Option B (10th-90th pct, mm)        6.24-14.02
       projected reliability diag(G)/diag(S), Option A          0.567465
                smallest eigenvalue of S - G, Option A  424615917.326388
       projected 95% half-width, Option A (median, mm)          5.651157
projected 95% half-width, Option A (10th-90th pct, mm)         3.85-7.97
