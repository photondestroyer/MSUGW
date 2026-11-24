# Replication cells, Texas High Plains (no ET read)

Replication cells for Texas High Plains and SW Nebraska (analysis_plan.md sections 2 and 9 step 2). NO ET IS READ.

Same rules as Kansas Task 0.2 (t0_2_cells.py, D03-D09), with each region's inputs (Next stpes.docx table):
  Nebraska  BLM CadNSDI PLSS sections (downloaded_2026-11-23/ne_plss), quartered as Kansas (D03).
  Texas     RRC original land-survey polygons (downloaded_2026-11-23/tx_survey). A polygon that is a regular one-mile
            square (is_square_section) is quartered as a PLSS section; everywhere else in the study counties the
            cells are an 805 m EPSG:5070 grid (half a mile: a quarter-section's side), clipped to the counties and
            to the regular sections. Every cell keeps `source` (section / grid), so the split is recorded.
Attributes and labels as Kansas: root-zone storage (gSSURGO), LANID and AIM-HPA shares 2011-2020, CDL 2011-2015,
cohort / rainfed / crop class / rainfed matching (definitions.py), USGS bottom, Haacker base, land surface.
Kansas-only inputs are left out: KGS sections and extent classes, GMDs (pumping limits come later, per region).
D09 surface-water flag (1.6 km): Texas from TCEQ irrigation diversion points (sw_points). Nebraska has no source
on disk yet (DWEE points of diversion), so there sw_km is NaN, no cell counts as served by surface water, and the
summary says so (cohort counts are then upper bounds).
Texas cohort without the corn test (CORN_RULE; analysis_plan.md section 10).
Writes  H:/MSU_GWB/pilot_out/_main/replication/<region>/cells.{gpkg,parquet}  and the summaries to
        pilot/results/complete_round_2026_11/replication/<region>/.
Run:    PILOT_RUN_MODE=main python -m pilot.replication.rep_cells sw_nebraska|texas_high_plains


59088 survey polygons in the 49 counties, 29266 regular one-mile squares quartered.

Cells 227973: cohort 13827, rainfed 8431 (matched 8214), excluded 205715. By source: {'section': 117064, 'grid': 110909}.

D09: 8230 TCEQ irrigation diversion points; 2270 cells within 1.6 km.
Cohort without the corn test (analysis_plan.md section 10).
