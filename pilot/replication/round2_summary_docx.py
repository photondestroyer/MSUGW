"""Round 2 summary in the style of pilot/pilot_test_summary.docx (same template: page, fonts, heading and caption
styles, bullet numbering). Numbers come from the saved result CSVs; figures from replication/figures_300dpi/.
Writes pilot/round2_replication_summary.docx.
Run:  python -m pilot.replication.round2_summary_docx   (after report_figures with REPORT_FIG_DPI=300)"""
import copy
import os

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

PILOT = os.path.join(os.path.dirname(__file__), "..")
RES = os.path.join(PILOT, "results", "complete_round_2026_11", "replication")
FIG = os.path.join(RES, "figures_300dpi")
TEMPLATE = os.path.join(PILOT, "pilot_test_summary.docx")
OUT = os.path.join(PILOT, "round2_replication_summary.docx")


def numbers(suffix=""):
    """suffix "" = the registered model; "_dxirr" = the completed model (+ D x Irr, plan section 10, 2026-11-25)."""
    r = pd.read_csv(f"{RES}/primary_B{suffix}/results.csv")
    prim = r[(r.version == "uncorrected") & (r.se_type == "current")].set_index("sample")
    corr = r[(r.version == "corrected (share 0.5)") & (r.se_type == "current")].set_index("sample")
    pool = pd.read_csv(f"{RES}/primary_B{suffix}/pool.csv").iloc[0]
    sens = pd.read_csv(f"{RES}/secondary_B{suffix}/sensitivity.csv").set_index("sample")
    sec = pd.read_csv(f"{RES}/secondary_B{suffix}/results.csv")
    return prim, corr, pool, sens, sec


def extras():
    """Option A pool (Next stpes.docx primary), Nebraska with UNL-CSD wells, datum check, literature table."""
    global KS16
    rr = {}
    for m in ("", "_dxirr"):
        t = pd.read_csv(f"{RES}/primary_B{m}_kansas_2016_2024/results.csv")
        rr[m] = t[(t.version == "uncorrected") & (t.se_type == "current")].iloc[0]
    KS16 = dict(reg=rr[""], cmp=rr["_dxirr"],
                boot=pd.read_csv(f"{RES}/primary_B_dxirr_kansas_2016_2024/bootstrap.csv").iloc[0])
    oa = pd.read_csv(f"{RES}/option_A_pool/pool.csv").iloc[0]
    oan = pd.read_csv(f"{RES}/option_A_pool_necsd/pool.csv").iloc[0]
    oan_s = pd.read_csv(f"{RES}/option_A_pool_necsd/samples.csv").set_index("sample")
    r = pd.read_csv(f"{RES}/primary_B_dxirr_necsd/results.csv")
    bn = r[(r.version == "uncorrected") & (r.se_type == "current")].set_index("sample")
    bnp = pd.read_csv(f"{RES}/primary_B_dxirr_necsd/pool.csv").iloc[0]
    dcov = pd.read_csv(f"{RES}/datum_check/coverage.csv")
    nflag = len(pd.read_csv(f"{RES}/datum_check/flagged_wells.csv"))
    lit = pd.read_csv(f"{RES}/literature/literature_comparison.csv")
    return oa, oan, oan_s, bn, bnp, dcov, nflag, lit


def ci(e, lo, hi):
    f = lambda v: f"{v:+.1f}".replace("-", "−")
    return f"{f(e)} ({f(lo)} to {f(hi)})"


def start():
    doc = Document(TEMPLATE)
    bullet_ppr = None
    for p in doc.paragraphs:
        if p.style.name == "List Paragraph" and p._p.pPr is not None and p._p.pPr.numPr is not None:
            bullet_ppr = copy.deepcopy(p._p.pPr)
            break
    assert bullet_ppr is not None, "template has no bullet paragraph"
    body = doc.element.body
    for el in list(body):
        if el.tag != qn("w:sectPr"):
            body.remove(el)
    return doc, bullet_ppr


def para(doc, text="", style=None, lead=None, italic=False, size=None, after=None, bold=False):
    p = doc.add_paragraph(style=style)
    if lead:
        p.add_run(lead).bold = True
    r = p.add_run(text)
    r.italic, r.bold = italic, bold
    if size:
        r.font.size = Pt(size)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def bullet(doc, ppr, lead, text):
    p = doc.add_paragraph()
    p._p.insert(0, copy.deepcopy(ppr))          # template's List Paragraph style + bullet numbering
    p.add_run(lead + " ").bold = True
    p.add_run(text)
    return p


def figure(doc, name, caption):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(FIG, name), width=Inches(6.7))
    doc.add_paragraph(caption, style="Caption")


def shade(cell, fill):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(sh)


def borders(t):
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "BFBFBF")
        b.append(e)
    t._tbl.tblPr.append(b)


def keep_together(t):
    """Word keeps a table on one page when every row but the last is keep-with-next."""
    for row in t.rows[:-1]:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True


