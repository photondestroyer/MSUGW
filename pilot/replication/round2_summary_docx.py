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
    # added 2026-11-25 (plan section 10): Kansas 2011-15 P1 (rep_monthly), soil-moisture contrast (sm_contrast)
    kc = pd.read_csv(f"{RES}/{K}/monthly_models/main_contrasts.csv")
    kc = kc[(kc.model == "P1") & (kc["sample"] == "peak") & (kc.outcome == "et_ensemble_mad") &
            (kc.base_error == "cell") & (kc.corrected.astype(str) == "True")].iloc[0]
    KP1 = ci(kc.value_mm, kc.lo_mm, kc.hi_mm)
    smr = {m: pd.read_csv(f"{RES}/sm_contrast{m}/results.csv").query("se_type == 'current'").set_index("sample")
           for m in ("", "_dxirr")}

    def SMC(s):
        return " / ".join(ci(smr[m].loc[s, "contrast_mm"], smr[m].loc[s, "lo_mm"], smr[m].loc[s, "hi_mm"])
                          for m in ("", "_dxirr"))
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
        ["Pilot monthly models C1 / P1 (thin − thick third)", "C1 not run (no SMAP before 2015) / " + KP1,
         "+2.3 (−1.1 to +5.7) / +3.6 (−8.6 to +15.9)", "+16.6 (−11.6 to +44.8) / +3.9 (−15.1 to +23.0)",
         "No effect (exploratory)"],
        ["Secondary: soil-moisture contrast (peak-month S), as registered / completed", "No SMAP before 2015",
         SMC(N), SMC(T), "Includes zero (run 25 Nov)"],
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

    # Kansas pumping check (plan section 10, 2026-11-25; phase3/wimas_models.py)
    W = os.path.join(RES, "..", "stage2", "wimas", "models")
    wc = pd.read_csv(f"{W}/contrasts.csv")
    wn = pd.read_csv(f"{W}/net_et_fit.csv").set_index("fit")
    wd = pd.read_csv(f"{W}/dry_minus_normal.csv")
    para(doc, "Kansas pumping check: does the effect appear in reported water use?", bold=True, after=2)
    para(doc, "Task 11 of Next stpes.docx, run on 25 November after the results (plan section 10; exploratory, Kansas, "
              "uncorrected). WIMAS groundwater irrigation rights in the 37 counties, 2011–2023: points of diversion that "
              "share a right form one unit; unit-years with any flag (zero use, use without acres, depth above 1,000 mm) "
              "are left out. Model: unit and county-by-year effects, thickness × deficit, pumping limit alone and × "
              "deficit, county clusters. The same model was also fitted to applied depth and to July–August ET on the "
              "identical unit-years of 3,935 units that sit in one cohort cell each.")
    ck = pd.read_csv(os.path.join(W, "..", "check50", "summary.csv")).set_index("verdict")
    n_ok = int(ck.units.get("consistent", 0))
    para(doc, f"Task 11 check (run after the models, on a random draw of 50 units, seed 20261114): {n_ok} of 50 are "
              f"consistent with the irrigation maps (a point within 30 m of LANID-irrigated land in at least half of "
              f"2011–2020, and reported acres within 0.5–1.5 times the mapped irrigated area of the points' cells); "
              f"{int(ck.units.get('acres differ from map', 0))} sit on irrigated land but report acres outside that range "
              "(a right's place of use can reach beyond the cells holding its wells); "
              f"{int(ck.units.get('not on mapped irrigation', 0))} have no irrigated pixel within 30 m in most years. Seen "
              "by eye on the contact sheet, most of those are wells at the edge of a pivot, and two lie on land not "
              "irrigated in 2015. Place of use and reported crop are not on disk and were not checked.")
    lab = {"acres_share": "Irrigated acres (share of the unit's largest)", "af": "Withdrawal (acre-feet per unit)",
           "depth_mm": "Applied depth (mm)", "et_julaug_mm": "July–August ET (mm)"}

    def wrow(r):
        sc = 100 if r.outcome == "acres_share" else 1
        unit = " pp" if sc == 100 else ""
        return [r.sample, lab[r.outcome], ci(r.contrast * sc, r.lo * sc, r.hi * sc) + unit,
                f"{r.outcome_mean * sc:,.0f}{unit}", f"{r.units:,}", r.years]
    table(doc, ["Sample", "Outcome", "20 m vs 70 m per 200 mm (95% CI)", "Mean", "Units", "Years"],
          [wrow(r) for r in wc.itertuples()], [1.3, 1.9, 1.6, 0.6, 0.6, 0.7], keep=True)
    po, fe = wn.loc["pooled OLS"], wn.loc["unit and year effects"]
    dmn = wd.pivot(index="thickness_class", columns="measure", values="dry_minus_normal_mm")
    para(doc, f"Read: in a dry season every class pumps about {dmn.depth_mm.min():.0f}–{dmn.depth_mm.max():.0f} mm more "
              f"than in a normal one and uses {dmn.et_julaug_mm.min():.0f}–{dmn.et_julaug_mm.max():.0f} mm more July–August "
              "ET, with no clear order by thickness. In the model, thin-aquifer rights withdraw about 5 acre-feet less per "
              "unit for 200 mm more deficit (about 2% of the mean); applied depth points the same way but its interval "
              "includes zero, and irrigated acres do not move. On the same fields, the ET contrast (−5.5 mm) and the "
              "applied-depth contrast (−5.4 mm) agree in size, but pumping is about three times noisier, so the reported "
              "water use neither confirms nor contradicts the ET result. Following Ott et al. (2024), applied depth was "
              f"regressed on June–August Net ET (ET minus precipitation): slope {po.slope_mm_per_mm:.2f} "
              f"({po.lo:.2f} to {po.hi:.2f}), R² {po.r2:.2f}; within units R² {fe.r2:.2f}. Ott et al. report 50–70% in "
              "arid Nevada and Oregon, but with annual ET, modelled effective precipitation, and fields whose pumping is "
              "below 70% or above 150% of Net ET removed before fitting. This check used June–August ET, all rain and no "
              "such rule, so the two are not like for like; whether ET is a looser proxy for pumping in Kansas is open.",
         after=4)
    figure(doc, "fig16_wimas_by_thickness.png",
           "Figure 16. Kansas WIMAS: change in irrigated acres, withdrawal and applied depth with seasonal deficit, by "
           "thickness class (unit means removed), with the task 11 contrast in each panel title.")

    para(doc, "Task 12: who is still irrigating?", bold=True, after=2)
    t12 = pd.read_csv(os.path.join(W, "..", "task12", "shares.csv"))
    t12d = pd.read_csv(os.path.join(W, "..", "task12", "differences.csv")).set_index("source")
    srcs = list(dict.fromkeys(t12.source))
    short12 = ["WIMAS, all units", "WIMAS, clear-link units", "LANID map (to 2018–20)", "AIM-HPA map (to 2015–17)"]
    pc = lambda v: f"{100 * v:.1f}"
    t12rows = []
    for s, nm in zip(srcs, short12):
        g = t12[t12.source == s].set_index("thickness_class")
        dd = t12d.loc[s]
        t12rows.append([nm] + [f"{pc(g.loc[c, 'share'])}%" for c in ("< 30 m", "30-50 m", ">= 50 m")]
                       + [f"{pc(dd.difference)} ({pc(dd.lo)} to {pc(dd.hi)}) pp".replace("-", "−"), f"{int(g.loc['all', 'n']):,}"])
    para(doc, "Of the units reporting irrigated acres in 2011–2013, the share still reporting acres in 2021–2023, by "
              "thickness class, beside the same question asked of the irrigation maps for the clear-link units' cells "
              "(plan section 10; exploratory, Kansas).")
    table(doc, ["Source", "< 30 m", "30–50 m", "≥ 50 m", "Thin − thick, within county (95% CI)", "Units / cells"],
          t12rows, [1.6, 0.7, 0.7, 0.7, 1.9, 0.8], keep=True)
    para(doc, "All four sources agree: fields over thin aquifer are 4–7 percentage points more likely to stop irrigating "
              "than fields over thick aquifer in the same county, and every interval excludes zero. This is the extensive "
              "margin the literature points to, and it is a response a fixed cohort's ET cannot see. Descriptive: it does "
              "not separate thickness from other causes of retirement, and the WIMAS and map windows differ in length.",
         after=4)

    # four follow-ups of 2026-11-25 (plan section 10), in the order the analyst listed them
    S2 = os.path.join(RES, "..", "stage2")
    para(doc, "Follow-up analyses (25 November, exploratory, after the results)", bold=True, after=2)
    oc = pd.read_csv(os.path.join(S2, "wimas", "ott_check", "fits.csv"))
    table(doc, ["Ott check, Kansas: applied depth on Net ET", "Slope (95% CI)", "R²", "Efficiency", "Unit-years"],
          [[r.fit.split(": ", 1)[1], f"{r.slope:.2f} ({r.lo:.2f} to {r.hi:.2f})", f"{r.r2:.2f}",
            f"{100 * r.implied_efficiency:.0f}%", f"{r.n:,}"] for r in oc.itertuples()], [3.0, 1.3, 0.5, 0.8, 0.8],
          keep=True)
    s3 = oc.iloc[3]
    para(doc, f"1. Like-for-like Ott check (USDA-SCS effective rain, chosen by the analyst). Done Ott's way, Net ET explains "
              f"{100 * s3.r2:.0f}% of applied depth, after the 70–150% rule removed {100 * s3.share_removed:.0f}% of "
              "unit-years. Each step of the table shows how much of the gap with Ott et al. came from the window, the "
              "rain rule and the outlier rule. The rule keeps only unit-years where pumping and Net ET already agree, so "
              "its R² measures fit among consistent records, not how often they agree.", after=4)
    ex = pd.read_csv(os.path.join(S2, "extensive_drought", "results.csv"))
    table(doc, ["Extensive margin, Kansas", "Drought", "20 m vs 70 m per 200 mm (pp)", "Still irrigating", "Units"],
          [[r.test[4:], "same year" if r.drought == "D" else "previous year",
            ci(r.contrast_pp, r.lo_pp, r.hi_pp), f"{r.mean_still_pp:.1f}%", f"{r.units:,}"] for r in ex.itertuples()],
          [2.6, 0.9, 1.6, 0.9, 0.7], keep=True)
    para(doc, "2. Drought does not speed retirement on thin aquifer. Thin-aquifer fields stop irrigating more often "
              "(Task 12), but in years of higher deficit they do not stop more than thick-aquifer fields in the same "
              "county: every contrast is within a few tenths of a point of zero, and the WIMAS interval is under ±1 "
              "point. Retirement on thin aquifer looks like a slow trend, not a response to dry years.", after=4)
    dt = pd.read_csv(os.path.join(RES, "demand_tracking", "contrasts.csv"))
    nm3 = {"kansas_2011_2015": "Kansas 2011–2015", "sw_nebraska": "SW Nebraska", "texas_high_plains": "Texas High Plains",
           "kansas_2016_2024": "Kansas 2016–2024 (exploratory)"}
    table(doc, ["Demand tracking", "20 m vs 70 m, irrigated beyond rainfed", "Mean slope cohort / rainfed",
                "Cohort / rainfed cells"],
          [[nm3[r.sample], f"{r.contrast:+.3f} ({r.lo:+.3f} to {r.hi:+.3f})".replace("-", "−"),
            f"{r.mean_slope_cohort:.2f} / {r.mean_slope_rainfed:.2f}", f"{r.cohort_cells:,} / {r.rainfed_cells:,}"]
           for r in dt.itertuples()], [1.8, 2.0, 1.5, 1.3], keep=True)
    para(doc, "3. Demand tracking (after Zhang et al. 2026): slope of a cell's monthly ET anomaly on the reference-ET "
              "anomaly, mm per mm. Irrigated cells track demand (positive slope); rainfed cells go the other way (when "
              "demand is high, rain is short). In all four samples the contrast is negative and its interval excludes "
              "zero (Nebraska barely): beyond rainfed land, a 20 m irrigated field's ET follows demand less than a 70 m "
              "one's, by 0.08–0.21 mm per mm. Read the classes before the contrast: in Nebraska and Texas the thin "
              "irrigated fields themselves track less (Nebraska 0.24 below 30 m vs 0.36 above 50 m; Texas −0.02 vs "
              "0.16), while in both Kansas samples the irrigated classes are flat or reversed and the contrast comes "
              "from rainfed land, which decouples more over thick aquifer. Exploratory, chosen after the results, "
              "uncorrected, whole-cell ET.", after=4)
    wc2 = pd.read_csv(os.path.join(S2, "wimas", "models", "contrasts_corrected.csv"))
    wc2 = wc2[wc2.version.str.startswith("corrected")]
    labc = {"acres_share": "acres (pp)", "af": "withdrawal (acre-ft)", "depth_mm": "depth (mm)", "et_julaug_mm": "ET (mm)"}
    table(doc, ["WIMAS models corrected for thickness error", "Corrected (95% CI)", "diag(G)/diag(S)"],
          [[f"{r.sample}: {labc[r.outcome]}",
            ci(r.contrast * (100 if r.outcome == "acres_share" else 1), r.lo * (100 if r.outcome == "acres_share" else 1),
               r.hi * (100 if r.outcome == "acres_share" else 1)), f"{r.diagG_over_S:.2f}"] for r in wc2.itertuples()],
          [3.0, 2.2, 1.2], keep=True)
    para(doc, "4. Corrected for thickness error, every contrast keeps its sign and grows three- to sixfold, and so do "
              "its intervals: 70–85% of the variation in thickness × deficit across units is error (diag(G)/diag(S)). "
              "The test (uncorrected) is unchanged; the corrected size is unstable and should not be quoted alone.",
         after=4)
    tr = pd.read_csv(os.path.join(RES, "yearly_gap", "trend.csv")).query("gap == 'beyond_rainfed'").set_index("sample")
    para(doc, "5. Year-to-year gap (Next stpes.docx task 7, carried to every sample). Each year, the July–August ET "
              "anomaly of thin minus thick irrigated fields beyond the same difference on rainfed land, against that "
              "year's deficit. If thin aquifer limits irrigation in drought, the gap should fall in dry years. Slope per "
              "200 mm: " + "; ".join(f"{nm3[s]} {ci(tr.loc[s, 'slope_per_200mm'], tr.loc[s, 'lo'], tr.loc[s, 'hi'])} mm"
                                     for s in nm3) + ". No sample shows a gap that widens with drought; single years "
              "move a lot (Kansas 2011, the driest, −46 mm; 2012, nearly as dry, +6 mm), so one year proves little.",
         after=4)
    figure(doc, "fig17_yearly_gap.png", "Figure 17 (exploratory). Thin-minus-thick ET anomaly beyond rainfed, each "
           "year against its seasonal deficit, with the trend across years.")
    sk6 = pd.read_csv(os.path.join(RES, "factor_importance", "skill.csv")).set_index("sample")
    para(doc, "6. Contribution of factors, linear and non-linear (after Lamb et al. 2021). Outcome: each cohort cell's "
              "drought sensitivity, the slope of its July–August ET on the seasonal deficit. Nine factors: thickness, "
              "depth to water, root-zone storage, corn years, irrigated years, irrigated fraction of the cell, county "
              "mean deficit, pumping-limit share, and the county's rainfed sensitivity (place). Linear R² is "
              f"{sk6.r2_linear_in_sample.min():.2f}–{sk6.r2_linear_in_sample.max():.2f}, and gradient boosting does no "
              f"better on held-out counties ({sk6.r2_boosting_oof.min():.2f} to {sk6.r2_boosting_oof.max():.2f}): a cell's "
              "drought sensitivity, estimated from 5–9 years, is mostly noise or unmeasured. What is explained comes "
              "mainly from place (rainfed response) and the irrigated fraction; thickness adds 0.003–0.009 of R² in the "
              "linear split, and its standardised effect includes zero in all but Kansas 2016–2024. Importance here is "
              "association, not cause.", after=4)
    figure(doc, "fig18_factor_contributions.png", "Figure 18 (exploratory). Linear R² split by factor (LMG, bars) and "
           "boosting permutation importance on held-out counties (dots), per sample.")

    doc.add_paragraph("8. Literature comparison", style="Heading 1")
    para(doc, "Next stpes.docx asks, for eight papers, whether each reports an effect of thickness or well capacity on the "
              "drought response of ET, water use or irrigated area, and its size beside these results. Five were read in "
              "full (Hendricks & Peterson and Lamb from the analyst's downloads on 25 November), Mieno et al. through the "
              "pilot's own reproduction of their code and data, and two only as abstracts (Rouhi Rad; Perez-Quesada). Two "
              "papers on estimating pumping from ET were added on 25 November: Ott et al. 2024 (full text) and Filippelli "
              "et al. 2022 (not read: reference checked, publisher blocked). Read access is stated for each.")
    short = {"Mieno": "Mieno et al. 2024", "Foster": "Foster et al. 2015", "Rouhi": "Rouhi Rad et al. 2020",
             "Hendricks": "Hendricks & Peterson 2012", "Lamb": "Lamb et al. 2021", "Obembe": "Obembe et al. 2023",
             "Perez": "Perez-Quesada et al. 2024", "Zipper": "Zipper et al. 2024", "Ott": "Ott et al. 2024",
             "Filippelli": "Filippelli et al. 2022"}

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
    para(doc, "Other papers read on 25 November (the pilot guide's reading list), and what each offers here:", after=2)
    for lead, txt in [
        ("Zhang et al. 2026 (arXiv:2610.09181).", "In California's 2008–2024 droughts, ET on active fields kept "
         "tracking evaporative demand while the fallow share rose: active-field ET alone missed the crop system's "
         "adjustment. The same pattern as here (small cohort ET effect, clear retirement effect in Task 12). Their "
         "demand-tracking slope (ET anomaly on reference-ET anomaly, per cell) could be compared by thickness class."),
        ("Crow et al. 2025 (doi:10.1016/j.jag.2025.104773).", "At 36 km, irrigation leaves a stronger signal in thermal "
         "ET than in microwave soil moisture: support for keeping SMAP's S a regional, irrigation-free state (the "
         "reference footprints) and ET the outcome."),
        ("Huang et al. 2026 (doi:10.5194/egusphere-2025-2004).", "SMAP Level 4 excludes irrigation while Level 3 "
         "contains it; L4 could serve as an irrigation-free S where reference footprints are too few (Nebraska kept S in "
         "10 of 13 counties). The pilot guide rules out L4 for filling gaps, so this would be a new decision."),
        ("Jiao et al. 2023 (doi:10.1029/2022WR034342).", "Four Texas counties, 2000–2015; code, no released maps. Their "
         "step of interpolating 1 January levels for wells measured more than once could add Texas well-years, where "
         "the water table dominates the thickness error."),
        ("Foster et al. 2014; Lu et al. 2017; Zeng et al. 2023; Kukal & Hobbins 2025; McGuire & Strauch 2024.",
         "Mechanism and context: well yield falls nonlinearly as thickness falls and cuts irrigated area first; "
         "irrigation weakens land-atmosphere coupling and lowers ET variability; extreme-demand spells (thirstwaves) "
         "are a possible drought measure beside the seasonal deficit; USGS change maps to 2019 for comparison.")]:
        bullet(doc, bp, lead, txt)

    doc.add_paragraph("9. Possible next steps (decisions for the analyst)", style="Heading 1")
    bullet(doc, bp, "Read the papers not read in full.",
           "Rouhi Rad 2020, Perez-Quesada 2024 and Filippelli 2022 need library access; Mieno 2024 relies on the "
           "pilot's reproduction.")
    bullet(doc, bp, "A like-for-like Ott check.",
           "Annual (or May–September) ET, effective precipitation and Ott's 70–150% rule, to say whether ET tracks "
           "pumping in Kansas.")
    bullet(doc, bp, "Place of use and crop for the 50 checked units.",
           "The random check used maps only; KDA-DWR records (requests/WIMAS_data_request.md) would complete it.")
    bullet(doc, bp, "Model the extensive margin.",
           "Task 12 shows thin-aquifer fields stop irrigating more often; a model of retirement with thickness × "
           "drought would test whether drought speeds it.")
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

    para(doc, "Checklist against Next stpes.docx and the pilot guide (25 November)", bold=True, after=2)
    chk = [
        ["Plan committed before any confirmatory ET was read", "Done", "4e2e7ef; exports made earlier but unopened (plan §1)"],
        ["Every estimate with units, interval, years, product, cells, counties, dry county-years", "Mostly",
         "Dry county-years are in the support sheets, not beside each estimate"],
        ["Code, result CSVs, logs and data dictionary in the repository", "Partly",
         "Dictionary done; today's code and CSVs not yet committed (CSVs need git add -f)"],
        ["Stage 1, tasks 1–8 (Kansas uncertainty)", "Done", "stage1/"],
        ["Task 9 primary and secondary tests, Kansas 2016–2024", "Done", "stage2/; also run under Option B"],
        ["Task 10 pumping limits (LEMAs)", "Done", "D36; cells under 30 m in a LEMA; test without them"],
        ["Task 11 WIMAS panel, models, corn units, depth beside ET, 50-unit check", "Done 25 Nov",
         "Check on a random 50 against the maps; place of use and crop not on disk"],
        ["Task 12 irrigated area from reported acres", "Done 25 Nov", "Beside LANID and AIM-HPA"],
        ["Task 13 inputs for Texas and Nebraska", "Mostly",
         "UNL-CSD levels added after the results; Mieno et al. Nebraska well records not used"],
        ["Task 14 datum check and thickness", "Done", "Datum check 25 Nov; same kriging and validation"],
        ["Tasks 15–17 version check, support sheets, one run per sample", "Done", "Kansas 2011–2015 admitted"],
        ["Task 18 literature", "Partly", "3 of 8 read in full; 2 papers added"],
        ["Secondary: soil-moisture contrast", "Done 25 Nov", "Texas and Nebraska; none for Kansas 2011–2015 (no SMAP)"],
        ["Pilot monthly models, Kansas 2011–2015", "P1, T1 done 25 Nov", "C1, J1 need SMAP"],
        ["Secondary: all others", "Done", "Peak month, whole cell, six models, thermal mean, uncapped, rainfed"],
        ["Figures of the final package", "Mostly", "Irrigated area by thickness from maps and reported acres missing"],
        ["README, environment file, data sources with dates", "Partly",
         "pilot/README exists; no environment file for the pilot; source dates spread across files"],
        ["Findings memo with a manuscript figure list", "Not done", "This report covers the findings, not the figure list"],
        ["Pilot guide: surface temperature (Paper 1, Figure 4)", "Not done", "No Landsat surface temperature extracted"],
        ["Pilot guide: Paper 2 go / no-go on the thickness product", "Not recorded", "Check 2.4 comparison exists"],
    ]
    table(doc, ["Item", "Status", "Note"], chk, [2.9, 0.9, 2.9], keep=False)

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
