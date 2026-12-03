# Task 1 formulas and filters

Task 1 of 06_Aquifer Thickness and Evapotranspiration_Nov27.docx: eligible panels, support, models a-d.
EXPLORATORY follow-up (analysis_plan.md section 10, row of 2026-11-29, Nov27 plan).

Samples: Kansas 2011-2015 (OpenET v2.0), SW Nebraska, Texas High Plains (v2.1), Kansas 2016-2024 (v2.1,
exploratory, never pooled). Groups fixed from the baseline years; cohort cells that later stopped irrigating kept.
Panel (primary_b.design): cell-years with valid whole-cell July-August ensemble ET (W), usable thickness, the
May-September deficit D (ETo minus rain) and all controls; Abar = cell-mean thickness capped at 70 m.
  a  cohort cells:   Abar x D, rzws x D, corn years x D, limit, limit x D;            cell + county-by-year effects
  b  rainfed cells:  as a
  c  both groups:    Abar x D x Irr, Abar x D, rzws x D (x Irr), corn x D (x Irr), limit, limit x D, limit x Irr,
                     limit x D x Irr, D x Irr;                                         cell + county-by-year effects
  d  as c with county-by-year effects separate for each group (absorbed terms, e.g. D x Irr, dropped and listed)
Contrast: (20 - 70) x 200 x beta (mm of July-August ET, 20 m against 70 m, per 200 mm of deficit). a: cohort slope;
b: rainfed slope; c, d: between-group (Abar x D x Irr), and the group-specific slopes (rainfed Abar x D; cohort the
sum). County clusters, fixest-type small-sample factor (current factor beside), t(G - 1).
Corrected for thickness error (primary_b.corrected; shares 0.5, 0.25, 1.0 spatial and 0.5 independent) for a, c, d;
Texas diagnostics only (plan section 7). c and d fitted on identical effective rows.
Writes pilot/results/nov27_plan/task1/{ledger,support,support_county,models,pool,w_vs_a,manifest}.* + formulas.md.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.models_ad


Panel filters: primary_b.design (see its docstring); thickness cap R10 70 m; usable thickness D25; ET validity >= 80% valid pixels in both months (rep_et); county clusters; fixest factor = df_resid / (n - k).