def table(doc, header, rows, widths, merge=(), keep=False):
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borders(t)
    for i, row in enumerate([header] + rows):
        for j, txt in enumerate(row):
            c = t.cell(i, j)
            c.width = Inches(widths[j])
            run = c.paragraphs[0].add_run(str(txt))
            run.font.size = Pt(8.5)
            run.bold = i == 0
            if i == 0:
                shade(c, "DCE6F1")
            elif i % 2 == 0:
                shade(c, "F7F7F7")
    for i, j0, j1 in merge:                       # row i: cells j0..j1 hold one value (text in j0, others empty)
        t.cell(i, j0).merge(t.cell(i, j1))
        cell = t.cell(i, j0)
        for p in cell.paragraphs[1:]:
            if not p.text:
                p._p.getparent().remove(p._p)
    if keep:
        keep_together(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def build():
    K, N, T = "kansas_2011_2015", "sw_nebraska", "texas_high_plains"
    reg = numbers("")              # as registered
    cmp_ = numbers("_dxirr")       # completed model (+ D x Irr; departure 2026-11-25, after the results)

    def P(m, s, which="prim"):
        t = (m[0] if which == "prim" else m[1])
        return ci(t.loc[s, "contrast_mm"], t.loc[s, "lo_mm"], t.loc[s, "hi_mm"])

    def POOL(m):
        p = m[2]
        return ci(p.contrast_mm, p.lo_mm, p.hi_mm)

    def SEC(m, s, test):
        sec = m[4]
        r = sec[(sec["sample"] == s) & (sec.test == test) & (sec.version == "uncorrected")].iloc[0]
        return ci(r.contrast_mm, r.lo_mm, r.hi_mm)

    def BOOT(m, s, nd=3):
        return f"{m[3].loc[s, 'p']:.{nd}f}"

    def SPLIT(s):
        spec = pd.read_csv(f"{RES}/primary_B/spec_check/dxirr_check.csv")
        r = spec[(spec["sample"] == s) & (spec.spec == "county-year x Irr effects")].iloc[0]
        return ci(r.contrast_mm, r.lo_mm, r.hi_mm)

    cp = cmp_[2]
    pool_txt = f"{cp.contrast_mm:+.1f} mm ({cp.lo_mm:+.1f} to {cp.hi_mm:+.1f})".replace("-", "−")
    oa, oan, oan_s, bn, bnp, dcov, nflag, lit = extras()
    oa_txt = ci(oa.contrast_mm, oa.lo_mm, oa.hi_mm) + " mm"

    doc, bp = start()
    doc.add_paragraph("Round 2 replication: Texas High Plains, SW Nebraska and Kansas 2011–2015", style="Title")
    para(doc, "Summary of results, 25 November 2026. Analysis plan commit 4e2e7ef; pre-ET boundary commit f8017c2; "
              "completed model added 25 November 2026 after the results (plan section 10).", italic=True, size=9, after=6)

    doc.add_paragraph("1. Aim", style="Heading 1")
    para(doc, "Main question, unchanged from the pilot: does aquifer thickness change how irrigated ET responds when "
              "drought hits? Round 2 tests the pilot's hypothesis and methods on data nobody had looked at: the Texas "
              "High Plains and SW Nebraska (2016–2024, OpenET v2.1) and Kansas 2011–2015 (OpenET v2.0, which adds the "
              "2011–2012 drought). Every rule was written down and committed before any of their ET was read. The primary "
              "test is Option B: the thickness slope of irrigated fields minus that of rainfed fields in the same county "
              "and year, so that anything thin-aquifer land does in drought regardless of pumping cancels out. After the "
              "results, the model was completed with the deficit × irrigated term the registered list had left out; both "
              "versions are reported.")

    doc.add_paragraph("2. What was done", style="Heading 1")
    bullet(doc, bp, "Samples and cells.",
           "Texas: 49 counties; cells are quarters of clean one-mile survey sections (220–300 ha, fill ≥ 0.97) or "
           "squares of an 805 m grid; cohort = irrigated (LANID) in at least 4 of 2011–2015, any crop (the corn rule "
           "would have kept only the northern Panhandle, R04). Nebraska: 13 counties, PLSS quarter sections, corn rule "
           "kept. Kansas 2011–2015: the Kansas rules moved back five years (labels 2006–2010, corn 2008–2010). "
           "Rainfed = cropland every baseline year and at most 2% irrigated in both maps. Cells served by surface water "
           "were dropped (TCEQ diversion points, Nebraska surface-water-right tracts, WIMAS). In the model: Kansas 8,352 "
           "cohort and 12,618 rainfed cells in 37 counties; Nebraska 6,716 and 2,324 in 13; Texas 3,522 and 4,027 in 36.")
    figure(doc, "fig01_map_samples.png",
           "Figure 1. Cohort cells coloured by mean saturated thickness (capped at 70 m); rainfed cells grey. Kansas "
           "cohort cells span the whole colour range, Nebraska's sit mostly at the cap and Texas's are mostly thin.")
    bullet(doc, bp, "Aquifer thickness A.",
           "Water table by external-drift kriging on a modern surface S (TWDB 2020 head in Texas, Haacker 2016 in "
           "Nebraska), chosen on wells S could not have seen (first measured after S and more than 1 km from older wells): "
           "median held-out error 5.6 against 7.3 m for the pilot's method in Texas, 1.5 against 4.7 m in Nebraska. Kriging "
           "SE scaled so 95% of held-out wells fall inside ±1.96 SE (scale 1.12 Texas, 1.17 Nebraska). Base: TWDB HPAS "
           "v2 in Texas, chosen after a driller-log check (27,663 red-bed picks: surface error SD 8.7 m against 17.9 m for "
           "the 1998 USGS base); USGS in Nebraska with Haacker as the second surface. Cell-years with SE above 15 m or more "
           "than 8 km from a well were dropped. Kansas keeps the pilot's kriging and KGS base. Thickness enters as Abar, "
           "the cell mean, capped at 70 m.")
    figure(doc, "fig02_kriging_test.png",
           "Figure 2. Held-out water-table error by method on wells the base surface never saw. Method A (blue) was adopted "
           "for both regions. Nebraska's RMSE is set by a few large errors under every method.")
    figure(doc, "fig03_base_check.png",
           "Figure 3. Texas driller logs: first red-bed pick minus each base surface. TWDB is centred near zero and half as "
           "wide as USGS. Robust SD is shown before the 3.3 m single-pick noise is removed.")
    figure(doc, "fig04_thickness_hist.png",
           "Figure 4. Mean saturated thickness of cohort cells, before the cap; dashed lines at 20 and 70 m. Within the "
           "20–70 m contrast: 65% of Kansas cells, 35% of Nebraska's, 28% of Texas's. Texas cohort cells sit mostly "
           "below 30 m, where their thickness SE (about 17 m) is larger than the spread of thickness.")
    figure(doc, "fig15_thickness_error_map.png",
           "Figure 15. Standard error of saturated thickness for each cohort cell over its usable years, and the base "
           "surface's share of that error. Nebraska's thickness is the most precise (median 8.6 m) and nearly all of its "
           "error is the base; Texas's is the least precise (14.0 m), with the water table the larger part.")
    bullet(doc, bp, "Nebraska water levels from UNL-CSD (after the results).",
           "Next stpes.docx names UNL-CSD levels for Nebraska, but the registered run used NWIS only: the status rule "
           "('Static') and USGS-number well ids dropped every UNL-CSD record. Added as a sensitivity on 25 November "
           "(plan section 10): Nebraska wells rise from 1,605 to 2,724, cohort cell-years with poor thickness fall from "
           "20% to 18%, and every Nebraska result moves by less than 0.6 mm (section 4).")
    bullet(doc, bp, "Vertical datum and land surface of every well.",
           "Water-table elevation is DEM land surface (GLO30) minus depth to water, at wells and cells alike, so a well's "
           "reported elevation and its datum never enter thickness. What can matter is a mislocated well or an offset "
           "between datums, so the DEM was compared with each source's reported land surface:")
    table(doc, ["Wells used for thickness", "Wells", "With reported elevation", "Median DEM − reported, m",
                "Robust SD, m", "Off by > 10 m"],
          [[r.region, f"{r.wells_used:,}", f"{r.share:.0%}", f"{r.median_m:+.2f}".replace("-", "−"),
            f"{r.robust_sd_m:.2f}", f"{r.flagged_gt_10m}"] for r in dcov.itertuples()],
          [2.3, 0.7, 1.0, 1.1, 0.8, 0.8], keep=True)
    para(doc, "Datum offsets are below 0.6 m everywhere, against base errors of 7–17 m. In Kansas, NAVD88 wells sit "
              "0.38 m from NGVD29 wells, the known shift between the two datums. Nebraska's USGS wells show the most "
              f"likely mislocations (3.2% off by more than 10 m); all {nflag} flagged wells are listed in "
              "datum_check/flagged_wells.csv.", italic=True, size=9)
    bullet(doc, bp, "Pre-registration and blinding.",
           "Option B was chosen as primary from the Kansas pilot alone (its rainfed placebo, −4.2 mm, was close to the "
           "cohort's −5.7 mm) and committed in the analysis plan (4e2e7ef). Cells, thickness, pumping limits, support "
           "sheets and the replication decision log (R00–R13) were committed (f8017c2) before any Round 2 ET was read. "
           "Kansas decisions D01–D36 apply unless an R entry replaces them.")
    bullet(doc, bp, "Pumping limits.",
           "Only mandatory volumetric caps of at most 2 acre-feet per acre count (R13): High Plains UWCD and North Plains "
           "GCD (1.5 acre-feet, 2016–2024) and Panhandle GCD (1 acre-foot, 2024) in Texas; Upper, Middle and Lower "
           "Republican NRD allocations and Union Township (Tri-Basin) in Nebraska; the Sheridan 6 LEMA (from 2013) in "
           "Kansas. Capped every year: 84% of Texas and 49% of Nebraska cohort cells; 144 Kansas cells.")
    bullet(doc, bp, "Support sheets and the OpenET version check.",
           "Projected 95% half-widths before ET: 9.7 mm (Kansas), 10.1 (Nebraska), 24.1 (Texas). Kansas 2011–2015 has "
           "only OpenET v2.0, so both versions were extracted over the Kansas cohort for 2016 and 2022: v2.1 − v2.0 = "
           "+2.3 mm (0.7%), slope on thickness −0.013 mm per m (−0.034 to +0.007). Both pre-set conditions pass, so "
           "Kansas 2011–2015 joins the pool; the versions are never mixed in one model.")
    figure(doc, "fig05_power.png",
           "Figure 5. Projected (grey: median and 10th–90th percentile of simulations using the pilot's ET noise) and "
           "observed (blue) 95% half-widths of the registered primary contrast.")
    figure(doc, "fig06_version_check.png",
           "Figure 6. OpenET v2.0 against v2.1 for Kansas cohort cell-years (left) and their difference by thickness (right).")
    bullet(doc, bp, "ET and models.",
           "Outcome: July + August ensemble ET over the whole cell (≥ 80% valid pixels; valid for over 99% of "
           "cell-years). Registered Option B: cell and county-by-year effects; Abar × deficit × irrigated (target), "
           "Abar × deficit, root-zone storage × deficit (and × irrigated), corn years × deficit (and × "
           "irrigated), pumping-limit terms; county-clustered errors, t with G − 1 df. Contrast = β × (20 − 70 m) "
           "× 200 mm. Then Option A and the secondary tests, and the pilot's monthly models (C1, P1, J1, T1) in Texas and "
           "Nebraska with SMAP L3E.")
    bullet(doc, bp, "Completed model (after the results).",
           "A specification check showed the registered list omits deficit × irrigated, the two-way term beneath the "
           "target interaction, which county-by-year effects cannot absorb because irrigated and rainfed cells share each "
           "county-year. The term was added and every Option B-form test re-run (primary, error correction, leave-one-out, "
           "pool, bootstrap, each ET model, thermal mean, peak month, uncapped, without capped cells, Texas crop classes); "
           "cohort-only and rainfed-only tests are unaffected. Recorded as a dated departure in plan section 10; the "
           "registered results stay on file.")

    doc.add_paragraph("3. Caveats in the approach", style="Heading 1")
    bullet(doc, bp, "The completed model was chosen after the results.",
           "Adding deficit × irrigated corrects a gap in the registered term list, but the decision was made after the "
           "ET was read, so the completed results are not confirmatory in the way the registered ones are.")
    bullet(doc, bp, "The samples cover different parts of the thickness range.",
           "Only Kansas spans 20–70 m. Nebraska sits mostly above 70 m, where the cap flattens the variation. Texas sits "
           "below 30 m with thickness error larger than its spread, so no error correction exists there and Texas cannot "
           "test the question.")
    bullet(doc, bp, "Few clusters in Nebraska.",
           "13 counties and only 2,324 rainfed cells, unevenly spread (Custer, Dawson and Lincoln have 1–21 each).")
    bullet(doc, bp, "Pumping caps.",
           "Most Texas and half of Nebraska cohort cells are under a volumetric cap every year; a cap can bind before "
           "thickness does and hide a thickness effect. Dropping capped cells leaves Nebraska with 6 counties.")
    bullet(doc, bp, "Thickness is an aquifer condition, not well capacity.",
           "Pumping limits, well age, crop choice and farm finance can all travel with thickness.")
    bullet(doc, bp, "Intent to treat.",
           "As in the pilot, every historically irrigated cell is kept in every year, including any that stopped irrigating.")

    doc.add_paragraph("4. Results", style="Heading 1")
    hdr = ["Test (ensemble ET; mm, 20 vs 70 m per 200 mm deficit)", "Kansas 2011–15", "SW Nebraska", "Texas", "Verdict"]
    rows = [
        ["Primary, Option B, as registered", P(reg, K), P(reg, N), P(reg, T), "Excludes zero in Kansas and Nebraska"],
        ["Primary, completed model (+ deficit × irrigated; after the results)", P(cmp_, K), P(cmp_, N), P(cmp_, T),
         "Includes zero in every sample"],
        [f"Pool, as registered (I² = {reg[2].I2:.2f})", POOL(reg), "", "", "Excludes zero; samples differ"],
        [f"Pool, completed model (I² = {cmp_[2].I2:.2f}; random effects identical)", POOL(cmp_), "", "",
         "Just excludes zero; samples agree"],
        [f"Next-steps primary (Option A), pool of the three (I² = {oa.I2:.2f})", ci(oa.contrast_mm, oa.lo_mm, oa.hi_mm),
         "", "", "Just excludes zero; as Next stpes.docx defines it"],
        ["Nebraska with UNL-CSD wells: completed B / Option A (after the results)", "unchanged",
         f"{ci(bn.loc['sw_nebraska', 'contrast_mm'], bn.loc['sw_nebraska', 'lo_mm'], bn.loc['sw_nebraska', 'hi_mm'])} / "
         f"{ci(oan_s.loc['sw_nebraska', 'contrast_mm'], oan_s.loc['sw_nebraska', 'lo_mm'], oan_s.loc['sw_nebraska', 'hi_mm'])}",
         "unchanged", f"Pools {ci(bnp.contrast_mm, bnp.lo_mm, bnp.hi_mm)} / {ci(oan.contrast_mm, oan.lo_mm, oan.hi_mm)}"],
        ["Corrected for error in A (share 0.5): registered", P(reg, K, "corr"), P(reg, N, "corr"), "Not computable", "Size only"],
        ["Corrected for error in A (share 0.5): completed", P(cmp_, K, "corr"), P(cmp_, N, "corr"), "Not computable", "Size only"],
        ["Wild cluster bootstrap p: registered / completed", f"{BOOT(reg, K)} / {BOOT(cmp_, K)}",
         f"{BOOT(reg, N)} / {BOOT(cmp_, N)}", f"{BOOT(reg, T, 2)} / {BOOT(cmp_, T, 2)}", "Completed: not significant alone"],
        ["County-year effects split by irrigated/rainfed (check)", SPLIT(K), SPLIT(N), SPLIT(T), "Near zero"],
        ["Secondary: Option A (cohort only, irrigated pixels)", SEC(reg, K, "Option A (cohort, irrigated pixels)"),
         SEC(reg, N, "Option A (cohort, irrigated pixels)"), SEC(reg, T, "Option A (cohort, irrigated pixels)"),
         "Includes zero (unaffected)"],
        ["Secondary: rainfed placebo", SEC(reg, K, "rainfed placebo (whole cell)"), SEC(reg, N, "rainfed placebo (whole cell)"),
         SEC(reg, T, "rainfed placebo (whole cell)"), "Includes zero (unaffected)"],
        ["Secondary, completed: thickness uncapped", SEC(cmp_, K, "uncapped thickness"), SEC(cmp_, N, "uncapped thickness"),
         SEC(cmp_, T, "uncapped thickness"), "Near zero"],
        ["Secondary, completed: peak month only", SEC(cmp_, K, "peak month (whole cell)"),
         SEC(cmp_, N, "peak month (whole cell)"), SEC(cmp_, T, "peak month (whole cell)"), "Includes zero"],
        ["Secondary, completed: thermal mean (4 models)", SEC(cmp_, K, "thermal mean July+August"),
         SEC(cmp_, N, "thermal mean July+August"), SEC(cmp_, T, "thermal mean July+August"), "Excludes zero in Nebraska"],
        ["Per ET model, completed", "All six negative; 2 exclude zero (PT-JPL, SIMS)",
         "All six negative; 3 exclude zero (eeMETRIC, SSEBop, geeSEBAL)", "All include zero", "Sign consistent"],
        ["Pilot monthly models C1 / P1 (thin − thick third)", "Not run (no SMAP before 2015)",
         "+2.3 (−1.1 to +5.7) / +3.6 (−8.6 to +15.9)", "+16.6 (−11.6 to +44.8) / +3.9 (−15.1 to +23.0)",
         "No effect (exploratory)"],
    ]
    table(doc, hdr, rows, [1.9, 1.15, 1.15, 1.15, 1.35], merge=[(3, 1, 3), (4, 1, 3), (5, 1, 3)], keep=True)
    para(doc, "Option A, cohort-only and rainfed-only tests contain no irrigated term and are the same under both "
              "models. Observed 95% half-widths of the registered primary were 4.3 mm (Kansas), 6.5 (Nebraska) and 28.4 "
              "(Texas), against projected 9.7, 10.1 and 24.1. Nebraska monthly models are corrected for error in A; Texas "
              "is uncorrected only, because its error exceeds its spread.", italic=True, size=9)
    figure(doc, "fig07_primary_forest.png",
           "Figure 7. The primary contrast as registered (grey) and with the model completed (blue), by sample and pooled; "
           "hollow dot = interval includes zero. Completing the model halves the Kansas contrast and cuts Nebraska's by "
           "two-thirds; the samples then agree (I² falls from 0.70 to 0), and the pool of the three is "
           + pool_txt + ".")
    figure(doc, "fig14_option_A_forest.png",
           "Figure 14. The primary test as Next stpes.docx defines it (Option A: cohort cells, ET over baseline-irrigated "
           "pixels) in the four samples, and pooled. No confirmatory sample excludes zero alone; the pool is "
           + oa_txt + " with no heterogeneity, and " + ci(oan.contrast_mm, oan.lo_mm, oan.hi_mm) +
           " mm with Nebraska's UNL-CSD wells. Kansas 2016–2024 (the pilot years, exploratory) is shown, never pooled.")
    para(doc, "The two designs now agree: the Next-steps primary (Option A) pools to " + oa_txt + ", and the completed "
              "Option B to " + pool_txt + ". Both are small, consistent across samples and only just exclude zero.")
    para(doc, "Without deficit × irrigated, the target coefficient had to carry the ordinary difference in how irrigated "
              "and rainfed land respond to a dry summer, scaled by thickness; because thickness is never near zero, that "
              "difference loaded onto the thickness term. That is why the registered contrasts were large and differed "
              "between samples. Once the term is in, Kansas (−2.3 mm) and Nebraska (−4.8 mm) each include zero, but they "
              "point the same way, and pooled with Texas they just exclude zero.")
    figure(doc, "fig08_spec_check.png",
           "Figure 8. The specification check that found the omission: registered model, + deficit × irrigated (the "
           "completed model), and county-year effects split by irrigated and rainfed land. Only the registered model has "
           "filled dots (interval excludes zero).")
    figure(doc, "fig09_binned_response.png",
           "Figure 9 (descriptive). Within-cell slope of July–August ET on the seasonal deficit, by fifth of cohort "
           "thickness, irrigated (blue) and rainfed (orange); no county-year effects. Rainfed land, which pumps nothing, "
           "shifts with thickness much as irrigated land does, which is why the rainfed comparison matters and why the "
           "irrigated-minus-rainfed difference that remains is small.")
    figure(doc, "fig10_leave_one_out.png",
           "Figure 10. Completed model with one county (dots) or one year (diamonds) left out. Every Kansas and Nebraska "
           "estimate stays negative: Kansas −7.6 (2015 out) to −0.6 (2011 out), Nebraska −6.9 (2020 out) to −2.0 "
           "(2019 out).")
    figure(doc, "fig11_secondary_forest.png",
           "Figure 11. Completed model: secondary tests and each OpenET model, Kansas and Nebraska; blue line = completed "
           "primary, filled dot = interval excludes zero, panels on different scales. Every ET model is negative. In "
           "Nebraska the thermal energy-balance models (eeMETRIC, SSEBop, geeSEBAL) exclude zero and their mean is "
           "−8.0 mm (−14.0 to −2.0); removing the cap or using the peak month takes Nebraska to about zero.")
    figure(doc, "fig12_monthly_models.png",
           "Figure 12 (exploratory). The pilot's monthly contrasts, thin minus thick third, peak-month ET. Every interval "
           "includes zero. Nebraska P1 and Texas C1 are evaluated just outside one third's observed range.")
    figure(doc, "fig13_dry_year_gap.png",
           "Figure 13. Extra July–August ET lost by a 20 m field compared with a 70 m field in a dry year (90th-percentile "
           "deficit) against a median year. Completed model (blue): 3.9 mm (1.2% of July–August ET) in Kansas and "
           "4.8 mm (1.5%) in Nebraska, both intervals reaching below zero. Registered (grey): 8.5 and 13.8 mm.")

    doc.add_paragraph("5. Inference", style="Heading 1")
    para(doc, "Under the registered model, the primary test supported the hypothesis in Kansas 2011–2015 and Nebraska, "
              "but that model left out a term its own design needs. With the model completed, neither sample excludes zero "
              "on its own (Kansas −2.3, Nebraska −4.8 mm), but they agree in sign and size, every leave-one-out "
              "estimate stays negative, every ET model is negative, and the pool of the three is " + pool_txt +
              " with no heterogeneity. Read together, this is a small, consistent effect at the edge of detection: about "
              "0.6 mm less dry-summer ET per 10 m less saturated thickness per 200 mm of deficit, or 1–2% of July–August "
              "ET in a dry year. It is not a confirmatory finding, because the completed model was chosen after the results, "
              "and it is sensitive to the 70 m cap and to the outcome month in Nebraska. Texas cannot answer the question "
              "with current thickness data. The size agrees with the Kansas pilot's bounded result.")

    doc.add_paragraph("6. Why the registered result overstated the effect", style="Heading 1")
    bullet(doc, bp, "A missing term.",
           "Without deficit × irrigated the thickness term absorbed the general irrigated-rainfed difference in "
           "drought response; adding it removes about half (Kansas) to two-thirds (Nebraska) of the contrast.")
    bullet(doc, bp, "Rainfed land moves with thickness too.",
           "The Nebraska rainfed placebo (−6.3 mm) is as negative as its cohort-only result (−6.0 mm), and the raw "
           "slopes in Figure 9 shift with thickness for both kinds of land. Thin-aquifer places differ in ways that matter "
           "in drought whether or not anyone pumps.")
    bullet(doc, bp, "What survives is small and fragile.",
           "The completed contrast halves again or vanishes without the 70 m cap, and in Nebraska it rests on the "
           "thermal-based ET models; the models that track weather more than crop stress (SIMS, PT-JPL, DisALEXI) are "
           "smaller there.")
    bullet(doc, bp, "The samples do not overlap in thickness.",
           "Kansas spans 20–70 m, Nebraska sits mostly above 70 m, and Texas sits where thickness cannot yet be "
           "measured precisely enough.")

    doc.add_paragraph("7. Kansas: pilot and replication side by side", style="Heading 1")
    kh = ["", "Kansas pilot, 2016–2024 (Round 1)", "Kansas 2011–2015 (Round 2)"]
    krows = [
        ["Role", "Exploratory; generated the hypothesis", "Confirmatory"],
        ["OpenET version", "v2.1", "v2.0 (admitted by the version check)"],
        ["Cohort labels", "Irrigated ≥ 4 of 2011–2015; corn ≥ 2 of 2013–2015",
         "Irrigated ≥ 4 of 2006–2010; corn ≥ 2 of 2008–2010"],
        ["Cohort / rainfed cells", "7,840 / 17,118", "8,352 / 12,618 (in the model)"],
        ["Drought years", "No 2011–2012-type drought", "Includes 2011 and 2012"],
        ["Thickness thirds cut at", "28.6 / 50.1 m", "30.2 / 52.1 m"],
        ["Pre-registered test", "C1 −6.1 (−12.3 to +0.1); P1 +0.1 (−3.4 to +3.6)", f"Option B {P(reg, K)}"],
        ["Option B, as registered", ci(KS16["reg"].contrast_mm, KS16["reg"].lo_mm, KS16["reg"].hi_mm) + " (run 25 Nov)",
         P(reg, K)],
        ["Option B, completed model", ci(KS16["cmp"].contrast_mm, KS16["cmp"].lo_mm, KS16["cmp"].hi_mm)
         + f"; bootstrap p {KS16['boot'].p:.2f}", P(cmp_, K) + f"; bootstrap p {cmp_[3].loc[K, 'p']:.2f}"],
        ["Cohort only (Option A form)", "−5.7", SEC(reg, K, "Option A (cohort, irrigated pixels)")],
        ["Rainfed placebo", "−4.2 (−10.5 to +2.2)", SEC(reg, K, "rainfed placebo (whole cell)")],
        ["Verdict", "Bounded: at most about 12 mm of peak-month ET",
         "Registered pass; completed model includes zero (about 1% of ET in a dry year)"],
    ]
    table(doc, kh, krows, [1.6, 2.55, 2.55], keep=True)
    para(doc, "The pilot's contrasts were monthly (peak-month ET, thin minus thick third) and Round 2's primary is seasonal "
              "(July + August, 20 m vs 70 m, irrigated minus rainfed), so the numbers are not on one scale; the direction "
              "and the bounded size agree.", italic=True, size=9)

    doc.add_paragraph("8. Literature comparison", style="Heading 1")
    para(doc, "Next stpes.docx asks, for eight papers, whether each reports an effect of thickness or well capacity on the "
              "drought response of ET, water use or irrigated area, and its size beside these results. Three were read "
              "in full, Mieno et al. through the pilot's own reproduction of their code and data; four only as abstracts "
              "(paywalled or blocked to automated access); one not at all. Read access is stated for each.")
    short = {"Mieno": "Mieno et al. 2024", "Foster": "Foster et al. 2015", "Rouhi": "Rouhi Rad et al. 2020",
             "Hendricks": "Hendricks & Peterson 2012", "Lamb": "Lamb et al. 2021", "Obembe": "Obembe et al. 2023",
             "Perez": "Perez-Quesada et al. 2024", "Zipper": "Zipper et al. 2024"}

    def nm(p):
        return next(v for k, v in short.items() if p.startswith(k))
    table(doc, ["Paper", "Read", "Thickness or well capacity × drought?", "Size reported", "Beside Round 2"],
          [[nm(r.paper), r.access.split(";")[0].split(" (")[0], r.reports_thickness_or_well_capacity_x_drought,
            r.reported_size, r.beside_round2] for r in lit.itertuples()],
          [1.0, 0.9, 1.4, 1.7, 1.7])
    para(doc, "Read together: the papers that test the mechanism (Foster; Rouhi Rad; Mieno) find that limited well yield "
              "binds hardest in drought, and that farmers on thin aquifers respond mainly by cutting irrigated area "
              "rather than water per field (Foster's optimal area; Perez-Quesada's 67% through acreage below 70 ft). A "
              "fixed cohort that measures ET on the fields it follows should therefore see only a small effect, which is "
              "what Round 2 finds. Zipper et al. show that OpenET's absolute error is far larger than these differences, "
              "so the result rests on differences within one product, and on dry-year bias not varying with thickness.",
         after=4)

    doc.add_paragraph("9. Possible next steps (decisions for the analyst)", style="Heading 1")
    bullet(doc, bp, "Read the four papers not read in full.",
           "Rouhi Rad 2020, Hendricks & Peterson 2012, Lamb 2021 and Perez-Quesada 2024 need library access; Mieno 2024 "
           "relies on the pilot's reproduction.")
    bullet(doc, bp, "The extensive margin.",
           "The literature points to irrigated area as the main response; the pilot's extensive-margin analysis could "
           "be repeated for Texas and Nebraska.")
    bullet(doc, bp, "Test the completed model where it was not chosen.",
           "Kansas 2016–2024 has now been run under it (exploratory: "
           + ci(KS16["cmp"].contrast_mm, KS16["cmp"].lo_mm, KS16["cmp"].hi_mm) + " mm, same sign, includes zero). A "
           "pre-registered test needs a new sample; the projected precision says whether it could see an effect of "
           "about −3 mm.")
    bullet(doc, bp, "Thermal-based ET as a co-primary outcome.",
           "Both the pilot and Round 2 show the largest effects in the thermal energy-balance models.")
    bullet(doc, bp, "Texas thickness.",
           "More wells or driller-log water levels could make Texas testable; otherwise state it as not testable.")
    bullet(doc, bp, "Kansas 2011–2015 P1 and T1.", "These need no SMAP and were not run.")

    para(doc, "Uncertainty calculations", bold=True, after=2)
    steps = [
        ("1. Uncertainty in aquifer thickness.",
         "SE(A) = √(SE_watertable² + SE_base²). SE_watertable = kriging SE × the region's scale (1.12 Texas, "
         "1.17 Nebraska), set so 95% of held-out errors fall within ±1.96 SE on wells new after S and more than 1 km "
         "from older wells. SE_base = 1.4826 × MAD(base − second surface) by county, times the square root of the "
         "base-error share (0.5, D24)."),
        ("2. Error in the capped mean thickness.",
         "Errors u are drawn per cell with the region's own spatial correlograms; the error of the model's thickness is "
         "min(A, 70) − min(A − u, 70) (R10), so cells far above 70 m carry almost none."),
        ("3. Uncertainty in the regression coefficients.",
         "Cluster-robust covariance clustered by county, as in the pilot: V = (X'X)⁻¹ · [Σ_county "
         "(X_g'e_g)(X_g'e_g)'] · (X'X)⁻¹ · G/(G−1) · (n−1)/(n−k−n_FE); intervals use t with "
         "G − 1 degrees of freedom (37, 13 and 36 counties)."),
        ("4. Correction for error in A.",
         "With S = X'X after removing the fixed effects and G = E[U'U] from the simulated errors, β_corrected = "
         "(S − G)⁻¹ X'y. Reported only when the smallest eigenvalue of S − G is positive, which never holds "
         "in Texas. It changes the size, not the test. The deficit × irrigated column carries no thickness error."),
        ("5. Pooling.",
         "Inverse-variance mean θ = Σ wᵢθᵢ / Σ wᵢ with wᵢ = 1/SEᵢ²; heterogeneity Q and "
         "I² = (Q − df)/Q; random-effects pool by DerSimonian–Laird (registered τ² = 29.9; completed 0)."),
        ("6. Wild cluster bootstrap.", "Restricted (null imposed), Webb six-point weights, 999 draws, county clusters."),
        ("7. Dry-year gap.",
         "Gap = −Δ × (D90 − D50) / 200 mm, with deficit percentiles over county-years with cohort cells "
         "(Kansas 692 → 1,031 mm; Nebraska 493 → 692 mm)."),
    ]
    for lead, txt in steps:
        para(doc, txt, lead=lead + " ", after=3)

    para(doc, "Replication decision log (R00–R13, fixed before ET)", bold=True, after=2).paragraph_format.keep_with_next = True
    drows = [
        ["R00", "Kansas log D01–D36 applies unless an R entry replaces it (Kansas log MD5 pinned)"],
        ["R01", "Counties and OpenET tiles per region; empty tiles dropped; zone-13/14 tiles read jointly"],
        ["R02 / R03", "Cells: Nebraska PLSS sections; Texas clean sections quartered, else an 805 m grid"],
        ["R04", "Corn test kept in Nebraska, dropped in Texas"],
        ["R05", "Surface water: TCEQ agricultural diversion points (Texas), surface-water-right tracts (Nebraska); 1.6 km"],
        ["R06 / R07", "Wells: NWIS and TWDB January–April static levels; D23 and D25 kept"],
        ["R08", "Base: TWDB HPAS v2 (Texas), USGS (Nebraska); second surfaces USGS and Haacker; base SE from their spread"],
        ["R09", "Poor-thickness SE limit 15 m in both regions (a thirds-scaled limit was proposed and withdrawn the same day)"],
        ["R10", "Thickness error drawn through the 70 m cap"],
        ["R11", "Kansas 2011–2015 sample on OpenET v2.0, admitted by the version check"],
        ["R12", "Water table by external-drift kriging on a modern surface; one SE scale per region"],
        ["R13", "Pumping limit = mandatory volumetric cap ≤ 2 acre-feet per acre, by district and year"],
        ["Plan §10, 2026-11-25", "After the results: deficit × irrigated added to Option B (completed model); "
                                   "registered results kept and reported beside it"],
    ]
    table(doc, ["Entry", "What it fixes"], drows, [0.9, 5.8], keep=True)
    para(doc, "Sources: pilot/results/complete_round_2026_11/replication/ (primary_B, primary_B_dxirr and their _necsd "
              "versions; secondary_B likewise; option_A_pool[_necsd]; spec_check; datum_check; literature; the per-region "
              "folders); figures from pilot/replication/report_figures.py at 300 dpi. Every table column is described in "
              "pilot/replication/DATA_DICTIONARY.md (data_dictionary.csv beside the results).", italic=True, size=8.5)
    doc.save(OUT)
    print("wrote", os.path.abspath(OUT))


if __name__ == "__main__":
    build()
