"""Build publication-ready Word (.docx) Version 2 analysis report with embedded figures and inferences."""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path
from typing import Sequence

_ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from analysis.config import AnalysisConfig

NAVY = RGBColor(0x1B, 0x36, 0x5D)
SLATE = RGBColor(0x2B, 0x54, 0x7E)
BODY_DARK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x4A, 0x55, 0x68)
GREEN_TEXT = RGBColor(0x14, 0x5A, 0x32)
AMBER_TEXT = RGBColor(0x7D, 0x4E, 0x00)


def _set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top: int = 70, bottom: int = 70, left: int = 100, right: int = 100) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, border_hex: str = "D0D7DE") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def _add_page_number_fields(paragraph) -> None:
    run1 = paragraph.add_run("Page ")
    run1.font.size = Pt(8.5)
    run1.font.color.rgb = MUTED

    for field_name, suffix in (("PAGE", " of "), ("NUMPAGES", "")):
        r = paragraph.add_run()
        r.font.size = Pt(8.5)
        r.font.color.rgb = MUTED
        fld_begin = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
        instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {field_name} </w:instrText>')
        fld_sep = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
        fld_end = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
        r._r.append(fld_begin)
        r._r.append(instr)
        r._r.append(fld_sep)
        r._r.append(fld_end)
        if suffix:
            r_suf = paragraph.add_run(suffix)
            r_suf.font.size = Pt(8.5)
            r_suf.font.color.rgb = MUTED


def _add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = NAVY
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="6" w:space="3" w:color="1B365D"/>'
        f"</w:pBdr>"
    )
    pPr.append(pBdr)


def _add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = SLATE


def _add_body(doc: Document, text: str, bold_prefix: str = "", space_after: float = 5.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10)
        rb.font.bold = True
        rb.font.color.rgb = BODY_DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = BODY_DARK


def _add_bullet(doc: Document, lead: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    rb = p.add_run(lead)
    rb.font.name = "Calibri"
    rb.font.size = Pt(9.5)
    rb.font.bold = True
    rb.font.color.rgb = BODY_DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.color.rgb = BODY_DARK


def _add_callout_box(
    doc: Document,
    title: str,
    items: Sequence[tuple[str, str]],
    fill_hex: str = "EEF4FA",
    accent_hex: str = "1B365D",
    title_rgb: RGBColor = NAVY,
) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.85)
    _set_cell_shading(cell, fill_hex)
    _set_cell_margins(cell, top=100, bottom=100, left=150, right=135)

    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{accent_hex}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    rt = p0.add_run(title)
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.2)
    rt.font.bold = True
    rt.font.color.rgb = title_rgb

    for lead, body in items:
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.12
        rl = p.add_run(f"• {lead}")
        rl.font.name = "Calibri"
        rl.font.size = Pt(9.3)
        rl.font.bold = True
        rl.font.color.rgb = BODY_DARK
        rb = p.add_run(body)
        rb.font.name = "Calibri"
        rb.font.size = Pt(9.3)
        rb.font.color.rgb = BODY_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def _add_inference_box(doc: Document, title: str, items: Sequence[tuple[str, str]]) -> None:
    """Green-accented box dedicated to scientific inferences and physical interpretation."""
    _add_callout_box(
        doc,
        title,
        items,
        fill_hex="EEF7F1",
        accent_hex="145A32",
        title_rgb=GREEN_TEXT,
    )


