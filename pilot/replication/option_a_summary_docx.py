"""Report in the form of pilot_test_summary.docx, extended to Texas and Nebraska, with the Next stpes.docx primary test.
Numbers from replication/option_a (option_a.py), figures from figures_300dpi (option_a_figures.py, report_figures.py).
Writes pilot/aquifer_thickness_TX_NE_summary.docx.
Run:  python -m pilot.replication.option_a_summary_docx"""
import os

import pandas as pd

from .round2_summary_docx import FIG, PILOT, RES, bullet, ci, figure, para, start, table

A = os.path.join(RES, "option_a")
OUT = os.path.join(PILOT, "aquifer_thickness_TX_NE_summary.docx")
NM = {"kansas_2011_2015": "Kansas 2011–2015", "sw_nebraska": "SW Nebraska", "texas_high_plains": "Texas High Plains",
      "kansas_2016_2024": "Kansas 2016–2024 (pilot years)"}
CONF = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains"]


def build():
    doc, bp = start()
    p = pd.read_csv(f"{A}/primary.csv")
    u = p[p.version == "uncorrected"].set_index("sample")
    c = p[p.version != "uncorrected"].set_index("sample")
    pool = pd.read_csv(f"{A}/pool.csv").iloc[0]
    s = pd.read_csv(f"{A}/secondary.csv")
    sec = lambda smp, t: s[(s["sample"] == smp) & (s.test == t)].iloc[0]
    tr = pd.read_csv(f"{A}/yearly_trend.csv").set_index("sample")
    lo_ = pd.read_csv(f"{A}/leave_one_out.csv")
    rf = {k: sec(k, "rainfed placebo (whole cell)") for k in NM}
    C_ = lambda r: ci(r.contrast_mm, r.lo_mm, r.hi_mm)

    doc.add_paragraph("1. Aim", style="Heading 1")
    para(doc, "Main question: does aquifer thickness change how irrigated ET responds when drought hits? The pilot asked it "
              "in Kansas; this report asks it again in two new regions, the Texas High Plains and southwest Nebraska, and in "
              "an earlier Kansas period (2011–2015), with the test defined in Next stpes.docx. Every sample, threshold and "
              "model term was fixed and committed before any ET of these samples was read. OpenET monthly ensemble is the "
              "main ET product (v2.1 for 2016–2024; v2.0 for Kansas 2011–2015).")
    para(doc, "The test. Cohort cells (irrigated in at least 4 of the 5 baseline years); outcome July–August ET over each "
              "cell's baseline-irrigated pixels; cell and county-by-year effects; thickness × seasonal deficit, with "
              "root-zone storage × deficit, baseline corn years × deficit and the pumping limit alone and × deficit; errors "
              "clustered by county. Reported contrast: the July–August ET of a field over 20 m minus one over 70 m of "
              "saturated thickness, per 200 mm more seasonal deficit; expected sign negative. Pooled result: the "
              "inverse-variance mean of the three samples.", italic=True, size=9.5)

    doc.add_paragraph("2. What was done", style="Heading 1")
    bullet(doc, bp, "Samples.",
           "; ".join(f"{NM[k]}: {int(u.loc[k, 'cells']):,} cohort cells, {int(rf[k].cells):,} rainfed cells, "
                     f"{int(u.loc[k, 'counties'])} counties" for k in CONF)
           + ". Texas cells come from the Texas land-survey sections (quartered where they are regular squares, otherwise "
             "an 805 m grid), Nebraska from PLSS quarter sections; Kansas 2011–2015 is labelled from 2006–2010.")
    bullet(doc, bp, "Aquifer thickness A.",
           "Pre-season (January–April) water table by external-drift kriging on a modern surface (Texas: TWDB HPAS 2020 "
           "head; Nebraska: Haacker 2016), chosen on held-out wells before any ET was read, minus the aquifer base (Texas: "
           "TWDB HPAS; Nebraska and Kansas: USGS / KGS), with the second surface giving the base error. Land surface from a "
           "DEM; every well's vertical datum checked. Thirds: " + "; ".join(
               f"{NM[k]} {tr.loc[k, 'thirds_cut_m']} m" for k in CONF) + ".")
    bullet(doc, bp, "OpenET version.",
           "Kansas 2011–2015 uses v2.0; v2.0 and v2.1 were compared over the Kansas cohort in 2016 and 2022 before the "
           "sample was admitted: their difference does not depend on thickness.")
    bullet(doc, bp, "Secondary tests, as Next stpes.docx lists them.",
           "Peak-month ET; whole-cell ET; each of the six ET models; the mean of the four thermal energy-balance models; "
           "the soil-moisture contrast where SMAP exists; thickness without the cap; the test without pumping-limit "
           "cells; the same test on rainfed cropland, where no effect is expected. Leave one county and one year out. "
           "These, the month-by-month and year-by-year analyses and the descriptive curves were run after the primary "
           "result had been seen, so they are exploratory.")
    figure(doc, "fig01_map_samples.png", "Figure 1. Cohort and rainfed cells in the three samples, cohort cells coloured by "
           "mean saturated thickness.")
    figure(doc, "fig04_thickness_hist.png", "Figure 2. Distribution of cohort-cell saturated thickness in each sample: Texas "
           "lies mostly below 30 m, Nebraska mostly above 70 m, and only Kansas spans the 20–70 m contrast.")
    figure(doc, "fig02_kriging_test.png", "Figure 3. Water-table error on held-out wells by kriging method, Texas and Nebraska.")
    figure(doc, "fig03_base_check.png", "Figure 4. Texas: driller-log red-bed picks against the two base surfaces.")
    figure(doc, "fig15_thickness_error_map.png", "Figure 5. Standard error of saturated thickness for each cohort cell.")
    figure(doc, "fig06_version_check.png", "Figure 6. OpenET v2.0 against v2.1 over the Kansas cohort, and their difference "
           "by thickness.")

    doc.add_paragraph("3. Caveats in the approach", style="Heading 1")
    bullet(doc, bp, "The samples barely overlap the contrast.",
           "Texas sits below 30 m and Nebraska mostly above 70 m; the 20-to-70 m contrast is an extrapolation in both, and "
           "only Kansas spans it. Thin and thick cells also sit in different counties, so the county-by-year effects leave "
           "few within-county comparisons.")
    bullet(doc, bp, "Thickness is uncertain relative to the contrast.",
           "The median standard error of thickness is about 9 m in Nebraska, 12 m in Kansas and 14 m in Texas. The "
           "correction for this error removes the bias toward zero but widens the intervals; in Texas it cannot be "
           "computed (the error is larger than the spread of thickness).")
    bullet(doc, bp, "Two OpenET versions.", "Kansas 2011–2015 is on v2.0, the others on v2.1; they are never in one model.")
    bullet(doc, bp, "Intent to treat.", "Every baseline-irrigated cell stays in every year, whether or not it kept "
           "irrigating; a field that stopped irrigating lowers ET without any change in water use per field.")

    doc.add_paragraph("4. Results", style="Heading 1")
    rows = []
    for k in CONF + ["kansas_2016_2024"]:
        corr = (C_(c.loc[k]) if k in c.index and pd.notna(c.loc[k, "contrast_mm"]) else "not computable")
        rows.append([NM[k], C_(u.loc[k]), corr, C_(rf[k]), f"{int(u.loc[k, 'cells']):,} / {int(u.loc[k, 'counties'])}"])
    rows.insert(3, ["Pool of the three samples", ci(pool.contrast_mm, pool.lo_mm, pool.hi_mm) +
                    f"; I² {pool.I2:.2f}", "", "", ""])
    table(doc, ["Primary test (mm, 20 m vs 70 m per 200 mm)", "Estimate (95% CI)", "Corrected for error in A",
                "Rainfed placebo", "Cells / counties"], rows, [1.7, 1.45, 1.4, 1.3, 0.85], keep=True)
    para(doc, "Kansas 2016–2024 is the pilot's own period, whose ET was seen before this round: shown for comparison, not "
              "pooled.", italic=True, size=9)
    figure(doc, "a01_primary_forest.png", "Figure 7. The primary contrast in every sample and pooled, uncorrected (dots) "
           "and corrected for error in thickness (grey diamonds).")
    para(doc, "Every sample points the expected way and the three agree closely (I² " f"{pool.I2:.2f}); none excludes zero "
              f"alone, and their pool does: {ci(pool.contrast_mm, pool.lo_mm, pool.hi_mm)} mm. Leaving out any one county "
              "or year never changes the sign (" + "; ".join(
                  f"{NM[k]} {lo_[lo_['sample'] == k].contrast_mm.min():+.1f} to {lo_[lo_['sample'] == k].contrast_mm.max():+.1f}"
                  .replace("-", "−") for k in CONF) + " mm). The rainfed placebo, where no effect is expected, is near zero "
              f"in Kansas 2011–2015 ({C_(rf['kansas_2011_2015'])}) but about as negative as the primary in Nebraska "
              f"({C_(rf['sw_nebraska'])}) and Texas ({C_(rf['texas_high_plains'])}).")
    srows = []
    for t, lab in [("peak month", "Peak-month ET"), ("whole-cell ET", "Whole-cell ET"),
                   ("thermal mean (4 models)", "Thermal mean (4 models)"), ("thickness uncapped", "Thickness uncapped"),
                   ("soil-moisture contrast (peak month)", "Soil-moisture contrast"),
                   ("without pumping-limit cells", "Without pumping-limit cells")]:
        srows.append([lab] + [C_(sec(k, t)) if len(s[(s["sample"] == k) & (s.test == t)]) else "no SMAP" for k in NM])
    mods = [m for m in ("eemetric", "ssebop", "geesebal", "disalexi", "ptjpl", "sims")]
    srows.append(["Six ET models: negative / excluding zero"] + [
        f"{sum(sec(k, 'model ' + m).contrast_mm < 0 for m in mods)} / "
        f"{sum(sec(k, 'model ' + m).hi_mm < 0 for m in mods)} of 6" for k in NM])
    table(doc, ["Secondary test (mm)"] + [NM[k].replace(" (pilot years)", "*") for k in NM], srows,
          [1.6, 1.3, 1.3, 1.3, 1.3], keep=True)
    para(doc, "* the pilot's own period. Without pumping-limit cells: Nebraska keeps 6 counties and Texas 9, too few for a "
              "reliable interval. The range across ET models is not a confidence interval.", italic=True, size=9)
    figure(doc, "a02_secondary_tests.png", "Figure 8. Every secondary test, by sample; each row changes one thing from the "
           "primary.")
    figure(doc, "a03_et_by_soil_moisture.png", "Figure 9 (descriptive). Peak-month ET against regional soil moisture S: "
           "rainfed, thin and thick cohort cells; mean of county means per decile of S, bars 95% across counties. "
           "Irrigation keeps cohort ET far above rainfed land; thin cells lie below thick cells in Texas and in most "
           "Kansas deciles, and the two cross in Nebraska.")
    para(doc, "The descriptive surface (Figures 10–11) fits July–August ET to deficit and thickness with year effects only. "
              "It compares places, so geography confounds it; the contrasts above are the design-based result. Within each "
              "sample's thickness range, thicker aquifer goes with higher irrigated ET, most clearly in Kansas, where the gap "
              "between 20 m and 70–100 m cells widens with deficit in the pilot years.")
    figure(doc, "a04_surface.png", "Figure 10 (descriptive). July–August ET against seasonal deficit at fixed thickness, "
           "within each sample's 5–95% thickness range.")
    figure(doc, "a05_surface_difference.png", "Figure 11 (descriptive). Difference from the thinnest level shown, with 95% "
           "intervals.")
    mo = pd.read_csv(f"{A}/by_month.csv")
    figure(doc, "a06_by_month.png", "Figure 12 (exploratory). The test month by month, May–September, each month's ET on "
           "that month's deficit.")
    para(doc, "By month, the negative contrasts fall in July and August (Kansas 2011–2015 July " + ci(
        *mo.query("sample == 'kansas_2011_2015' and month == 7")[["contrast_mm", "lo_mm", "hi_mm"]].iloc[0]) + " mm; Texas "
              "August " + ci(*mo.query("sample == 'texas_high_plains' and month == 8")[["contrast_mm", "lo_mm",
                                                                                          "hi_mm"]].iloc[0])
              + " mm; Kansas pilot years August " + ci(*mo.query("sample == 'kansas_2016_2024' and month == 8")[
                  ["contrast_mm", "lo_mm", "hi_mm"]].iloc[0]) + " mm); May and June lean positive. With 20 comparisons, "
              "a few borderline months are expected by chance.")
    figure(doc, "a07_yearly_gap.png", "Figure 13 (exploratory). Thin-minus-thick July–August ET anomaly of cohort cells, each "
           "year against its seasonal deficit, with the trend across years.")
    para(doc, "Year to year, the thin-minus-thick gap does not widen in drier years in any sample (trend per 200 mm: "
              + "; ".join(f"{NM[k]} {ci(tr.loc[k, 'slope_per_200mm'], tr.loc[k, 'lo'], tr.loc[k, 'hi'])}" for k in NM)
              + " mm). Single years move a lot, so one dry year proves little.")
    figure(doc, "a08_irrigated_share.png", "Figure 14 (descriptive). Share of historically irrigated cells among irrigated "
           "and rainfed cropland, by saturated thickness.")
    para(doc, "Thickness strongly predicts how much cropland is irrigated in every sample: from about 1 in 7 cells on the "
              "thinnest aquifer to 3 in 4 or more above 60 m.")

    doc.add_paragraph("5. Inference", style="Heading 1")
    para(doc, f"The pooled primary test is negative and excludes zero: {ci(pool.contrast_mm, pool.lo_mm, pool.hi_mm)} mm of "
              "July–August ET for a 20 m against a 70 m field per 200 mm more deficit, with no disagreement between the "
              "three samples. That is about 1% of July–August ET in a dry year. No sample is decisive alone, leaving out "
              "any county or year keeps the sign, and the direction agrees with the pilot and with Mieno et al. Two things "
              "limit what it shows. First, in Nebraska and Texas the rainfed placebo is about as negative as the primary, so "
              "there the effect cannot be told apart from differences between places that would affect any field. Kansas, "
              "where the placebo is near zero, carries the evidence for groundwater. Second, the effect does not grow from "
              "year to year with drought and sits in July–August only. The result supports a small effect of aquifer "
              "thickness on dry-summer ET; it does not support a large one.")

    doc.add_paragraph("6. Why it falls short", style="Heading 1")
    bullet(doc, bp, "Little contrast inside counties.", "Texas and Nebraska each cover one end of the thickness range; the "
           "20–70 m contrast rests on Kansas and on few within-county comparisons elsewhere.")
    bullet(doc, bp, "Error in thickness.", "It halves the reliability of the thickness term in Kansas, leaves Nebraska's "
           "correction modest, and cannot be corrected in Texas.")
    bullet(doc, bp, "The wrong margin.", "Fields over thin aquifer are irrigated far less often (Figure 14); farmers may "
           "protect ET on the fields they keep and give up area, which a fixed cohort of fields measures only weakly.")
    bullet(doc, bp, "Stress the ET products miss.", "The thermal energy-balance models (eeMETRIC, SSEBop) show the largest "
           "effects in Kansas; the ensemble averages them with models that follow weather more than crop stress.")

    doc.add_paragraph("7. Kansas: pilot and 2011–2015 side by side", style="Heading 1")
    k1, k0 = "kansas_2016_2024", "kansas_2011_2015"
    table(doc, ["", "Kansas 2016–2024 (pilot years)", "Kansas 2011–2015"], [
        ["Role", "Generated the hypothesis; ET seen before", "New period, fixed in advance"],
        ["OpenET version", "v2.1", "v2.0 (version check passed)"],
        ["Cohort labels", "Irrigated ≥ 4 of 2011–2015; corn ≥ 2 of 2013–2015", "Irrigated ≥ 4 of 2006–2010; corn ≥ 2 of 2008–2010"],
        ["Drought years", "No 2011–2012-type drought", "Includes 2011 and 2012"],
        ["Primary test", C_(u.loc[k1]), C_(u.loc[k0])],
        ["Corrected for error in A", C_(c.loc[k1]), C_(c.loc[k0])],
        ["Rainfed placebo", C_(rf[k1]), C_(rf[k0])],
        ["Peak-month ET", C_(sec(k1, "peak month")), C_(sec(k0, "peak month"))],
        ["Thermal mean", C_(sec(k1, "thermal mean (4 models)")), C_(sec(k0, "thermal mean (4 models)"))]],
          [1.6, 2.55, 2.55], keep=True)

    doc.add_paragraph("8. Next steps", style="Heading 1")
    bullet(doc, bp, "Measure the margin that moves.", "Model whether fields stop irrigating, by thickness and drought, "
           "beside ET of the fields that keep irrigating.")
    bullet(doc, bp, "Thermal ET as a co-primary outcome.", "Specify it in advance for a new sample.")
    bullet(doc, bp, "Thickness where the contrast lives.", "More pre-season wells in Texas, where the water table dominates "
           "the thickness error; a sample spanning 20–70 m within counties.")

    para(doc, "Uncertainty calculations", bold=True, after=2)
    for lead, txt in [
        ("1. Uncertainty in aquifer thickness.", "A = water-table elevation − aquifer base; SE(A) = √(SE_watertable² + "
         "SE_base²). SE_watertable = kriging SE scaled so 95% of held-out wells fall within ±1.96 SE; SE_base from the "
         "spread between the two base surfaces, half assigned to the base used."),
        ("2. Uncertainty in the regression coefficients.", "Cluster-robust covariance clustered by county: V = (X'X)⁻¹ · "
         "[Σ_county (X_g'e_g)(X_g'e_g)'] · (X'X)⁻¹ · G/(G−1) · (n−1)/(n−k−n_FE); intervals use t with G − 1 degrees of "
         "freedom."),
        ("3. Correction for error in A.", "Errors drawn per cell with each region's spatial correlograms; with S = X'X "
         "after the fixed effects and G = E[U'U], β_corrected = (S − G)⁻¹ X'y, reported only when S − G is positive "
         "definite."),
        ("4. Pooling.", "θ = Σ wᵢθᵢ / Σ wᵢ with wᵢ = 1/SEᵢ²; heterogeneity Q and I² = (Q − df)/Q.")]:
        para(doc, txt, lead=lead + " ", after=3)
    para(doc, "Sources: pilot/results/complete_round_2026_11/replication/option_a/ (primary, pool, secondary, "
              "leave_one_out, by_month, yearly_gap, s_deciles, surface, cohort_share); figures at 300 dpi in "
              "replication/figures_300dpi/.", italic=True, size=8.5)
    doc.save(OUT)
    print("wrote", os.path.abspath(OUT))


if __name__ == "__main__":
    build()