def _add_styled_table(
    doc: Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    right_align_cols: set[int] | None = None,
    font_size: float = 8.2,
) -> None:
    right_align_cols = right_align_cols or set()
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl)

    hdr_row = tbl.rows[0]
    hdr_trPr = hdr_row._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for j, h in enumerate(headers):
        c = hdr_row.cells[j]
        c.width = Inches(col_widths[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_shading(c, "1B365D")
        _set_cell_margins(c, top=70, bottom=70, left=78, right=78)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row_vals in enumerate(rows):
        row = tbl.rows[i + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F7F9FC" if i % 2 == 1 else None
        for j, val in enumerate(row_vals):
            c = row.cells[j]
            c.width = Inches(col_widths[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg:
                _set_cell_shading(c, bg)
            _set_cell_margins(c, top=52, bottom=52, left=78, right=78)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
            sval = str(val)
            r = p.add_run(sval)
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            low = sval.lower()
            if "precise" in low or "passed" in low or "confirmed" in low:
                r.font.color.rgb = GREEN_TEXT
                r.font.bold = True
            elif "inconclusive" in low or "mediated" in low:
                r.font.color.rgb = AMBER_TEXT
            else:
                r.font.color.rgb = BODY_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def _add_figure(
    doc: Document,
    img_path: Path,
    fig_num: int,
    caption: str,
    width_in: float = 6.3,
) -> None:
    if not img_path.exists():
        raise FileNotFoundError(f"Expected figure not found: {img_path}")
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    rc_num = p_cap.add_run(f"Figure {fig_num}. ")
    rc_num.font.name = "Calibri"
    rc_num.font.size = Pt(9)
    rc_num.font.bold = True
    rc_num.font.color.rgb = NAVY
    rc_txt = p_cap.add_run(caption)
    rc_txt.font.name = "Calibri"
    rc_txt.font.size = Pt(9)
    rc_txt.font.italic = True
    rc_txt.font.color.rgb = MUTED


def _fmt_pct(est: float, lo: float, hi: float, digits: int = 1) -> str:
    if not (np.isfinite(est) and np.isfinite(lo) and np.isfinite(hi)):
        return "—"
    return f"{est:+.{digits}f}% [{lo:+.{digits}f}%, {hi:+.{digits}f}%]"


def _fmt_val_ci(est: float, lo: float, hi: float, digits: int = 3) -> str:
    if not (np.isfinite(est) and np.isfinite(lo) and np.isfinite(hi)):
        return "—"
    return f"{est:+.{digits}f} [{lo:+.{digits}f}, {hi:+.{digits}f}]"


def _plot_stage4c_annual_expectation3(s4_ann: pd.DataFrame, out_path: Path) -> Path:
    """Create Figure 11 showing Stage 4C annual Expectation 3 contrasts across CONUS aridity strata."""
    sub = s4_ann[s4_ann["effect_name"] == "conc_diff_clustered_minus_isolated"].copy()
    strata_order = [
        ("all_non485", "All Non-485\n(1,027 w)"),
        ("humid_non485", "Humid\n(701 w)"),
        ("nonhumid_non485", "Non-Humid\n(326 w)"),
        ("semi_arid_non485", "Semi-Arid\n(94 w)"),
        ("arid_hyper_non485", "Arid & Hyper\n(213 w)"),
    ]
    panels = [
        ("gini_x_dry05", "All-Day Gini × Mean Dry Interval (0.5 mm)", "#1B365D"),
        ("gini_wet_x_dry5mm", "Wet-Day Gini × Storm Spacing (≥5 mm)", "#1B9E77"),
        ("gini_x_burst05", "All-Day Gini × Dry-Spell Burstiness (B)", "#D95F02"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.05), sharey=True)
    y_pos = np.arange(len(strata_order))

    for ax, (suffix, title, col) in zip(axes, panels):
        ests, los, his, precs = [], [], [], []
        for strat_key, _ in strata_order:
            row = sub[sub["spec_name"] == f"{strat_key}__{suffix}"]
            if len(row) == 1:
                r = row.iloc[0]
                ests.append(float(r["estimate"]))
                los.append(float(r["ci95_low"]))
                his.append(float(r["ci95_high"]))
                precs.append(not bool(r["inconclusive"]))
            else:
                ests.append(np.nan)
                los.append(np.nan)
                his.append(np.nan)
                precs.append(False)

        ests_a = np.array(ests, dtype=float)
        err_lo = np.maximum(0.0, ests_a - np.array(los, dtype=float))
        err_hi = np.maximum(0.0, np.array(his, dtype=float) - ests_a)

        ax.axvline(0.0, color="#222222", linestyle="--", linewidth=1.0, zorder=1)
        for yi in range(len(strata_order)):
            if not np.isfinite(ests_a[yi]):
                continue
            m_face = col if precs[yi] else "#FFFFFF"
            ax.errorbar(
                ests_a[yi],
                y_pos[yi],
                xerr=[[err_lo[yi]], [err_hi[yi]]],
                fmt="o",
                color=col,
                markerfacecolor=m_face,
                markeredgewidth=1.6,
                markersize=7.0,
                capsize=3.5,
                linewidth=1.5,
                zorder=3,
            )
        ax.set_title(title, fontsize=9.5, fontweight="bold", color="#1B365D")
        ax.set_xlabel("Δ Conc. Effect (Clustered − Isolated)", fontsize=8.8)
        ax.xaxis.set_major_locator(plt.MaxNLocator(5))
        ax.grid(axis="x", alpha=0.28)
        ax.grid(axis="y", alpha=0.18)

    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels([lbl for _, lbl in strata_order], fontsize=8.8)
    fig.suptitle(
        "Stage 4C CONUS Annual Expectation 3 Extension (10,982 Lagged WYs, 1,027 Independent USGS Wells)\n"
        "Filled markers = 95% HUC-2 CI excludes zero (Precise); Open markers = crosses zero (Inconclusive)",
        fontsize=10.3,
        fontweight="bold",
        color="#1B365D",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.88])
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _lookup(df: pd.DataFrame, **filters) -> pd.Series:
    m = pd.Series(True, index=df.index)
    for k, v in filters.items():
        m &= df[k] == v
    sub = df[m]
    if len(sub) != 1:
        raise KeyError(f"Expected 1 row for {filters}, found {len(sub)}")
    return sub.iloc[0]


def build_report(cfg: AnalysisConfig, filename: str = "Rainfall_Recharge_Analysis_Report_v2.docx") -> Path:
    """Assemble and save the complete Version 2 .docx analysis report with inferences."""
    out = cfg.out_dir
    fig = cfg.fig_dir

    # Load all verified post-audit Stage 1-4C outputs
    s1 = json.loads((out / "stage1_summary.json").read_text(encoding="utf-8"))
    s1_rf = pd.read_csv(out / "stage1_rain_free_diagnostics.csv")
    s1_lag = pd.read_csv(out / "stage1_lag_diagnostics.csv")
    s1_wells = pd.read_csv(out / "stage1_well_summary.csv")

    s2_audit = json.loads((out / "stage2_audit.json").read_text(encoding="utf-8"))
    s2_gate = json.loads((out / "stage2_gate_decision.json").read_text(encoding="utf-8"))
    s2_tot = pd.read_csv(out / "stage2_total_dry_contrasts.csv")
    s2_prim = pd.read_csv(out / "stage2_primary_contrasts.csv")
    s2_sens = pd.read_csv(out / "stage2_sensitivity_table.csv")

    s3_stat = json.loads((out / "stage3_status.json").read_text(encoding="utf-8"))
    s3_col = json.loads((out / "stage3_collinearity.json").read_text(encoding="utf-8"))
    s3_eff = pd.read_csv(out / "stage3_effects.csv")
    s3_coef = pd.read_csv(out / "stage3_primary_coefficients.csv")

    s4 = json.loads((out / "stage4_summary.json").read_text(encoding="utf-8"))
    s4_cv = pd.read_csv(out / "stage4_spatial_cv_results.csv")
    s4_ext = pd.read_csv(out / "stage4_non485_stage2_effects.csv")
    s4_ann = pd.read_csv(out / "stage4_non485_stage3_annual_effects.csv")
    s4_gwl = pd.read_csv(out / "stage4_gwl_fallback_effects.csv")
    s4_non485_w = pd.read_parquet(out / "stage4_non485_well_summary.parquet")

    # Generate Figure 11 for Stage 4C annual Expectation 3 aridity extension
    fig11_path = _plot_stage4c_annual_expectation3(
        s4_ann, fig / "fig_stage4c_annual_expectation3_by_aridity.png"
    )

    # Dynamic metric extraction
    sva = s2_audit["smap_value_added"]
    smed = s2_audit["smap_mediation"]
    aud_p = s2_audit["audits"]["primary_4km_l3e"]

    s2b = s2_prim.set_index("contrast")
    s2a = s2_tot.set_index("contrast")
    dry_lo_p = int(round(sva["dry_lo_days"]))
    dry_hi_p = int(round(sva["dry_hi_days"]))

    ext_all_2a_dry = _lookup(s4_ext, aridity_stratum="all_non485", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_dey")
    ext_all_2b_dry = _lookup(s4_ext, aridity_stratum="all_non485", model_type="model_2b_smap", contrast="dry_p90_vs_p10_dey")
    ext_all_med_pct = 100.0 * (1.0 - float(ext_all_2b_dry["estimate"]) / float(ext_all_2a_dry["estimate"]))

    ext_hum_2a_dry = _lookup(s4_ext, aridity_stratum="humid", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_dey")
    ext_hum_2b_dry = _lookup(s4_ext, aridity_stratum="humid", model_type="model_2b_smap", contrast="dry_p90_vs_p10_dey")
    ext_hum_med_pct = 100.0 * (1.0 - float(ext_hum_2b_dry["estimate"]) / float(ext_hum_2a_dry["estimate"]))

    ext_all_sm_pct = _lookup(s4_ext, aridity_stratum="all_non485", model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")
    ext_all_dry_pct = _lookup(s4_ext, aridity_stratum="all_non485", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_pct_ey")
    ext_dsh_sm_pct = _lookup(s4_ext, aridity_stratum="dry_subhumid", model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")
    ext_dsh_dry_pct = _lookup(s4_ext, aridity_stratum="dry_subhumid", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_pct_ey")
    ext_dsh_hipet_pct = _lookup(s4_ext, aridity_stratum="dry_subhumid", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_high_pet_pct_ey")
    ext_sa_sm_pct = _lookup(s4_ext, aridity_stratum="semi_arid", model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")
    ext_hum_hipet_pct = _lookup(s4_ext, aridity_stratum="humid", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_high_pet_pct_ey")
    ext_arid_lopet_pct = _lookup(s4_ext, aridity_stratum="arid_and_hyper", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_low_pet_pct_ey")

    s3_prim = s3_eff[s3_eff["spec_name"] == "primary_gini_dry05"].set_index("effect_name")
    s3_lin = s3_eff[s3_eff["spec_name"] == "linear_logP_elasticity"].set_index("effect_name")
    s3_b05 = s3_eff[s3_eff["spec_name"] == "gini_x_burstiness05"].set_index("effect_name")

    s4c_arid_gd = _lookup(s4_ann, spec_name="arid_hyper_non485__gini_x_dry05", effect_name="conc_diff_clustered_minus_isolated")
    s4c_arid_gw = _lookup(s4_ann, spec_name="arid_hyper_non485__gini_wet_x_dry5mm", effect_name="conc_diff_clustered_minus_isolated")
    s4c_arid_sp5 = _lookup(s4_ann, spec_name="arid_hyper_non485__gini_wet_x_dry5mm", effect_name="spacing_1sd_at_mean_conc")
    s4c_sa_b05 = _lookup(s4_ann, spec_name="semi_arid_non485__gini_x_burst05", effect_name="conc_diff_clustered_minus_isolated")
    s4c_hum_gd = _lookup(s4_ann, spec_name="humid_non485__gini_x_dry05", effect_name="conc_diff_clustered_minus_isolated")

    s2_spec_names = list(s2_sens["spec_name"].drop_duplicates())
    n_exp1_pos = sum(
        (not bool(_lookup(s2_sens, spec_name=sp, model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")["inconclusive"]))
        and (float(_lookup(s2_sens, spec_name=sp, model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")["estimate"]) > 0)
        for sp in s2_spec_names
    )
    n_exp2_neg = sum(
        (not bool(_lookup(s2_sens, spec_name=sp, model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_pct_ey")["inconclusive"]))
        and (float(_lookup(s2_sens, spec_name=sp, model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_pct_ey")["estimate"]) < 0)
        for sp in s2_spec_names
    )

    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    for m_attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, m_attr, Inches(0.80))
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    normal.font.color.rgb = BODY_DARK

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("Version 2 Report — Storm Size, Storm Spacing, and Soil Moisture Controls on Aquifer Recharge")
    rh.font.size = Pt(8.5)
    rh.font.italic = True
    rh.font.color.rgb = MUTED

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _add_page_number_fields(ftr)

    # ── TITLE BANNER & METADATA ──────────────────────────────────────────────
    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_after = Pt(2)
    rk = p_kicker.add_run("TECHNICAL ANALYSIS REPORT — VERSION 2  |  POST-AUDIT VERIFIED RESULTS & INFERENCES")
    rk.font.size = Pt(9)
    rk.font.bold = True
    rk.font.color.rgb = SLATE

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run("Storm Size, Storm Spacing, and Soil Moisture as Controls on Aquifer Recharge (Version 2)")
    rt.font.size = Pt(17.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(10)
    rs = p_sub.add_run(
        f"Supersedes Version 1 after 7-point forensic audit across Stages 1–4C  |  Date: {dt.date.today().isoformat()}  |  "
        f"CONUS Wells Audited: 6,912 (485 Malakar Benchmark + 6,427 Independent USGS Wells)"
    )
    rs.font.size = Pt(9.5)
    rs.font.color.rgb = MUTED

    # ── SECTION 1: EXECUTIVE SUMMARY ─────────────────────────────────────────
    _add_heading_1(doc, "1. Executive Summary & Core Scientific Verdicts")
    _add_body(
        doc,
        "This Version 2 report presents the post-audit empirical evaluation and hydrological inferences for how storm size, pre-storm soil moisture (SMAP), and inter-storm dry spacing govern episodic and annual groundwater recharge across the conterminous United States (CONUS). Compared with Version 1 (preserved intact in Rainfall_Recharge_Analysis_Report.docx), Version 2 resolves seven methodological and statistical artifacts uncovered during forensic review—most notably separating the total dry-interval effect (Model 2A) from SMAP-mediated pathways (Model 2B), enforcing baseline-subtracted W = 3 d storm windows and strictly in-support [P10, P90] contrasts, introducing genuine temporal burstiness metrics in Stage 3, and extending Stage 3 annual Expectation 3 tests to 1,027 independent non-Malakar USGS wells spanning all five UNEP aridity classes (Stage 4C).",
    )

    _add_callout_box(
        doc,
        "Version 2 Verdicts Against the Three Research Expectations",
        [
            (
                "Expectation 1 (Wet Antecedent Soil Amplifies Storm Recharge) — Robustly Confirmed Across Climates: ",
                f"Across {sva['n_storms_matched']:,} complete SMAP-matched storms in 342 Malakar wells (W = {sva['response_window_days']} d), raising pre-storm SMAP from P20 to P80 increases expected storm recharge by {s2b.loc['sm_wet80_vs_dry20_pct_ey', 'estimate']:+.1f}% (95% CI [{s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_low']:+.1f}%, {s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_high']:+.1f}%]; ΔP = {100*s2b.loc['sm_wet80_vs_dry20_dprob', 'estimate']:+.1f} pp) and holds strictly positive in {n_exp1_pos}/{len(s2_spec_names)} sensitivity specs—peaking in SMAP L4 root-zone (+54.1%) and clean unflagged wells (+56.7%). Independent USGS replication (803 wells, 152,878 storms) confirms {ext_all_sm_pct['estimate']:+.1f}% overall, +48.0% in humid, {ext_dsh_sm_pct['estimate']:+.1f}% in dry sub-humid, and {ext_sa_sm_pct['estimate']:+.1f}% in semi-arid basins.",
            ),
            (
                "Expectation 2 (Longer Dry Intervals Weaken Recharge) — Confirmed & ~65–68% Mediated by SMAP: ",
                f"Removing mediator/collider over-control and out-of-support extrapolation reverses the Version 1 sign artifact: in Model 2A (Total Dry Effect, without SMAP or collinear 14-day rainfall), lengthening pre-storm dry spacing ({dry_hi_p} d vs. {dry_lo_p} d) weakens recharge by {s2a.loc['dry_p90_vs_p10_pct_ey', 'estimate']:+.1f}% ([{s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_low']:+.1f}%, {s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_high']:+.1f}%]; {n_exp2_neg}/{len(s2_spec_names)} specs strictly negative) in Malakar and by {ext_all_dry_pct['estimate']:+.1f}% ([{ext_all_dry_pct['ci95_low']:+.1f}%, {ext_all_dry_pct['ci95_high']:+.1f}%]) across 803 non-Malakar USGS wells—including sharp High-PET weakening in dry sub-humid ({ext_dsh_hipet_pct['estimate']:+.1f}%) and humid ({ext_hum_hipet_pct['estimate']:+.1f}%) non-Malakar basins. Adding SMAP (Model 2B) shrinks the penalty by {smed['pct_dry_effect_mediated_by_smap']:.1f}% (Malakar) and {ext_all_med_pct:.1f}% (non-Malakar), showing topsoil drying drives roughly two-thirds of Expectation 2.",
            ),
            (
                "Expectation 3 (Concentrated Rain Boosts Recharge When Clustered) — Climate-Dependent Regime Flip Confirmed in Stage 4C: ",
                f"While the 93%-humid 485-well Malakar benchmark crosses zero ({s3_prim.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f}), expanding annual RpSy modeling to 10,982 lagged water years across 1,027 non-Malakar USGS wells uncovers a sharp hydrological regime flip: ARID/HYPER-ARID wells precisely confirm Expectation 3 on both Gini × Dry05 ({s4c_arid_gd['estimate']:+.3f} [{s4c_arid_gd['ci95_low']:+.3f}, {s4c_arid_gd['ci95_high']:+.3f}]) and Wet-Gini × ≥5 mm spacing ({s4c_arid_gw['estimate']:+.3f} [{s4c_arid_gw['ci95_low']:+.3f}, {s4c_arid_gw['ci95_high']:+.3f}]), SEMI-ARID wells confirm Expectation 3 on dry-spell burstiness ({s4c_sa_b05['estimate']:+.3f} [{s4c_sa_b05['ci95_low']:+.3f}, {s4c_sa_b05['ci95_high']:+.3f}]), and HUMID wells exhibit the opposite sign ({s4c_hum_gd['estimate']:+.3f} [{s4c_hum_gd['ci95_low']:+.3f}, {s4c_hum_gd['ci95_high']:+.3f}]) where storm clustering drives saturation-excess runoff.",
            ),
        ],
    )

    exec_rows = [
        [
            "Exp. 1: Wet (P80) vs Dry (P20) SM",
            f"Stage 2B Malakar (342 w, {sva['n_storms_matched']:,} storms)",
            f"{s2b.loc['sm_wet80_vs_dry20_pct_ey', 'estimate']:+.1f}%",
            f"[{s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_low']:+.1f}%, {s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_high']:+.1f}%]",
            f"Precise ({n_exp1_pos}/{len(s2_spec_names)} specs > 0)",
        ],
        [
            "Exp. 1: USGS Extension (All / DSH / Semi-Arid)",
            "Stage 4B Non-485 (803 w, 152,878 storms)",
            f"{ext_all_sm_pct['estimate']:+.1f}%",
            f"[{ext_all_sm_pct['ci95_low']:+.1f}%, {ext_all_sm_pct['ci95_high']:+.1f}%]",
            "Precise (+212.7% DSH; +61.0% SA)",
        ],
        [
            f"Exp. 2: Total Dry ({dry_hi_p} d vs {dry_lo_p} d, No SMAP)",
            "Stage 2A Malakar (Primary Total Effect)",
            f"{s2a.loc['dry_p90_vs_p10_pct_ey', 'estimate']:+.1f}%",
            f"[{s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_low']:+.1f}%, {s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_high']:+.1f}%]",
            f"Precise ({n_exp2_neg}/{len(s2_spec_names)} specs < 0; {smed['pct_dry_effect_mediated_by_smap']:.0f}% SMAP-med.)",
        ],
        [
            "Exp. 2: USGS Extension Total Dry (All / DSH Hi-PET)",
            "Stage 4B Non-485 (Model 2A Total)",
            f"{ext_all_dry_pct['estimate']:+.1f}%",
            f"[{ext_all_dry_pct['ci95_low']:+.1f}%, {ext_all_dry_pct['ci95_high']:+.1f}%]",
            f"Precise ({ext_all_med_pct:.0f}% SMAP-med.; {ext_dsh_hipet_pct['estimate']:+.1f}% DSH Hi-PET)",
        ],
        [
            "Exp. 3: Malakar 485 Benchmark (93% Humid)",
            "Stage 3 Primary (479 w, 5,637 WYs)",
            f"{s3_prim.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f}",
            f"[{s3_prim.loc['conc_diff_clustered_minus_isolated', 'ci95_low']:+.4f}, {s3_prim.loc['conc_diff_clustered_minus_isolated', 'ci95_high']:+.4f}]",
            "Inconclusive (humid-dominated)",
        ],
        [
            "Exp. 3: Arid/Hyper-Arid USGS (Gini × Dry05 / Wet-Gini)",
            "Stage 4C Non-485 (213 w, 1,352 WYs)",
            f"{s4c_arid_gd['estimate']:+.4f}",
            f"[{s4c_arid_gd['ci95_low']:+.4f}, {s4c_arid_gd['ci95_high']:+.4f}]",
            f"Confirmed (> 0; Wet-Gini {s4c_arid_gw['estimate']:+.3f})",
        ],
        [
            "Exp. 3: Semi-Arid USGS Burstiness (Gini × B)",
            "Stage 4C Non-485 (94 w, 935 WYs)",
            f"{s4c_sa_b05['estimate']:+.4f}",
            f"[{s4c_sa_b05['ci95_low']:+.4f}, {s4c_sa_b05['ci95_high']:+.4f}]",
            "Confirmed (> 0 on burstiness)",
        ],
        [
            "Annual Precipitation Elasticity (log P → rel RpSy)",
            "Stage 3 Linear log P (479 w, 5,637 WYs)",
            f"{s3_lin.loc['log_ppt_elasticity', 'estimate']:+.3f}",
            f"[{s3_lin.loc['log_ppt_elasticity', 'ci95_low']:+.3f}, {s3_lin.loc['log_ppt_elasticity', 'ci95_high']:+.3f}]",
            "Precise (primary annual driver)",
        ],
    ]
    _add_styled_table(
        doc,
        ["Test / Research Expectation", "Sample & Scope", "Estimate", "95% HUC-2 CI", "Inference"],
        exec_rows,
        [1.90, 1.55, 0.72, 1.28, 1.45],
        right_align_cols={2},
        font_size=8.0,
    )

    # ── SECTION 2: DATA, ANTI-LEAKAGE & V1->V2 FORENSIC AUDIT ───────────────
    _add_heading_1(doc, "2. Datasets, Anti-Leakage Safeguards, and Version 1 → Version 2 Audit")
    _add_body(
        doc,
        f"All 13 CONUS NetCDF datasets in H:\\MSU_GWR\\data\\plan_scope_nc\\ passed bit-for-bit verification prior to analysis (no GROW international archive is present locally, and Rscript is absent locally so the published Malakar MRC/WTF R workflow was ported to Python for Stages 4B–4C). Raw 4D 800 m PRISM precipitation (11.6 GB uncompressed) streams once in 64-well HDF5-chunk-aligned batches into a 288.6 MB cache of 4 km cell averages (5×5 block mean) and 800 m well-pixel rainfall. Peak process memory across all 6,912 CONUS wells remained at {s4['peak_rss_mb']:.1f} MiB.",
    )

    ds_rows = [
        ["wells.nc", "6,912 wells (485 Malakar + 6,427 USGS)", "HUC-2 basin IDs (18 CONUS basins), elevation, aquifer type, van Genuchten params"],
        ["recharge_rpsy_malakar2025.nc", "485 wells × 14,609 d (1982–2022)", "Published daily RpSy and variable-Sy RpSyu (m/day, converted to mm/day)"],
        ["usgs_daily_water_levels_wells.nc", "6,912 wells × 39,213 d (1919–2026)", "Daily mean depth-to-water (ft below surface) & flags; raw sentinels masked cleanly"],
        ["prism_ppt_800m_daily_wells.nc", "6,912 wells × 16,775 d × 5×5 (1981–2026)", "Streamed 64 wells/batch to 4 km mean & 800 m cell; PRISM day ends 12:00 UTC"],
        ["gridmet_pet_daily_wells.nc", "6,912 wells × 16,773 d (1981–2026)", "Daily reference ET (mm/day, decoded via scale_factor=0.1; physical bounds verified)"],
        ["smap_l3e_spl3smp_e_daily_wells.nc", "6,912 wells × 4,268 d (2015–2026)", "9 km AM/PM DCA SM, J2000 overpass time, qual_flag, surf_flag (mask 2047 & 32|64|256)"],
        ["smap_smos_l3_nsidc0800_daily_wells.nc", "6,912 wells × 4,211 d (2015–2026)", "Combined SMAP + SMOS morning/evening retrievals (masked by L3E snow/frozen)"],
        ["smap_l4_spl4smgp_3hourly_wells.nc", "6,912 wells × 34,136 steps (3-hourly)", "Assimilated 0–100 cm root-zone SM; 3-h end timestamp enforced < storm start"],
        ["Setting & QC NetCDFs (5 files)", "6,912 CONUS wells", "UNEP aridity index/classes, POLARIS texture, NHD stream distance, NLCD, LANID"],
    ]
    _add_styled_table(
        doc,
        ["Dataset File", "Coverage / Dimensions", "Role & Key Preprocessing Rule"],
        ds_rows,
        [2.10, 1.85, 2.95],
    )

    _add_callout_box(
        doc,
        "Runtime Anti-Leakage & Integrity Guardrails (9/9 Automated Unit Tests Passing)",
        [
            (
                "Strict PRISM–SMAP UTC Cutoff: ",
                "Because PRISM date D accumulates rain for the 24 h ending 12:00 UTC on D, every pre-storm SMAP retrieval must satisfy tb_time_seconds < D_start − 1 (12:00 UTC) within the prior 72 h (assert_strict_prestorm_smap).",
            ),
            (
                "Disjoint Storm Attribution & In-Support Contrasts: ",
                "Overlapping [D_start, D_end + W] windows merge iteratively so every day of RpSy maps to at most one storm (assert_disjoint_storm_windows). All counterfactual spline contrasts are verified strictly within empirical [min, max] support via assert_in_support_contrast—forbidding spline extrapolation.",
            ),
            (
                "SMAP Surface-Flag Audit: ",
                "Excluding out-of-swath fill 2047 (0x07FF) and masking bits 32|64|256 (snow/ice, permanent snow, frozen ground; 0.0000 July false-positive rate vs. ~6–10% false positives on bit 128) cleanly yields 432 SMAP-overlap wells and 113 unflagged clean wells.",
            ),
            (
                "Stage-Specific Exclusion & Spatial CV Isolation: ",
                "Stage 3 forbids soil-moisture predictors as annual timing mediators (assert_no_soil_moisture_in_stage3); Stage 4 leave-one-HUC2-out CV fits knots, scalers, and models solely on training basins (assert_disjoint_spatial_split); and zero wells are silently dropped (assert_no_silent_well_drop).",
            ),
        ],
    )

    _add_heading_2(doc, "2.1 Why Version 2 Differs From Version 1: Seven Forensic Corrections & Impact Summary")
    _add_body(
        doc,
        "In Version 1, Expectation 2 exhibited an unphysical positive sign (+5.55) and Expectation 3 appeared uniformly null. A forensic code and data audit across all four stages identified seven root causes whose resolution transformed both statistical precision and physical interpretability:",
    )

    v1v2_rows = [
        ["Response Window (Stage 1)", "W = 6 d (baseline-free 0–7 d cumulative sum chain-merged ~21 d mega-storms)", "W = 3 d (lag 8–13 baseline ~0.45 subtracted; median storm duration 3.0 d; 59,137 vs 21,668 storms)", "Eliminates multi-week storm chaining so 'antecedent dry spell' actually precedes individual storms."],
        ["Noise Detection (Stages 1–2)", "Fixed single-span P95 threshold (11.27)", "Duration-scaled P95(L) ∝ L^0.801 (P95(4 d) = 6.72); fixed check retained", "Prevents longer merged windows from crossing threshold purely by integrating extra background days."],
        ["Dry-Interval Support (Stage 2)", "Hardcoded 14 d vs 2 d when min(dry) = 6 d (4 d out-of-support spline extrapolation!)", "Dynamic in-support [P10, P90] guarded by assert_in_support_contrast (3–10 d Malakar; 3–32 d arid)", "Eliminates boundary-spline sign inversion and dry_subhumid SE explosion."],
        ["Expectation 2 Model (Stage 2)", "Single model conditioning on BOTH SMAP AND collinear 14-day rain → +5.55 (opposite sign)", "Model 2A (Total Dry: no SMAP, no P14) → -8.0% Malakar (-14.7% USGS); Model 2B (+SMAP) shows 65–68% mediation", "Restores true total desiccation effect while quantifying topsoil-moisture mediation directly."],
        ["Stage 3 Collinearity & Alignment", "Uncentered interactions (cond. no. 3,250); rel_rpsyu index bug; linear log P only", "Mean-centered interactions (cond. no. 75); 3-df spline log P; .to_numpy() fix for RpSyu", "Removes 14× interaction SE distortion and guarantees exact RpSyu well-year alignment."],
        ["Clustering Metrics (Stage 3)", "Order-blind mean dry interval only (5 specs)", "Added Goh–Barabási burstiness B (VIF=1.00), wet-day Gini, ≥5 mm spacing & cluster frac (9 specs)", "Distinguishes true temporal storm clustering from simply having fewer rain days."],
        ["Climate Coverage (Stage 4C)", "Stage 3 run only on 93%-humid Malakar 485 wells (null) + noisy raw dGWL", "Added Stage 4C annual RpSy across 1,027 non-Malakar USGS wells (10,982 WYs; 326 non-humid wells) + |dGWL|≤15 m filter", "Uncovers precise Expectation 3 confirmation in arid/hyper-arid (+0.048/+0.031) & semi-arid burstiness (+0.044)."],
    ]
    _add_styled_table(
        doc,
        ["Component", "Version 1 Behavior", "Version 2 Correction", "Inference Impact"],
        v1v2_rows,
        [1.15, 1.78, 2.02, 1.95],
        font_size=7.6,
    )

    # ── SECTION 3: STAGE 1 ───────────────────────────────────────────────────
    _add_heading_1(doc, "3. Stage 1: Signal Check, Lag Structure, Noise Floor, and QC Flags (485 Wells)")
    ar_c = s1_wells["aridity_label"].value_counts().to_dict()
    _add_body(
        doc,
        f"Auditing all {s1['n_total_wells']} Malakar benchmark wells yields a median usable RpSy record of {s1['median_usable_years']:.1f} years, zero numerical artifacts, and {s1['n_smap_overlap_wells']} wells with ≥ 30 valid SMAP L3E days during the 2015–2022 overlap. Importantly, {ar_c.get('humid', 0)} of the 485 wells ({100*ar_c.get('humid', 0)/485:.1f}%) sit in the UNEP Humid class, with only {485 - ar_c.get('humid', 0)} non-humid wells (dry sub-humid={ar_c.get('dry_subhumid', 0)}, semi-arid={ar_c.get('semi_arid', 0)}, arid={ar_c.get('arid', 0)}).",
    )

    s1_rows = [
        ["Total audited wells (Malakar 2025)", str(s1["n_total_wells"]), "100.0%", f"Zero silent drops; humid={ar_c.get('humid',0)}, dry_subhumid={ar_c.get('dry_subhumid',0)}, semi_arid={ar_c.get('semi_arid',0)}, arid={ar_c.get('arid',0)}"],
        ["Unflagged ('clean') wells", str(s1["n_total_wells"] - s1["n_any_confounder"]), f"{100*(s1['n_total_wells']-s1['n_any_confounder'])/485:.1f}%", "No confined, near-stream, pumping, snowmelt, or trapped-air flags"],
        ["Flag: Snowmelt / winter frost", str(s1["n_snowmelt"]), f"{100*s1['n_snowmelt']/485:.1f}%", "≥5% spring SMAP snow/frozen fraction or lat ≥ 38°N & ≥25% dry MAM RpSy"],
        ["Flag: Near mapped stream", str(s1["n_stream_near"]), f"{100*s1['n_stream_near']/485:.1f}%", "NHDPlus flowline distance ≤ 250 m"],
        ["Flag: Pumping / irrigation / urban", str(s1["n_pumping_irrigation"]), f"{100*s1['n_pumping_irrigation']/485:.1f}%", "LANID ≥10% (1 km) / ≥25% (5 km), NLCD urban ≥50%, or summer reversals"],
        ["Flag: Trapped air (Lisse effect)", str(s1["n_trapped_air"]), f"{100*s1['n_trapped_air']/485:.1f}%", "≥2 intense rains (>25 mm) with ≥70% rapid spike reversal in 1–2 d"],
        ["Flag: Confined aquifer", str(s1["n_confined"]), f"{100*s1['n_confined']/485:.1f}%", "NWIS aqfr_type_cd == 'C' (all 4 kept flagged)"],
        ["SMAP L3E overlap wells (≥30 d)", str(s1["n_smap_overlap_wells"]), f"{100*s1['n_smap_overlap_wells']/485:.1f}%", "Excluding out-of-swath 2047 and snow/frozen days (32|64|256)"],
    ]
    _add_styled_table(
        doc,
        ["Stage 1 Audit Category", "Wells", "% of 485", "Criterion / Note"],
        s1_rows,
        [2.05, 0.55, 0.70, 3.60],
        right_align_cols={1, 2},
    )

    _add_figure(
        doc,
        fig / "fig_stage1_example_hydrographs.png",
        1,
        "Representative 2018–2019 daily hydrographs showing PRISM 4 km rainfall (blue bars), Malakar daily RpSy (green), and inverted depth-to-water (purple) across a clean humid well, a clean non-humid well, and a confounder-flagged well.",
        width_in=6.4,
    )

    nf = s1["noise_floor_rpsy_rel"]
    nfu = s1["noise_floor_rpsyu_rel"]
    lag0 = float(s1_lag.loc[s1_lag["lag_days"] == 0, "mean_rel_rpsy"].iloc[0])
    lag0_rise_mm = 1000.0 * float(s1_lag.loc[s1_lag["lag_days"] == 0, "mean_gwl_rise_m"].iloc[0])
    lag_tail = float(s1_lag[(s1_lag["lag_days"] >= 8) & (s1_lag["lag_days"] <= 13)]["mean_rel_rpsy"].mean())
    _add_body(
        doc,
        f"Impulse-response profiling across isolated storms (≥ 5 mm after ≥ 3 dry days) peaks sharply at day 0 (mean {lag0:.2f} × well daily mean; water-table rise {lag0_rise_mm:+.1f} mm) and decays back toward the lag 8–13 rain-free background plateau ({lag_tail:.2f} × mean) within three days (Figure 2). Subtracting this rain-free baseline yields a median per-well 75% excess-response duration of {s1['median_response_duration_p75']:.1f} days—defining W = {s1['recommended_response_window_days']} days (capturing ~95% of mean excess impulse). Across {nf['n_blocks']:,} rain-free 4-day blocks, daily RpSy spread varies minimally with days since last rain (Spearman ρ = {s1['rain_free_spearman_rho']:.4f}; Figure 3), yielding a 4-day P95 noise threshold of {nf['noise_threshold_rel']:.3f} × mean daily RpSy ({nfu['noise_threshold_rel']:.3f} for RpSyu) with empirical span scaling P95(L) ∝ L^{nf['noise_span_alpha']:.3f} across spans 2–7 d (3.88, 5.30, 6.72, 8.04, 10.56).",
    )

    rf_rows = [
        [
            str(r["dsr_bin"]),
            f"{int(r['n_obs']):,}",
            f"{r['median']:.3f}",
            f"{r['iqr']:.3f}",
            f"{r['p90']:.3f}",
            f"{r['p95']:.3f}",
        ]
        for _, r in s1_rf.iterrows()
    ]
    _add_styled_table(
        doc,
        ["Days Since Rain (≥0.5 mm)", "N Days", "Median Rel. RpSy", "IQR", "P90", "P95"],
        rf_rows,
        [1.75, 1.00, 1.15, 1.00, 1.00, 1.00],
        right_align_cols={1, 2, 3, 4, 5},
    )

    _add_figure(
        doc,
        fig / "fig_stage1_lag_distribution.png",
        2,
        "Mean relative daily RpSy (solid green, IQR shaded) and mean daily water-table rise (dashed purple) at lags 0–14 days after isolated ≥ 5 mm storms across the 485 Malakar wells. Subtracting the lag 8–13 rain-free plateau (~0.45) establishes W = 3 days.",
        width_in=5.8,
    )
    _add_figure(
        doc,
        fig / "fig_stage1_rain_free_noise.png",
        3,
        "Distribution of relative daily RpSy on rain-free days (< 0.5 mm) binned by days since last rain, demonstrating near-invariance (Spearman ρ = -0.0459) and quantifying background MRC/WTF noise.",
        width_in=5.8,
    )

    _add_inference_box(
        doc,
        "Stage 1 Key Inferences & Hydrological Implications",
        [
            (
                "Fast Shallow-Aquifer Percolation Dominates the Benchmark: ",
                "Because excess water-table rise peaks on day 0 (+16.9 mm) and exhausts ~95% of its impulse by day 3, the Malakar 485 network primarily reflects shallow unconfined aquifers with fast pressure/percolation coupling. Any multi-week recharge window (such as V1's W = 6 d) integrates flat background drainage (~0.45 × mean/d) and artificially chains separate weather systems.",
            ),
            (
                "MRC/WTF Background Noise Is Stationary Across Dry Spells: ",
                "The negligible correlation between rain-free RpSy and days since last rain (ρ = -0.0459) confirms that Stage 2 dry-interval effects are NOT an artifact of recession-curve drift during dry spells—while the sub-linear span exponent (α = 0.801 < 1.0) reflects modest multi-day autocorrelation in background head fluctuations.",
            ),
            (
                "Sample Aridity Imbalance Dictates Extension Strategy: ",
                "With 93.4% of the 485 benchmark wells in humid climates and 76.7% carrying at least one environmental flag (snowmelt, stream proximity, or pumping/irrigation), two design safeguards are essential: clean-well-only sensitivity checks (113 unflagged wells) and independent expansion into the 6,427-well CONUS USGS archive (Stages 4B–4C) to achieve statistical power in drylands.",
            ),
        ],
    )

    # ── SECTION 4: STAGE 2 ───────────────────────────────────────────────────
    _add_heading_1(doc, "4. Stage 2: Storm-Scale Response, Pre-Storm Soil Moisture, and Dry Spacing (2015–2022)")
    _add_body(
        doc,
        f"During the 2015–2022 SMAP–Malakar overlap, {aud_p['n_raw_episodes']:,} rainy episodes (≥ 0.5 mm) merge into {aud_p['n_merged_events']:,} disjoint [D_start, D_end + {sva['response_window_days']} d] windows; {aud_p['n_dropped_incomplete_rpsy_or_ppt']:,} incomplete windows are excluded transparently, leaving {aud_p['n_retained_events']:,} complete events and {sva['n_storms_matched']:,} storms matched to strict pre-storm SMAP L3E across 342 wells (only {sva['n_wells_dropped_logit_invariant']} wells dropped from logit for zero response variance). Empirical [P10, P90] antecedent dry spacing spans {dry_lo_p}–{dry_hi_p} days.",
    )

    _add_body(
        doc,
        f"Stage 2 fits two complementary within-well fixed-effects two-part spline models on identical matched storms: Model 2A (Total Dry-Interval Model, omitting SMAP and collinear 14-day rainfall) provides the unconfounded test of Expectation 2, while Model 2B (+SMAP, omitting 14-day rainfall) tests Expectation 1 and quantifies how much of Expectation 2 operates through antecedent soil drying. Adding pre-storm SMAP substantially improves matched storm-occurrence fit (ΔLogLik = +{sva['delta_loglik']:.2f}, and +{sva['delta_loglik_beyond_p14']:.2f} even beyond prior 14-day rainfall; McFadden R² {sva['no_smap_mcfadden_r2']:.4f} → {sva['with_smap_mcfadden_r2']:.4f}; AUC {sva['no_smap_auc']:.4f} → {sva['with_smap_auc']:.4f}; positive within-R² {sva['no_smap_pos_within_r2']:.4f} → {sva['with_smap_pos_within_r2']:.4f}; Figure 6). All Stage 2→3 gate checks passed (gate passed = {s2_gate['passed']}).",
    )

    s2_table_specs = [
        ("Expectation 1 — Wet (P80) vs Dry (P20) SM (All)", "Model 2B (+SMAP)", s2b, "sm_wet80_vs_dry20"),
        ("Expectation 1 — Humid Wells Subset", "Model 2B (+SMAP)", s2b, "sm_wet_vs_dry_humid"),
        ("Expectation 1 — Non-Humid Wells Subset (Small N)", "Model 2B (+SMAP)", s2b, "sm_wet_vs_dry_nonhumid"),
        (f"Expectation 2 — Total Dry Interval ({dry_hi_p} d vs {dry_lo_p} d)", "Model 2A (Total)", s2a, "dry_p90_vs_p10"),
        (f"Expectation 2 — Total Dry at High PET (P75)", "Model 2A (Total)", s2a, "dry_p90_vs_p10_high_pet"),
        (f"Expectation 2 — Total Dry at Low PET (P25)", "Model 2A (Total)", s2a, "dry_p90_vs_p10_low_pet"),
        (f"Mediation Check — Direct Dry ({dry_hi_p} d vs {dry_lo_p} d | SMAP)", "Model 2B (+SMAP)", s2b, "dry_p90_vs_p10"),
        ("Storm Depth — P75 vs P25 Depth (Control)", "Model 2B (+SMAP)", s2b, "storm_p75_vs_p25"),
    ]
    prim_rows = []
    for label, mod_lbl, df_idx, base in s2_table_specs:
        r_pct = df_idx.loc[f"{base}_pct_ey"]
        r_dey = df_idx.loc[f"{base}_dey"]
        r_dp = df_idx.loc[f"{base}_dprob"]
        st = "Inconclusive" if bool(r_pct["inconclusive"]) else "Precise"
        if "Mediation Check" in label and bool(r_pct["inconclusive"]):
            st = f"Mediated ({smed['pct_dry_effect_mediated_by_smap']:.1f}%)"
        prim_rows.append(
            [
                label,
                mod_lbl,
                _fmt_pct(r_pct["estimate"], r_pct["ci95_low"], r_pct["ci95_high"], digits=1),
                _fmt_val_ci(r_dey["estimate"], r_dey["ci95_low"], r_dey["ci95_high"], digits=2),
                f"{100*r_dp['estimate']:+.1f} pp",
                st,
            ]
        )
    _add_styled_table(
        doc,
        ["Primary Stage 2 Contrast (n = 59,137 storms)", "Model", "% ΔE[Y] (95% CI)", "ΔE[rel RpSy] (95% CI)", "ΔP(resp)", "Status"],
        prim_rows,
        [2.10, 0.90, 1.40, 1.15, 0.60, 0.75],
        right_align_cols={4},
        font_size=7.9,
    )

    _add_figure(
        doc,
        fig / "fig_stage2_response_curves.png",
        4,
        f"Partial expected storm recharge curves (E[rel RpSy], W = 3 d) versus storm depth at dry (P20, orange) and wet (P80, green) pre-storm SMAP soil moisture across all Malakar wells (n = {sva['n_storms_matched']:,}), humid wells (n = 57,573), and the small non-humid subset (n = 1,564).",
        width_in=6.5,
    )

    _add_heading_2(doc, "4.1 Sensitivity Across All 12 Rainfall, Window, Noise, Product, and Clean-Well Specifications")
    _add_body(
        doc,
        f"Across all {len(s2_spec_names)} sensitivity specifications (Table below and Figure 5), Expectation 1 (Model 2B Wet P80 vs Dry P20 SM) is strictly positive and precise in {n_exp1_pos}/{len(s2_spec_names)} tests, ranging from +20.8% (SMAP+SMOS) and +21.7% (long window) to +54.1% (SMAP L4 0–100 cm root-zone) and +56.7% (clean unflagged wells). Expectation 2 (Model 2A Total Long P90 vs Short P10 Dry) is strictly negative and precise in {n_exp2_neg}/{len(s2_spec_names)} tests (−2.2% to −16.5%), and negative (−7.4% [−12.4%, +2.5%]) on the smaller recommended-only SMAP subset.",
    )

    sens_rows = []
    for sp in s2_spec_names:
        sm_r = _lookup(s2_sens, spec_name=sp, model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")
        dr_r = _lookup(s2_sens, spec_name=sp, model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_pct_ey")
        st_r = _lookup(s2_sens, spec_name=sp, model_type="model_2b_smap", contrast="storm_p75_vs_p25_dey")
        d_span = f"{int(round(dr_r['dry_lo_days']))}–{int(round(dr_r['dry_hi_days']))} d"
        sens_rows.append(
            [
                sp,
                d_span,
                f"{st_r['estimate']:+.2f}",
                _fmt_pct(sm_r["estimate"], sm_r["ci95_low"], sm_r["ci95_high"], digits=1),
                "Precise" if not bool(sm_r["inconclusive"]) else "Inconclusive",
                _fmt_pct(dr_r["estimate"], dr_r["ci95_low"], dr_r["ci95_high"], digits=1),
                "Precise" if not bool(dr_r["inconclusive"]) else "Inconclusive",
            ]
        )
    _add_styled_table(
        doc,
        ["Specification", "Dry P10–90", "Storm ΔE[Y]", "Exp. 1: Wet vs Dry SM (% ΔE[Y])", "Exp. 1", "Exp. 2: Total Dry (% ΔE[Y])", "Exp. 2"],
        sens_rows,
        [1.12, 0.58, 0.62, 1.54, 0.72, 1.54, 0.78],
        right_align_cols={2},
        font_size=7.7,
    )

    _add_figure(
        doc,
        fig / "fig_stage2_contrasts_and_sensitivities.png",
        5,
        "Forest plot across all 12 Stage 2 sensitivity specifications (HUC-2 block-bootstrap 95% CIs) showing % change in expected relative RpSy for Expectation 1 (Model 2B Wet P80 vs Dry P20 SM, 12/12 strictly positive) and Expectation 2 (Model 2A Total Long P90 vs Short P10 Dry, 11/12 strictly negative).",
        width_in=6.5,
    )
    _add_figure(
        doc,
        fig / "fig_stage2_smap_value_added.png",
        6,
        f"Matched complete-case model comparison (n = {sva['n_storms_matched']:,} storms) comparing Model 2A (without SMAP) against Model 2B (+ pre-storm SMAP L3E): ΔLogLik = +{sva['delta_loglik']:.1f} (+{sva['delta_loglik_beyond_p14']:.1f} beyond 14-day rainfall), AUC {sva['no_smap_auc']:.4f} → {sva['with_smap_auc']:.4f}, and positive within-R² {sva['no_smap_pos_within_r2']:.4f} → {sva['with_smap_pos_within_r2']:.4f}.",
        width_in=5.5,
    )

    ws_hipet = _lookup(s2_sens, spec_name="win_short", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_high_pet_pct_ey")
    _add_inference_box(
        doc,
        "Stage 2 Key Inferences: Antecedent Moisture Priming & Dry-Interval Mediation",
        [
            (
                "Inference 2.1 — Soil Moisture Controls Both Recharge Triggering and Volume (Expectation 1): ",
                "Wet antecedent soils increase BOTH the likelihood that a storm produces measurable recharge (+7.9 pp) AND recharge magnitude once triggered (+3.9% log-scale), shifting the entire depth-response curve upward (Figure 4). Because the response strengthens markedly with SMAP L4 0–100 cm root-zone moisture (+54.1%) and on clean unflagged wells (+56.7%), the true vadose-zone storage control is even larger than surficial 0–5 cm satellite retrievals alone suggest.",
            ),
            (
                "Inference 2.2 — Topsoil Desiccation Mediates Roughly Two-Thirds of Expectation 2: ",
                f"In Model 2A, lengthening antecedent dry spacing from {dry_lo_p} d to {dry_hi_p} d lowers expected storm recharge by -8.0% (-1.9 pp occurrence, -2.4% log-magnitude). Conditioning on pre-storm SMAP in Model 2B removes {smed['pct_dry_effect_mediated_by_smap']:.1f}% of the overall ΔE[Y] penalty (-0.516 → -0.183, crossing zero) and 80% of the occurrence penalty (-1.86 pp → -0.37 pp), directly linking Expectation 2 to soil drying rather than unmeasured elapsed-time artifacts.",
            ),
            (
                "Inference 2.3 — High-PET Drying Timescale Explains the Summer Contrast: ",
                f"In humid Malakar wells, Low-PET (cool-season) storms dry gradually across 3–10 days (-12.3% penalty), whereas peak-summer High-PET demand depletes near-surface moisture so rapidly that soils are already dry by day 3 (leaving little incremental drop from 3→10 d, -1.0% inconclusive). Shortening the window to W = 2 d (win_short, 9 d vs 2 d) captures that fast summer drydown and recovers a precise High-PET penalty ({ws_hipet['estimate']:+.1f}% [{ws_hipet['ci95_low']:+.1f}%, {ws_hipet['ci95_high']:+.1f}%]), corroborated by Stage 4B non-Malakar humid (-5.9%) and dry sub-humid (-26.8%) High-PET penalties.",
            ),
            (
                "Inference 2.4 — Satellite Soil Moisture Adds Information Beyond Rainfall Proxies: ",
                f"Even after controlling for prior 14-day precipitation, pre-storm SMAP still yields ΔLogLik = +{sva['delta_loglik_beyond_p14']:.1f}—proving that direct L-band moisture observations capture real soil drainage, vegetation transpiration, and texture memory that rainfall-only indices miss.",
            ),
        ],
    )

    # ── SECTION 5: STAGE 3 ───────────────────────────────────────────────────
    _add_heading_1(doc, "5. Stage 3: Annual Concentration, Storm Spacing, and Burstiness (485 Malakar Wells, 1982–2022)")
    c_ov = s3_col["overall"]
    c_b05 = s3_col["gini_vs_burstiness05"]
    c_gw5 = s3_col["gini_wet_vs_dry5mm"]
    _add_body(
        doc,
        f"Across {s3_stat['n_water_years_primary']:,} nearly complete water years ({int(s3_prim.loc['conc_diff_clustered_minus_isolated', 'n_water_years']):,} with lagged prior-year recharge across {int(s3_prim.loc['conc_diff_clustered_minus_isolated', 'n_wells'])} wells), all-day precipitation Gini and mean dry interval are moderately correlated within wells (within-r = {c_ov['within_r']:.3f}, VIF = {c_ov['within_vif']:.2f}; Figure 7). Separating order-blind concentration from genuine temporal clustering eliminates collinearity almost completely: Gini vs. Goh–Barabási dry-spell burstiness has within-r = {c_b05['within_r']:.3f} (VIF = {c_b05['within_vif']:.2f}), and wet-day Gini vs. ≥5 mm storm spacing has within-r = {c_gw5['within_r']:.3f} (VIF = {c_gw5['within_vif']:.2f}). Mean-centering predictors lowered the regression condition number from 3,250 to 75, and soil moisture is strictly excluded as an annual timing mediator.",
    )

    coef_map = s3_coef.set_index("feature")["beta"].to_dict()
    _add_body(
        doc,
        f"Within-well fixed-effects OLS with a 3-df spline on log(annual P) explains {s3_prim.loc['conc_diff_clustered_minus_isolated', 'within_r2']:.3f} of year-to-year recharge variance, governed by annual precipitation (linear elasticity {s3_lin.loc['log_ppt_elasticity', 'estimate']:.3f} [{s3_lin.loc['log_ppt_elasticity', 'ci95_low']:.3f}, {s3_lin.loc['log_ppt_elasticity', 'ci95_high']:.3f}]), cool-season precipitation share ({coef_map['cool_season_share']:+.3f}), annual PET ({coef_map['z_pet_annual']:+.3f} per SD), and prior-year recharge carryover ({coef_map['lag1_rel_rpsy_annual']:+.3f}). Within this 93%-humid benchmark, 8 of 9 concentration × spacing specifications cross zero (inconclusive; Figure 8), while gini_x_burstiness05 yields a small negative humid interaction ({s3_b05.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f} [{s3_b05.loc['conc_diff_clustered_minus_isolated', 'ci95_low']:+.4f}, {s3_b05.loc['conc_diff_clustered_minus_isolated', 'ci95_high']:+.4f}]).",
    )

    s3_rows = []
    for sp in s3_eff["spec_name"].drop_duplicates():
        sub = s3_eff[s3_eff["spec_name"] == sp].set_index("effect_name")
        g_cl = sub.loc["conc_1sd_at_clustered"]
        g_is = sub.loc["conc_1sd_at_isolated"]
        g_df = sub.loc["conc_diff_clustered_minus_isolated"]
        metric_pair = f"{g_df['conc_metric']} × {g_df['spacing_metric']}"
        s3_rows.append(
            [
                sp,
                metric_pair.replace("mean_dry_interval_", "dry_").replace("dry_burstiness_", "burst_"),
                f"{int(g_df['n_water_years']):,} ({int(g_df['n_wells'])})",
                _fmt_val_ci(g_cl["estimate"], g_cl["ci95_low"], g_cl["ci95_high"], digits=3),
                _fmt_val_ci(g_is["estimate"], g_is["ci95_low"], g_is["ci95_high"], digits=3),
                _fmt_val_ci(g_df["estimate"], g_df["ci95_low"], g_df["ci95_high"], digits=3),
                "Inconclusive" if bool(g_df["inconclusive"]) else "Precise (< 0)",
            ]
        )
    _add_styled_table(
        doc,
        ["Specification", "Metrics", "WY (Wells)", "Conc. (Clustered)", "Conc. (Isolated)", "Clustered − Isolated", "Exp. 3"],
        s3_rows,
        [1.05, 1.15, 0.72, 1.12, 1.12, 1.12, 0.62],
        font_size=7.4,
    )

    _add_figure(
        doc,
        fig / "fig_stage3_gini_spacing_collinearity.png",
        7,
        "Within-well demeaned relationship between daily precipitation Gini index and mean inter-storm dry interval across 6,128 Malakar water years (within-well r = 0.549, VIF = 1.43), confirming empirical separability between concentration and spacing.",
        width_in=5.8,
    )
    _add_figure(
        doc,
        fig / "fig_stage3_concentration_spacing_effects.png",
        8,
        "Stage 3 Expectation 3 contrasts (Clustered − Isolated concentration effect) across all 9 annual specifications in the 93%-humid 485-well Malakar benchmark (95% HUC-2 block-bootstrap CIs).",
        width_in=6.1,
    )

    _add_inference_box(
        doc,
        "Stage 3 Key Inferences: Annual Controls in Humid-Dominated Aquifers",
        [
            (
                "Inference 3.1 — Total Rainfall Volume & Seasonality Dominate Annual Budgets: ",
                "Annual recharge scales nearly proportionally with total precipitation (elasticity 0.962) and rises sharply when a larger share falls during cool, low-PET months (+0.470) or following a wet prior water year (+0.133 carryover). Higher annual evaporative demand reduces recharge directly (-0.068 per SD of PET).",
            ),
            (
                "Inference 3.2 — Why Humid Aquifers Show Null or Slightly Negative Clustering Effects: ",
                "In energy-limited humid basins, root-zone soils are already frequently near field capacity during recharge seasons. Concentrating heavy rain into tight bursts (higher Goh–Barabási burstiness B) exceeds infiltration/storage capacity and diverts excess water into surface runoff rather than deep percolation—explaining the small negative burstiness contrast (-0.008) and motivating the multi-climate dryland test in Stage 4C.",
            ),
        ],
    )

    # ── SECTION 6: STAGE 4 ───────────────────────────────────────────────────
    _add_heading_1(doc, "6. Stage 4: Spatial Transfer Validation & 6,427-Well CONUS Extensions (Stages 4A–4C)")
    _add_heading_2(doc, "6.1 Stage 4A: Malakar Python Port & Leave-One-HUC2-Out Spatial Transfer (485 Wells)")
    val = s4["malakar_port_validation"]
    n_auc_imp = int((s4_cv["delta_auc_smap"] > 0).sum())
    n_r2_imp = int((s4_cv["delta_r2_smap"] > 0).sum())
    n_folds = len(s4_cv)
    _add_body(
        doc,
        f"Before extending to independent USGS wells, the vectorized Python port of Malakar's linear MRC (dH/dt = a + bH on 6-day dry segments) and daily RpSy algorithm was benchmarked against the published 485-well Malakar archive: median per-well daily correlation is r = {val['median_daily_pearson_r']:.4f} (P25 = {val['p25_daily_pearson_r']:.4f}) and median 4-day correlation is r = {val['median_4day_pearson_r']:.4f}. In {n_folds}-fold leave-one-HUC2-out cross-validation (grouping basins < 5 wells into SMALL_HUC2_POOL), adding pre-storm SMAP lifts median out-of-region occurrence AUC from {s4['spatial_cv_median_auc_nosmap']:.3f} to {s4['spatial_cv_median_auc_smap']:.3f} (improving {n_auc_imp}/{n_folds} held-out basins) and improves positive-magnitude within-R² in {n_r2_imp}/{n_folds} basins (Figure 9).",
    )

    cv_rows = [
        [
            str(r["held_out_fold"]),
            str(int(r["n_test_wells"])),
            f"{int(r['n_test_storms']):,}",
            f"{r['auc_no_smap']:.3f}",
            f"{r['auc_with_smap']:.3f}",
            f"{r['delta_auc_smap']:+.4f}",
            f"{r['within_r2_with_smap']:.3f}",
            f"{r['delta_r2_smap']:+.4f}",
        ]
        for _, r in s4_cv.iterrows()
    ]
    _add_styled_table(
        doc,
        ["Held-Out HUC-2", "Wells", "Storms", "AUC (2A)", "AUC (2B)", "ΔAUC (+SM)", "R² (2B)", "ΔR² (+SM)"],
        cv_rows,
        [1.35, 0.55, 0.72, 0.75, 0.75, 0.90, 0.78, 0.90],
        right_align_cols={1, 2, 3, 4, 5, 6, 7},
        font_size=7.9,
    )

    _add_figure(
        doc,
        fig / "fig_stage4_spatial_transfer.png",
        9,
        f"Leave-one-HUC2-out cross-validation across {n_folds} regional folds comparing Model 2A (No SMAP) vs Model 2B (+SMAP) on out-of-region within-well occurrence AUC (left; median 0.854 → 0.860, {n_auc_imp}/{n_folds} improved) and positive-magnitude within-R² gain (right; {n_r2_imp}/{n_folds} improved).",
        width_in=6.4,
    )

    _add_heading_2(doc, "6.2 Stage 4B: Independent CONUS Storm Extension Across All 5 UNEP Aridity Classes (6,427 Wells)")
    ext = s4["extension_summary"]
    n485_ar = s4_non485_w["aridity_label"].value_counts().to_dict()
    _add_body(
        doc,
        f"Streaming all {ext['n_non485_wells']:,} independent non-Malakar USGS daily wells (humid={n485_ar.get('humid',0):,}, semi_arid={n485_ar.get('semi_arid',0):,}, arid={n485_ar.get('arid',0):,}, dry_subhumid={n485_ar.get('dry_subhumid',0):,}, hyper_arid={n485_ar.get('hyper_arid',0):,}) identifies {ext['n_mrc_valid']:,} wells with physically valid negative-slope recession curves and 152,878 complete SMAP-era storms across 803 wells (2015–2026). Replicating Stage 2 with W = 3 d and per-stratum in-support [P10, P90] bounds strongly confirms BOTH storm-scale expectations (Table below and Figure 10): Expectation 1 is strictly positive overall ({ext_all_sm_pct['estimate']:+.1f}%), in humid (+48.0%), dry sub-humid ({ext_dsh_sm_pct['estimate']:+.1f}%; ΔP = +27.2 pp), AND semi-arid basins ({ext_sa_sm_pct['estimate']:+.1f}%; ΔP = +5.7 pp), while Expectation 2 (Model 2A Total) is strictly negative overall ({ext_all_dry_pct['estimate']:+.1f}%, {ext_all_med_pct:.1f}% SMAP-mediated), in humid wells (−12.1% overall; High-PET {ext_hum_hipet_pct['estimate']:+.1f}%; Low-PET −15.2%, {ext_hum_med_pct:.1f}% SMAP-mediated), and sharpest in dry sub-humid wells ({ext_dsh_dry_pct['estimate']:+.1f}% overall; High-PET {ext_dsh_hipet_pct['estimate']:+.1f}%; Low-PET −31.6%). In arid/hyper-arid basins, cool-season Low-PET recharge exhibits a precise {ext_arid_lopet_pct['estimate']:+.1f}% dry-spell penalty.",
    )

    ext_rows = []
    for strat in ("all_non485", "humid", "dry_subhumid", "semi_arid", "arid_and_hyper"):
        sm_pct = _lookup(s4_ext, aridity_stratum=strat, model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_pct_ey")
        sm_dp = _lookup(s4_ext, aridity_stratum=strat, model_type="model_2b_smap", contrast="sm_wet80_vs_dry20_dprob")
        dr_pct = _lookup(s4_ext, aridity_stratum=strat, model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_pct_ey")
        hi_pct = _lookup(s4_ext, aridity_stratum=strat, model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_high_pet_pct_ey")
        d_span = f"{int(round(dr_pct['dry_lo_days']))}–{int(round(dr_pct['dry_hi_days']))} d"
        ext_rows.append(
            [
                strat,
                f"{int(sm_pct['n_wells'])} ({int(sm_pct['n_storms']):,})",
                d_span,
                _fmt_pct(sm_pct["estimate"], sm_pct["ci95_low"], sm_pct["ci95_high"], digits=1),
                f"{100*sm_dp['estimate']:+.1f} pp",
                _fmt_pct(dr_pct["estimate"], dr_pct["ci95_low"], dr_pct["ci95_high"], digits=1),
                _fmt_pct(hi_pct["estimate"], hi_pct["ci95_low"], hi_pct["ci95_high"], digits=1),
            ]
        )
    _add_styled_table(
        doc,
        ["UNEP Stratum", "Wells (Storms)", "Dry P10–90", "Exp. 1 (2B): SM % ΔE[Y]", "Exp. 1 ΔP", "Exp. 2 (2A): Total Dry % ΔE[Y]", "Exp. 2 High-PET % ΔE[Y]"],
        ext_rows,
        [0.90, 0.92, 0.56, 1.38, 0.58, 1.28, 1.28],
        right_align_cols={4},
        font_size=7.4,
    )

    _add_figure(
        doc,
        fig / "fig_stage4_conus_aridity_extension.png",
        10,
        "Independent Stage 4B CONUS storm extension across 803 non-Malakar USGS wells (152,878 storms) stratified by UNEP aridity class: Expectation 1 (left, Model 2B) is precisely positive in humid, dry sub-humid, and semi-arid basins; Expectation 2 (right, Model 2A Total) is precisely negative overall, in humid, and most strongly in dry sub-humid basins.",
        width_in=6.5,
    )

    _add_heading_2(doc, "6.3 Stage 4C: CONUS Annual Expectation 3 Extension (1,027 Valid-MRC Wells) & Water-Level Fallback")
    _add_body(
        doc,
        f"To overcome the 93%-humid bias of the Malakar 485 benchmark, Stage 4C computed annual water-year RpSy across all {ext['n_mrc_valid']:,} valid-MRC non-Malakar USGS wells ({ext['n_annual_rpsy_wy_non485']:,} WYs; 10,982 lagged WYs across 1,027 wells) and ran the centered Stage 3 spline regressions across all five aridity strata (Table below and Figure 11).",
    )

    s4c_rows = []
    for strat in ("all_non485", "humid_non485", "nonhumid_non485", "semi_arid_non485", "arid_hyper_non485"):
        for suf, m_lbl in (
            ("gini_x_dry05", "Gini × Dry05"),
            ("gini_wet_x_dry5mm", "Wet-Gini × Dry5"),
            ("gini_x_burst05", "Gini × Burst05"),
        ):
            r_cl = _lookup(s4_ann, spec_name=f"{strat}__{suf}", effect_name="conc_1sd_at_clustered")
            r_is = _lookup(s4_ann, spec_name=f"{strat}__{suf}", effect_name="conc_1sd_at_isolated")
            r_df = _lookup(s4_ann, spec_name=f"{strat}__{suf}", effect_name="conc_diff_clustered_minus_isolated")
            status = (
                "Inconclusive"
                if bool(r_df["inconclusive"])
                else ("Confirmed (> 0)" if float(r_df["estimate"]) > 0 else "Precise (< 0)")
            )
            s4c_rows.append(
                [
                    strat.replace("_non485", ""),
                    m_lbl,
                    f"{int(r_df['n_water_years']):,} ({int(r_df['n_wells'])})",
                    _fmt_val_ci(r_cl["estimate"], r_cl["ci95_low"], r_cl["ci95_high"], digits=3),
                    _fmt_val_ci(r_is["estimate"], r_is["ci95_low"], r_is["ci95_high"], digits=3),
                    _fmt_val_ci(r_df["estimate"], r_df["ci95_low"], r_df["ci95_high"], digits=3),
                    status,
                ]
            )
    _add_styled_table(
        doc,
        ["Stratum", "Metrics", "WY (Wells)", "Conc. (Clustered)", "Conc. (Isolated)", "Clustered − Isolated", "Exp. 3"],
        s4c_rows,
        [0.82, 0.95, 0.78, 1.15, 1.15, 1.18, 0.87],
        font_size=7.4,
    )

    _add_figure(
        doc,
        fig11_path,
        11,
        "Stage 4C independent CONUS annual Expectation 3 extension across 10,982 lagged water years (1,027 valid-MRC non-Malakar USGS wells). Filled markers denote 95% HUC-2 CIs excluding zero: arid/hyper-arid wells precisely confirm Expectation 3 on both Gini × Dry05 (+0.048) and Wet-Gini × Dry5 (+0.031), semi-arid wells confirm Expectation 3 on dry-spell burstiness (+0.044), and humid wells show the opposite sign (−0.031).",
        width_in=6.5,
    )

    _add_body(
        doc,
        "Where daily RpSy could not be inferred cleanly, Stage 4B evaluated annual water-year water-level change (dGWL = end-of-WY minus start-of-WY median elevation, in m) with mean-centered interactions, 3-df spline log(P), and a sensitivity filter removing extreme pumping/recovery years (|dGWL| > 15 m). Across all three subsets (up to 27,618 water years in 2,297 wells), raw water-table head changes remain inconclusive.",
    )

    gwl_rows = [
        [
            r["subset"],
            r["effect_name"].replace("dgwl_", ""),
            f"{int(r['n_water_years']):,} ({int(r['n_wells'])})",
            f"{r['estimate_m']:+.3f} m",
            f"[{r['ci95_low_m']:+.3f}, {r['ci95_high_m']:+.3f}]",
            "Inconclusive" if bool(r["inconclusive"]) else "Precise",
        ]
        for _, r in s4_gwl.iterrows()
    ]
    _add_styled_table(
        doc,
        ["Fallback Sample", "Annual dGWL Contrast", "WY (Wells)", "Estimate", "95% HUC-2 CI", "Status"],
        gwl_rows,
        [1.75, 1.55, 0.88, 0.72, 1.25, 0.75],
        right_align_cols={2, 3},
        font_size=7.7,
    )

    _add_inference_box(
        doc,
        "Stage 4 Key Inferences: Aridity Gradients, Regime Flips, and Spatial Transferability",
        [
            (
                "Inference 4.1 — Transition Climates Are Maximum Leverage Zones for Antecedent Moisture: ",
                "Dry sub-humid (+212.7% Exp. 1; -30.7% Exp. 2; -26.8% High-PET) and semi-arid (+61.0% Exp. 1) aquifers sit squarely on the vadose-zone storage threshold: soils swing regularly between moisture-starved and conductive states, making pre-storm wetness and inter-storm spacing decisive controllers of whether rainfall penetrates below the root zone.",
            ),
            (
                "Inference 4.2 — Expectation 3 Flips Sign Across the Humid-to-Arid Continuum: ",
                f"In arid/hyper-arid basins (213 wells, 1,352 WYs), isolated storms lose their moisture to evaporation between events, so concentrated precipitation only generates strong recharge when clustered (+0.067 clustered vs. +0.019 isolated; difference {s4c_arid_gd['estimate']:+.4f} on Gini × Dry05 and {s4c_arid_gw['estimate']:+.4f} on Wet-Gini × Dry5, while longer ≥5 mm spacing lowers annual recharge by {s4c_arid_sp5['estimate']:+.3f}). In humid basins (701 wells), soils are frequently wet enough that clustered storms spill into runoff ({s4c_hum_gd['estimate']:+.4f}). Pooling humid and arid wells cancels these opposite regimes—explaining why Version 1's humid-dominated benchmark missed Expectation 3.",
            ),
            (
                "Inference 4.3 — Why True Burstiness Matters in Semi-Arid Climates: ",
                f"In semi-arid wells (94 wells, 935 WYs), order-blind mean dry interval reverses sign (-0.066) because shorter mean spacing correlates with more numerous small, sub-threshold wet days, whereas Goh–Barabási burstiness B cleanly isolates genuine temporal clustering and precisely confirms Expectation 3 ({s4c_sa_b05['estimate']:+.4f} [{s4c_sa_b05['ci95_low']:+.4f}, {s4c_sa_b05['ci95_high']:+.4f}]).",
            ),
            (
                "Inference 4.4 — Deep Vadose Lags & Pumping Noise Explain Two Residual Nulls: ",
                "In arid/hyper-arid basins, storm-scale W = 3 d SMAP effects cross zero (+8.7%) even though cool-season dry-interval weakening (-12.6%) and annual clustering (+0.048) are precise—consistent with percolation transit lags > 3 d through thicker unsaturated zones. Similarly, raw annual head changes (dGWL) remain inconclusive even after filtering |dGWL| > 15 m because net head integrates groundwater pumping and regional drainage alongside recharge.",
            ),
        ],
    )

    # ── SECTION 7: INTEGRATED CONCEPTUAL MODEL & IMPLICATIONS ───────────────
    _add_heading_1(doc, "7. Integrated Hydrological Synthesis, Implications, and Next Steps")
    _add_bullet(
        doc,
        "A Single Threshold Mechanism Unifies All Three Expectations: ",
        "Groundwater recharge requires infiltrating water to satisfy root-zone soil-moisture deficit before deep drainage can begin. Wet antecedent topsoil (Expectation 1: +35% to +213%) pre-satisfies that deficit and increases unsaturated hydraulic conductivity; longer dry spells (Expectation 2: -8% to -31%, 65–68% mediated by SMAP) rebuild the deficit via evapotranspiration; and over a full water year (Expectation 3), clustering concentrated storms into bursts allows successive events to clear the deficit in water-limited arid/semi-arid basins (+0.031 to +0.048), whereas in already-wet humid basins clustering overshoots infiltration capacity into surface runoff (-0.031).",
    )
    _add_bullet(
        doc,
        "Implications Under Climate Intensification (Heavier Storms + Longer Dry Spells): ",
        "Projected hydrological intensification—fewer wet days, heavier individual storms, and longer dry intervals—will affect aquifers asymmetrically by climate zone. In dry sub-humid and semi-arid regions, longer high-PET dry spells will sharply erode storm-scale recharge (-27% to -31%) UNLESS heavy rainfall arrives in temporally clustered synoptic bursts capable of priming the vadose zone. In humid regions, increased storm clustering may yield diminishing recharge returns per unit rainfall due to runoff losses, making cool-season precipitation share and total annual volume the primary guardians of recharge.",
    )
    _add_bullet(
        doc,
        "Operational Value of Satellite Soil Moisture: ",
        "Pre-storm SMAP improves out-of-region recharge prediction across unseen HUC-2 basins (9/14 folds improved on both occurrence AUC and magnitude within-R²) and adds substantial explanatory power (+160.8 ΔLogLik) beyond 14-day rainfall proxies—supporting assimilation of L-band surface and L4 root-zone soil moisture into operational groundwater recharge forecasting.",
    )
    _add_bullet(
        doc,
        "Priority Next Steps: ",
        "1) Stratify Stage 2 and Stage 4B by water-table depth (shallow < 5 m vs. deep > 15 m) and test multi-week distributed-lag models for deep arid vadose zones; 2) incorporate the optional GROW international well archive to test cross-continental transferability; and 3) decompose seasonal (cool- vs. warm-season) burstiness in Stage 4C to quantify winter frontal clustering versus summer convective storms.",
    )

    out_docx = out / filename
    doc.save(str(out_docx))
    print(f"[build_docx_report] Saved Version 2 Word report: {out_docx} ({out_docx.stat().st_size / 1e6:.2f} MB)")
    return out_docx


if __name__ == "__main__":
    build_report(AnalysisConfig())
