"""Build publication-ready Word (.docx) Version 3 analysis report with post-audit Expectation 3 results, signal credibility diagnostics, new figures, and updated inferences.

Preserves Version 1 (Rainfall_Recharge_Analysis_Report.docx) and Version 2 (Rainfall_Recharge_Analysis_Report_v2.docx) completely untouched.
"""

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
RED_TEXT = RGBColor(0x99, 0x1B, 0x1B)


def _set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top: int = 66, bottom: int = 66, left: int = 92, right: int = 92) -> None:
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
    cell.width = Inches(6.90)
    _set_cell_shading(cell, fill_hex)
    _set_cell_margins(cell, top=95, bottom=95, left=145, right=130)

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
        rl.font.size = Pt(9.2)
        rl.font.bold = True
        rl.font.color.rgb = BODY_DARK
        rb = p.add_run(body)
        rb.font.name = "Calibri"
        rb.font.size = Pt(9.2)
        rb.font.color.rgb = BODY_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def _add_inference_box(doc: Document, title: str, items: Sequence[tuple[str, str]]) -> None:
    _add_callout_box(
        doc,
        title,
        items,
        fill_hex="EEF7F1",
        accent_hex="145A32",
        title_rgb=GREEN_TEXT,
    )


def _add_warning_box(doc: Document, title: str, items: Sequence[tuple[str, str]]) -> None:
    _add_callout_box(
        doc,
        title,
        items,
        fill_hex="FDF2F2",
        accent_hex="991B1B",
        title_rgb=RED_TEXT,
    )


def _add_styled_table(
    doc: Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    right_align_cols: set[int] | None = None,
    font_size: float = 8.0,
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
        _set_cell_margins(c, top=66, bottom=66, left=70, right=70)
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
            _set_cell_margins(c, top=48, bottom=48, left=70, right=70)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
            sval = str(val)
            r = p.add_run(sval)
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            low = sval.lower()
            if "unreliable" in low or "fails" in low:
                r.font.color.rgb = RED_TEXT
                r.font.bold = True
            elif "precise" in low or "passed" in low or "confirmed" in low or "positive" in low:
                r.font.color.rgb = GREEN_TEXT
                r.font.bold = True
            elif "inconclusive" in low or "mediated" in low or "caution" in low or "mixed" in low:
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
    width_in: float = 6.35,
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


def _lookup(df: pd.DataFrame, **filters) -> pd.Series:
    m = pd.Series(True, index=df.index)
    for k, v in filters.items():
        m &= df[k] == v
    sub = df[m]
    if len(sub) != 1:
        raise KeyError(f"Expected 1 row for {filters}, found {len(sub)}")
    return sub.iloc[0]


def _plot_v3_stage4c_signal_credibility(s4c_aud: pd.DataFrame, s3_stat: dict, out_path: Path) -> Path:
    """Create Version 3 Figure 11: Stage 4C signal credibility & contamination diagnostic across 7 strata."""
    order = [
        ("all_non485", "All Non-485\n(904 w, 19 HUC2)"),
        ("humid_non485", "Humid Non-485\n(626 w, 15 HUC2)"),
        ("all_clean_non485", "All Clean Unflagged\n(140 w, 15 HUC2)"),
        ("semi_arid_non485", "Semi-Arid\n(93 w, 9 HUC2)"),
        ("nonhumid_no_pump_conf", "Non-Humid (No Pump/Conf)\n(128 w, 9 HUC2)"),
        ("nonhumid_non485", "All Non-Humid\n(278 w, 9 HUC2)"),
        ("arid_hyper_non485", "Arid & Hyper-Arid*\n(166 w, 5 HUC2, 72% H13)"),
    ]
    aud_map = s4c_aud.set_index("aridity_stratum")

    labels = [lbl for _, lbl in order]
    r2_vals = [float(aud_map.loc[k, "base_within_r2"]) for k, _ in order]
    beta_vals = [float(aud_map.loc[k, "beta_logP_elasticity"]) for k, _ in order]
    t_vals = [float(aud_map.loc[k, "t_logP"]) for k, _ in order]
    rf_pct = [100.0 * float(aud_map.loc[k, "median_rain_free_rpsy_share"]) for k, _ in order]
    pump_pct = [float(aud_map.loc[k, "pct_pumping_flagged"]) for k, _ in order]
    reliable = [bool(aud_map.loc[k, "huc2_ci_reliable"]) for k, _ in order]

    y = np.arange(len(order))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.8), sharey=True)

    bar_colors = ["#1B365D" if rel else "#B91C1C" for rel in reliable]
    ax1.barh(y, r2_vals, height=0.58, color=bar_colors, alpha=0.88, edgecolor="#1F2937", linewidth=0.6)
    ax1.axvline(0.05, color="#B91C1C", linestyle="--", linewidth=1.0, alpha=0.7, label="Low-signal threshold (R² = 0.05)")
    for yi, (r2v, bv, tv, rel) in enumerate(zip(r2_vals, beta_vals, t_vals, reliable)):
        sig_str = f"β_logP = {bv:+.2f} (t = {tv:.1f})" if abs(tv) >= 2.0 else f"β_logP = {bv:+.2f} (t = {tv:.1f}, NS!)"
        txt_col = "#991B1B" if not rel else "#111827"
        ax1.text(
            r2v + 0.009,
            yi,
            f"R²={r2v:.3f} | {sig_str}",
            va="center",
            ha="left",
            fontsize=8.2,
            fontweight="bold" if not rel else "normal",
            color=txt_col,
        )
    ax1.set_xlim(0.0, 0.64)
    ax1.set_xlabel("Base Rainfall Model Within-Well R²  (log P + Cool Share + PET + Lag1 log P)", fontsize=8.8)
    ax1.set_title("A. Rainfall Signal Strength (T ≥ 4 WYs/well)", fontsize=10.0, fontweight="bold", color="#1B365D")
    ax1.grid(axis="x", alpha=0.25)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), frameon=True, facecolor="white", framealpha=0.95, fontsize=8.0)

    h_bar = 0.34
    ax2.barh(
        y - h_bar / 2,
        rf_pct,
        height=h_bar,
        color="#D97706",
        alpha=0.88,
        edgecolor="#1F2937",
        linewidth=0.5,
        label="Median Rain-Free RpSy Share (>3 d after ≥0.5 mm rain)",
    )
    ax2.barh(
        y + h_bar / 2,
        pump_pct,
        height=h_bar,
        color="#64748B",
        alpha=0.85,
        edgecolor="#1F2937",
        linewidth=0.5,
        label="% Water Years Flagged for Pumping / Irrigation / Urban",
    )
    mal_rf = 100.0 * float(s3_stat["median_rain_free_rpsy_share_humid"])
    ax2.axvline(
        mal_rf,
        color="#145A32",
        linestyle=":",
        linewidth=1.3,
        label=f"Malakar 485 Humid Benchmark ({mal_rf:.1f}% rain-free)",
    )
    for yi, (rfv, pv) in enumerate(zip(rf_pct, pump_pct)):
        ax2.text(rfv + 1.0, yi - h_bar / 2, f"{rfv:.1f}%", va="center", ha="left", fontsize=7.9, color="#78350F")
        ax2.text(pv + 1.0, yi + h_bar / 2, f"{pv:.1f}%", va="center", ha="left", fontsize=7.9, color="#334155")
    ax2.set_xlim(0.0, 74.0)
    ax2.set_xlabel("Percentage of Water-Year RpSy or Sample (%)", fontsize=8.8)
    ax2.set_title("B. Non-Rainfall RpSy Variance & Pumping Contamination", fontsize=10.0, fontweight="bold", color="#1B365D")
    ax2.grid(axis="x", alpha=0.25)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.19), ncol=1, frameon=True, facecolor="white", framealpha=0.95, fontsize=7.8)

    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=8.4)
    ax1.invert_yaxis()

    for ax in (ax1, ax2):
        ax.axhspan(5.5, 6.5, color="#FEE2E2", alpha=0.45, zorder=0)

    fig.suptitle(
        "Stage 4C Signal Credibility Audit: Why Unscreened Arid/Hyper-Arid USGS Daily WTF Cannot Test Annual Timing\n"
        "*Arid & Hyper-Arid fails credibility: base R² = 0.007, β_logP = +0.024 (NS), 62.6% rain-free RpSy, 51.5% pumping-flagged, 71.7% in HUC-2 13",
        fontsize=9.9,
        fontweight="bold",
        color="#1B365D",
        y=0.97,
    )
    plt.tight_layout(rect=[0, 0.06, 1, 0.91])
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _plot_v3_stage4c_exp3_pure_within_and_did(
    s3_eff: pd.DataFrame,
    s3_did: pd.DataFrame,
    s4_ann: pd.DataFrame,
    s4c_did: pd.DataFrame,
    out_path: Path,
) -> Path:
    """Create Version 3 Figure 12: 3-panel post-audit Expectation 3 forest plot across Malakar 485 & 7 Stage 4C strata."""
    rows_meta = [
        ("malakar485", "Malakar 485 Benchmark\n(485 w, 6,128 WYs)", True),
        ("all_non485", "Non-485 All\n(904 w, 12,774 WYs)", True),
        ("humid_non485", "Non-485 Humid\n(626 w, 9,895 WYs)", True),
        ("all_clean_non485", "Non-485 Clean Unflagged\n(140 w, 1,662 WYs)", True),
        ("semi_arid_non485", "Non-485 Semi-Arid\n(93 w, 1,136 WYs)", True),
        ("nonhumid_no_pump_conf", "Non-Humid (No Pump/Conf)\n(128 w, 1,374 WYs)", True),
        ("nonhumid_non485", "Non-485 All Non-Humid\n(278 w, 2,879 WYs)", True),
        ("arid_hyper_non485", "Arid & Hyper-Arid*\n(166 w, R²=0.007, Unrel.)", False),
    ]

    def _get_ols(key: str, spec_mal: str, spec_4c: str, eff_name: str):
        if key == "malakar485":
            r = _lookup(s3_eff, spec_name=spec_mal, effect_name=eff_name)
        else:
            r = _lookup(s4_ann, spec_name=f"{key}__{spec_4c}", effect_name=eff_name)
        return float(r["estimate"]), float(r["ci95_low"]), float(r["ci95_high"]), (not bool(r["inconclusive"]))

    def _get_did(key: str, spec_suf: str):
        if key == "malakar485":
            r = _lookup(s3_did, spec_name=f"malakar485__{spec_suf}")
        else:
            r = _lookup(s4c_did, spec_name=f"{key}__{spec_suf}")
        return float(r["did_clust_minus_isol"]), float(r["ci95_low"]), float(r["ci95_high"]), (not bool(r["inconclusive"]))

    y = np.arange(len(rows_meta))
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.5), sharey=True)

    ax = axes[0]
    ax.axvline(0.0, color="#111827", linestyle="--", linewidth=1.0, zorder=1)
    for yi, (k, _, rel) in enumerate(rows_meta):
        est, lo, hi, prec = _get_ols(k, "primary_gini_dry05", "gini_x_dry05", "conc_diff_clustered_minus_isolated")
        col = "#1B365D" if rel else "#991B1B"
        ax.errorbar(
            est,
            yi - 0.14,
            xerr=[[max(0.0, est - lo)], [max(0.0, hi - est)]],
            fmt="o",
            color=col,
            markerfacecolor=col if prec else "#FFFFFF",
            markersize=6.2,
            markeredgewidth=1.4,
            capsize=2.8,
            linewidth=1.3,
            label="Pure Within FE OLS (+Quads)" if yi == 0 else None,
            zorder=3,
        )
        de, dlo, dhi, dprec = _get_did(k, "gini_x_dry05")
        dcol = "#64748B" if rel else "#DC2626"
        ax.errorbar(
            de,
            yi + 0.16,
            xerr=[[max(0.0, de - dlo)], [max(0.0, dhi - de)]],
            fmt="^",
            color=dcol,
            markerfacecolor=dcol if dprec else "#FFFFFF",
            markersize=5.8,
            markeredgewidth=1.3,
            capsize=2.5,
            linewidth=1.1,
            linestyle="none",
            label="Model-Free 2×2 DiD" if yi == 0 else None,
            zorder=3,
        )
    ax.set_title("A. Original Gini × Mean Dry Interval\n(Clustered − Isolated: 8/8 Null!)", fontsize=9.4, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Δ Conc. Effect (rel. annual RpSy)", fontsize=8.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=1, frameon=True, facecolor="white", framealpha=0.95, fontsize=7.8)

    ax = axes[1]
    ax.axvline(0.0, color="#111827", linestyle="--", linewidth=1.0, zorder=1)
    for yi, (k, _, rel) in enumerate(rows_meta):
        e1, lo1, hi1, p1 = _get_ols(k, "sdii_x_clust7d", "sdii_x_clust7d", "spacing_1sd_at_mean_conc")
        c1 = "#145A32" if rel else "#991B1B"
        ax.errorbar(
            e1,
            yi - 0.14,
            xerr=[[max(0.0, e1 - lo1)], [max(0.0, hi1 - e1)]],
            fmt="s",
            color=c1,
            markerfacecolor=c1 if p1 else "#FFFFFF",
            markersize=6.0,
            markeredgewidth=1.4,
            capsize=2.8,
            linewidth=1.3,
            label="In SDII × Clust7d Model" if yi == 0 else None,
            zorder=3,
        )
        e2, lo2, hi2, p2 = _get_ols(k, "gini_wet_x_clust7d", "gini_wet_x_clust7d", "spacing_1sd_at_mean_conc")
        c2 = "#0D9488" if rel else "#DC2626"
        ax.errorbar(
            e2,
            yi + 0.16,
            xerr=[[max(0.0, e2 - lo2)], [max(0.0, hi2 - e2)]],
            fmt="D",
            color=c2,
            markerfacecolor=c2 if p2 else "#FFFFFF",
            markersize=5.4,
            markeredgewidth=1.3,
            capsize=2.5,
            linewidth=1.1,
            label="In Wet-Gini × Clust7d Model" if yi == 0 else None,
            zorder=3,
        )
    ax.set_title("B. Direct 7-Day Clustering Main Effect\n(+1 Within-SD clust_rain_7d: Positive!)", fontsize=9.4, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Main Effect on rel. annual RpSy", fontsize=8.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=1, frameon=True, facecolor="white", framealpha=0.95, fontsize=7.8)

    ax = axes[2]
    ax.axvline(0.0, color="#111827", linestyle="--", linewidth=1.0, zorder=1)
    for yi, (k, _, rel) in enumerate(rows_meta):
        est, lo, hi, prec = _get_ols(k, "sdii_x_clust7d", "sdii_x_clust7d", "conc_diff_clustered_minus_isolated")
        col = "#D95F02" if rel else "#991B1B"
        ax.errorbar(
            est,
            yi - 0.14,
            xerr=[[max(0.0, est - lo)], [max(0.0, hi - est)]],
            fmt="o",
            color=col,
            markerfacecolor=col if prec else "#FFFFFF",
            markersize=6.2,
            markeredgewidth=1.4,
            capsize=2.8,
            linewidth=1.3,
            label="Pure Within FE OLS (+Quads)" if yi == 0 else None,
            zorder=3,
        )
        de, dlo, dhi, dprec = _get_did(k, "sdii_x_clust7d")
        dcol = "#7C3AED" if rel else "#DC2626"
        ax.errorbar(
            de,
            yi + 0.16,
            xerr=[[max(0.0, de - dlo)], [max(0.0, dhi - de)]],
            fmt="^",
            color=dcol,
            markerfacecolor=dcol if dprec else "#FFFFFF",
            markersize=5.8,
            markeredgewidth=1.3,
            capsize=2.5,
            linewidth=1.1,
            label="Model-Free 2×2 DiD" if yi == 0 else None,
            zorder=3,
        )
    ax.set_title("C. Intensity (SDII) × 7-Day Clustering\n(Clustered − Isolated: OLS + 2×2 DiD)", fontsize=9.4, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Δ Intensity Effect (rel. annual RpSy)", fontsize=8.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=1, frameon=True, facecolor="white", framealpha=0.95, fontsize=7.8)

    for ax in axes:
        ax.axhline(0.5, color="#94A3B8", linestyle="-", linewidth=0.9, alpha=0.8)
        ax.axhspan(6.5, 7.5, color="#FEE2E2", alpha=0.45, zorder=0)
        ax.xaxis.set_major_locator(plt.MaxNLocator(5))
        ax.grid(axis="x", alpha=0.25)
        ax.grid(axis="y", alpha=0.15)

    axes[0].set_yticks(y)
    axes[0].set_yticklabels([lbl for _, lbl, _ in rows_meta], fontsize=8.3)
    axes[0].invert_yaxis()

    fig.suptitle(
        "Version 3 Post-Audit Expectation 3 Synthesis (Pure Within-Well FE + Quadratics + Exogenous Lag1 log P & Model-Free 2×2 DiD)\n"
        "Filled markers = 95% HUC-2 CI excludes zero (Precise); Open markers = crosses zero (Inconclusive); Red tint = fails signal credibility",
        fontsize=10.0,
        fontweight="bold",
        color="#1B365D",
        y=0.975,
    )
    plt.tight_layout(rect=[0, 0.08, 1, 0.91])
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def build_report_v3(
    cfg: AnalysisConfig,
    filename: str = "Rainfall_Recharge_Analysis_Report_v3.docx",
) -> Path:
    """Assemble and save the complete Version 3 .docx report with post-audit Exp 3 results and inferences."""
    out = cfg.out_dir
    fig = cfg.fig_dir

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
    s3_did = pd.read_csv(out / "stage3_nonparametric_did.csv")

    s4 = json.loads((out / "stage4_summary.json").read_text(encoding="utf-8"))
    s4_cv = pd.read_csv(out / "stage4_spatial_cv_results.csv")
    s4_ext = pd.read_csv(out / "stage4_non485_stage2_effects.csv")
    s4c_aud = pd.read_csv(out / "stage4c_signal_audit.csv")
    s4_ann = pd.read_csv(out / "stage4_non485_stage3_annual_effects.csv")
    s4c_did = pd.read_csv(out / "stage4c_nonparametric_did.csv")
    s4_gwl = pd.read_csv(out / "stage4_gwl_fallback_effects.csv")
    s4_non485_w = pd.read_parquet(out / "stage4_non485_well_summary.parquet")

    fig11_path = _plot_v3_stage4c_signal_credibility(
        s4c_aud, s3_stat, fig / "fig_v3_stage4c_signal_credibility.png"
    )
    fig12_path = _plot_v3_stage4c_exp3_pure_within_and_did(
        s3_eff, s3_did, s4_ann, s4c_did, fig / "fig_v3_stage4c_exp3_pure_within_and_did.png"
    )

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
    s3_sdii = s3_eff[s3_eff["spec_name"] == "sdii_x_clust7d"].set_index("effect_name")
    s3_bwrap = s3_eff[s3_eff["spec_name"] == "gini_x_burst05_wrapped"].set_index("effect_name")
    s3_t8 = s3_eff[s3_eff["spec_name"] == "long_T8_lag_rpsy"].set_index("effect_name")

    aud_map = s4c_aud.set_index("aridity_stratum")
    s4c_arid_gd = _lookup(s4_ann, spec_name="arid_hyper_non485__gini_x_dry05", effect_name="conc_diff_clustered_minus_isolated")
    s4c_all_cl = _lookup(s4_ann, spec_name="all_non485__gini_wet_x_clust7d", effect_name="spacing_1sd_at_mean_conc")
    s4c_hum_cl = _lookup(s4_ann, spec_name="humid_non485__gini_wet_x_clust7d", effect_name="spacing_1sd_at_mean_conc")
    s4c_sa_cl = _lookup(s4_ann, spec_name="semi_arid_non485__gini_wet_x_clust7d", effect_name="spacing_1sd_at_mean_conc")
    s4c_clean_cl = _lookup(s4_ann, spec_name="all_clean_non485__sdii_x_clust7d", effect_name="spacing_1sd_at_mean_conc")
    s4c_nhnp_cl = _lookup(s4_ann, spec_name="nonhumid_no_pump_conf__sdii_x_clust7d", effect_name="spacing_1sd_at_mean_conc")

    s4c_all_sdii = _lookup(s4_ann, spec_name="all_non485__sdii_x_clust7d", effect_name="conc_diff_clustered_minus_isolated")
    s4c_hum_sdii = _lookup(s4_ann, spec_name="humid_non485__sdii_x_clust7d", effect_name="conc_diff_clustered_minus_isolated")

    did_all_sdii = _lookup(s4c_did, spec_name="all_non485__sdii_x_clust7d")
    did_hum_sdii = _lookup(s4c_did, spec_name="humid_non485__sdii_x_clust7d")
    did_sa_sdii = _lookup(s4c_did, spec_name="semi_arid_non485__sdii_x_clust7d")
    did_arid_gd = _lookup(s4c_did, spec_name="arid_hyper_non485__gini_x_dry05")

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
        setattr(sec, m_attr, Inches(0.78))
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    normal.font.color.rgb = BODY_DARK

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("Version 3 Report — Storm Size, Storm Spacing, and Soil Moisture Controls on Aquifer Recharge")
    rh.font.size = Pt(8.5)
    rh.font.italic = True
    rh.font.color.rgb = MUTED

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _add_page_number_fields(ftr)

    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_after = Pt(2)
    rk = p_kicker.add_run("TECHNICAL ANALYSIS REPORT — VERSION 3  |  FULL POST-AUDIT RESULTS (STAGES 1–4C + EXP. 3 ECONOMETRIC AUDIT)")
    rk.font.size = Pt(8.8)
    rk.font.bold = True
    rk.font.color.rgb = SLATE

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run("Storm Size, Storm Spacing, and Soil Moisture as Controls on Aquifer Recharge (Version 3)")
    rt.font.size = Pt(17.0)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(10)
    rs = p_sub.add_run(
        f"Supersedes Version 2 after 6-point Expectation 3 econometric & signal-credibility audit  |  Date: {dt.date.today().isoformat()}  |  "
        f"Version 1 & Version 2 archived intact  |  CONUS Wells Audited: 6,912"
    )
    rs.font.size = Pt(9.2)
    rs.font.color.rgb = MUTED

    _add_heading_1(doc, "1. Executive Summary & Post-Audit Scientific Verdicts")
    _add_body(
        doc,
        "This Version 3 report documents the complete, rigorously audited empirical analysis of how storm size, pre-storm soil moisture (SMAP), and inter-storm spacing govern episodic and annual groundwater recharge across the conterminous United States (CONUS). Both earlier report versions remain preserved untouched on disk (Version 1: Rainfall_Recharge_Analysis_Report.docx; Version 2: Rainfall_Recharge_Analysis_Report_v2.docx). While Version 2 resolved seven storm-scale and collinearity bugs (fixing Expectation 2's sign inversion), a subsequent deep forensic audit of Expectation 3 uncovered six additional econometric and data-credibility traps in Stage 3 and Stage 4C—proving that Version 2's apparent 'arid +0.048 / humid −0.031 regime flip' on all-day Gini × Dry Interval was a methodological artifact driven by between-well interaction contamination, short-T Nickell dynamic-panel bias, omitted quadratic curvature, and unscreened desert pumping noise (base R² = 0.007, 62.6% rain-free RpSy, 71.7% in one HUC-2). Fixing all six issues reveals a much cleaner, honest, and physically coherent scientific picture.",
    )

    _add_callout_box(
        doc,
        "Version 3 Verdicts Against the Three Research Expectations (Fully Audited)",
        [
            (
                "Expectation 1 (Wet Antecedent Soil Amplifies Storm Recharge) — Robustly Confirmed Across Climates: ",
                f"Across {sva['n_storms_matched']:,} complete SMAP-matched storms in 342 Malakar wells (W = {sva['response_window_days']} d), raising pre-storm SMAP from P20 to P80 lifts expected storm recharge by {s2b.loc['sm_wet80_vs_dry20_pct_ey', 'estimate']:+.1f}% (95% CI [{s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_low']:+.1f}%, {s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_high']:+.1f}%]; ΔP = {100*s2b.loc['sm_wet80_vs_dry20_dprob', 'estimate']:+.1f} pp) and holds strictly positive in {n_exp1_pos}/{len(s2_spec_names)} sensitivity specs—peaking in SMAP L4 root-zone (+54.1%) and clean unflagged wells (+56.7%). Independent USGS replication (803 wells, 152,878 storms) confirms {ext_all_sm_pct['estimate']:+.1f}% overall, +48.0% in humid, {ext_dsh_sm_pct['estimate']:+.1f}% in dry sub-humid, and {ext_sa_sm_pct['estimate']:+.1f}% in semi-arid basins.",
            ),
            (
                "Expectation 2 (Longer Dry Intervals Weaken Recharge) — Robustly Confirmed & ~65–68% Mediated by SMAP: ",
                f"In Model 2A (Total Dry Effect, without SMAP or collinear 14-day rain), lengthening antecedent dry spacing ({dry_hi_p} d vs. {dry_lo_p} d) weakens recharge by {s2a.loc['dry_p90_vs_p10_pct_ey', 'estimate']:+.1f}% ([{s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_low']:+.1f}%, {s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_high']:+.1f}%]; {n_exp2_neg}/{len(s2_spec_names)} specs strictly negative) in Malakar and {ext_all_dry_pct['estimate']:+.1f}% ([{ext_all_dry_pct['ci95_low']:+.1f}%, {ext_all_dry_pct['ci95_high']:+.1f}%]) across 803 independent USGS wells—reaching {ext_dsh_hipet_pct['estimate']:+.1f}% (High-PET) and −31.6% (Low-PET) in dry sub-humid basins. Conditioning on pre-storm SMAP (Model 2B) removes {smed['pct_dry_effect_mediated_by_smap']:.1f}% (Malakar) and {ext_all_med_pct:.1f}% (non-Malakar) of the penalty.",
            ),
            (
                "Expectation 3 (Annual Concentration × Temporal Clustering) — Nuanced Verdict After Six Forensic Fixes: ",
                f"(a) Original Order-Blind Gini × Mean Dry Interval is INCONCLUSIVE in Malakar 485 ({s3_prim.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f} [{s3_prim.loc['conc_diff_clustered_minus_isolated', 'ci95_low']:+.4f}, {s3_prim.loc['conc_diff_clustered_minus_isolated', 'ci95_high']:+.4f}]) AND in ALL 7/7 Stage 4C strata (arid/hyper-arid collapses to {s4c_arid_gd['estimate']:+.4f} OLS / {did_arid_gd['did_clust_minus_isol']:+.4f} 2×2 DiD; Version 2's arid +0.048 was a bias artifact). "
                f"(b) Separating storm intensity from dry-day count and measuring continuous Oct-1-crossing 7-day storm clustering (clust_rain_7d) uncovers a CONSISTENT POSITIVE DIRECT CLUSTERING BOOST (+1 within-well SD: Malakar {s3_sdii.loc['spacing_1sd_at_mean_conc', 'estimate']:+.3f}; All Non-485 {s4c_all_cl['estimate']:+.3f}; Humid {s4c_hum_cl['estimate']:+.3f}; Semi-Arid {s4c_sa_cl['estimate']:+.3f}; Unpumped Non-Humid {s4c_nhnp_cl['estimate']:+.3f}; Clean Wells {s4c_clean_cl['estimate']:+.3f}) AND a MODEST POSITIVE INTENSITY × CLUSTERING SYNERGY in rainfall-responsive basins (SDII × Clust7d: All Non-485 {s4c_all_sdii['estimate']:+.3f} OLS / {did_all_sdii['did_clust_minus_isol']:+.3f} 2×2 DiD; Humid {s4c_hum_sdii['estimate']:+.3f} OLS / {did_hum_sdii['did_clust_minus_isol']:+.3f} DiD; Semi-Arid {did_sa_sdii['did_clust_minus_isol']:+.3f} DiD). "
                f"(c) Unscreened desert USGS daily WTF records (arid/hyper-arid) fail credibility screening (base R² = {aud_map.loc['arid_hyper_non485', 'base_within_r2']:.3f}, β_logP = {aud_map.loc['arid_hyper_non485', 'beta_logP_elasticity']:+.3f} NS, {100*aud_map.loc['arid_hyper_non485', 'median_rain_free_rpsy_share']:.1f}% rain-free RpSy) and cannot reliably test annual timing hypotheses.",
            ),
        ],
    )

    exec_rows = [
        [
            "Exp. 1: Wet (P80) vs Dry (P20) SM",
            f"Stage 2B Malakar (342 w, {sva['n_storms_matched']:,} storms)",
            f"{s2b.loc['sm_wet80_vs_dry20_pct_ey', 'estimate']:+.1f}%",
            f"[{s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_low']:+.1f}%, {s2b.loc['sm_wet80_vs_dry20_pct_ey', 'ci95_high']:+.1f}%]",
            f"Confirmed ({n_exp1_pos}/{len(s2_spec_names)} specs > 0)",
        ],
        [
            "Exp. 1: USGS Extension (All / DSH / SA)",
            "Stage 4B Non-485 (803 w, 152,878 storms)",
            f"{ext_all_sm_pct['estimate']:+.1f}%",
            f"[{ext_all_sm_pct['ci95_low']:+.1f}%, {ext_all_sm_pct['ci95_high']:+.1f}%]",
            "Confirmed (+212.7% DSH; +61.0% SA)",
        ],
        [
            f"Exp. 2: Total Dry ({dry_hi_p} d vs {dry_lo_p} d, No SM)",
            "Stage 2A Malakar (Primary Total)",
            f"{s2a.loc['dry_p90_vs_p10_pct_ey', 'estimate']:+.1f}%",
            f"[{s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_low']:+.1f}%, {s2a.loc['dry_p90_vs_p10_pct_ey', 'ci95_high']:+.1f}%]",
            f"Confirmed ({n_exp2_neg}/{len(s2_spec_names)} < 0; {smed['pct_dry_effect_mediated_by_smap']:.0f}% SM-med.)",
        ],
        [
            "Exp. 2: USGS Total Dry (All / DSH Hi-PET)",
            "Stage 4B Non-485 (Model 2A Total)",
            f"{ext_all_dry_pct['estimate']:+.1f}%",
            f"[{ext_all_dry_pct['ci95_low']:+.1f}%, {ext_all_dry_pct['ci95_high']:+.1f}%]",
            f"Confirmed ({ext_all_med_pct:.0f}% SM-med.; {ext_dsh_hipet_pct['estimate']:+.1f}% DSH)",
        ],
        [
            "Exp. 3a: Original Gini × Dry05 (Pure Within)",
            "Stage 3 (485 w) & 4C (904 w, 7 strata)",
            f"{s3_prim.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f}",
            f"[{s3_prim.loc['conc_diff_clustered_minus_isolated', 'ci95_low']:+.4f}, {s3_prim.loc['conc_diff_clustered_minus_isolated', 'ci95_high']:+.4f}]",
            "Inconclusive (0/7 Stage 4C strata precise)",
        ],
        [
            "Exp. 3b: Direct 7-Day Clustering (clust_rain_7d)",
            "Stage 3 (485 w) / 4C Humid / Semi-Arid / Clean",
            f"{s4c_all_cl['estimate']:+.4f}",
            f"[{s4c_all_cl['ci95_low']:+.4f}, {s4c_all_cl['ci95_high']:+.4f}]",
            f"Positive (Mal +{s3_sdii.loc['spacing_1sd_at_mean_conc','estimate']:.3f}; SA +{s4c_sa_cl['estimate']:.3f}; Cln +{s4c_clean_cl['estimate']:.3f})",
        ],
        [
            "Exp. 3c: SDII × Clust7d Synergy (OLS / DiD)",
            "Stage 4C Non-485 All (904 w) / Humid / SA DiD",
            f"{s4c_all_sdii['estimate']:+.4f}",
            f"[{s4c_all_sdii['ci95_low']:+.4f}, {s4c_all_sdii['ci95_high']:+.4f}]",
            f"Positive (DiD +{did_all_sdii['did_clust_minus_isol']:.3f}; SA DiD +{did_sa_sdii['did_clust_minus_isol']:.3f})",
        ],
        [
            "Exp. 3d: Arid/Hyper-Arid USGS Daily WTF",
            "Stage 4C Audit (166 w, 5 HUC-2s, 72% H13)",
            f"{s4c_arid_gd['estimate']:+.4f}",
            f"[{s4c_arid_gd['ci95_low']:+.4f}, {s4c_arid_gd['ci95_high']:+.4f}]",
            f"Unreliable (R²={aud_map.loc['arid_hyper_non485','base_within_r2']:.3f}; 62.6% rain-free)",
        ],
        [
            "Annual Precipitation Elasticity (log P → rel RpSy)",
            "Stage 3 Linear log P (485 w, 6,128 WYs)",
            f"{s3_lin.loc['log_ppt_elasticity', 'estimate']:+.3f}",
            f"[{s3_lin.loc['log_ppt_elasticity', 'ci95_low']:+.3f}, {s3_lin.loc['log_ppt_elasticity', 'ci95_high']:+.3f}]",
            "Precise (well-t = +28.3; main driver)",
        ],
    ]
    _add_styled_table(
        doc,
        ["Test / Research Expectation", "Sample & Scope", "Estimate", "95% HUC-2 CI", "Post-Audit Inference"],
        exec_rows,
        [1.82, 1.56, 0.68, 1.24, 1.60],
        right_align_cols={2},
        font_size=7.7,
    )

    _add_heading_1(doc, "2. Datasets, Anti-Leakage Safeguards, and V1 → V2 → V3 Audit Lineage")
    _add_body(
        doc,
        f"All 13 CONUS NetCDF datasets in H:\\MSU_GWR\\data\\plan_scope_nc\\ passed bit-for-bit verification prior to analysis (no GROW international archive is present locally, and Rscript is absent locally so the published Malakar MRC/WTF workflow was ported to Python and validated to median daily r = 0.9966 for Stages 4B–4C). Raw 4D 800 m PRISM precipitation (11.6 GB uncompressed) streams once in 64-well HDF5-chunk-aligned batches into a 288.6 MB cache of 4 km cell averages (5×5 mean) and 800 m well-pixel rainfall. Peak process memory remained {s3_stat['peak_rss_mb']:.1f} MiB in Stage 3 and {s4['peak_rss_mb']:.1f} MiB across all 6,912 CONUS wells in Stage 4.",
    )

    ds_rows = [
        ["wells.nc", "6,912 wells (485 Malakar + 6,427 USGS)", "HUC-2 basin IDs (19 CONUS basins), elevation, aquifer type, van Genuchten params"],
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
        [2.05, 1.85, 3.00],
        font_size=7.8,
    )

    _add_callout_box(
        doc,
        "Runtime Anti-Leakage & Integrity Guardrails (10/10 Automated Unit Tests Passing)",
        [
            (
                "Strict PRISM–SMAP UTC Cutoff: ",
                "Every pre-storm SMAP retrieval must satisfy tb_time_seconds < D_start − 1 (12:00 UTC) within the prior 72 h (assert_strict_prestorm_smap).",
            ),
            (
                "Disjoint Storm Attribution & Strictly In-Support Contrasts: ",
                "Overlapping [D_start, D_end + W] windows merge iteratively so every day of RpSy maps to at most one storm (assert_disjoint_storm_windows). Counterfactual spline contrasts are asserted inside empirical [min, max] support via assert_in_support_contrast.",
            ),
            (
                "Pure Within-Well Identification & Zero Outcome-Based Selection: ",
                "Unit test 10 verifies on synthetic data with +0.50 between-well slope heterogeneity and zero true within-well interaction that the Giesselmann–Schmidt-Catran estimator recovers the true zero interaction (< 0.05 error), wrapped burstiness distinguishes regular vs. clustered rainfall, and clust_rain_7d crosses Oct 1 seamlessly. Stage 4C credibility metrics (β_logP, R², rain-free share) are reported strictly as diagnostics—never used to cherry-pick wells.",
            ),
            (
                "Stage-Specific Exclusions & Spatial CV Isolation: ",
                "Stage 3 forbids soil-moisture predictors as annual timing mediators (assert_no_soil_moisture_in_stage3); Stage 4 leave-one-HUC2-out CV fits knots, scalers, and models solely on training basins (assert_disjoint_spatial_split); and zero wells are silently dropped (assert_no_silent_well_drop).",
            ),
        ],
    )

    _add_heading_2(doc, "2.1 Recap of Version 1 → Version 2 Corrections (Stages 1–2 Storm Architecture)")
    _add_body(
        doc,
        "Version 2 resolved seven core defects from Version 1—none of which required revision in Version 3 for Stages 1, 2, 4A, and 4B: (1) shortening the baseline-subtracted storm window from W = 6 d to W = 3 d to eliminate multi-week storm chaining; (2) replacing a fixed noise cutoff with empirical duration scaling P95(L) ∝ L^0.801; (3) replacing out-of-support hardcoded 14 d vs 2 d dry contrasts with strictly in-support [P10, P90] contrasts; (4) separating Total Dry Effect (Model 2A: no SMAP, no collinear P14) from SMAP-mediated pathways (Model 2B), reversing Version 1's unphysical +5.55 sign into −8.0% Malakar / −14.7% USGS; (5) mean-centering interactions and fixing the RpSyu index bug; (6) introducing burstiness metrics; and (7) launching Stage 4C across independent USGS wells.",
    )

    _add_heading_2(doc, "2.2 Why Version 3 Supersedes Version 2: Six Expectation 3 Forensic Bugs & Corrections")
    _add_body(
        doc,
        "A dedicated forensic review of Expectation 3 (stage3_annual.py and Stage 4C in stage4_transfer.py) revealed six subtle econometric and hydrological bugs that invalidated Version 2's claimed 'arid +0.048 / semi-arid +0.044 confirmation' and masked the genuine 7-day clustering signal:",
    )

    v2v3_rows = [
        [
            "1. Between-Well Interaction Bias (Giesselmann & Schmidt-Catran 2022)",
            "Standard FE OLS on c_it × s_it mixes within-well moderation with cross-well heterogeneity (dry vs. wet wells differ in mean Gini & spacing by >70%). Contrasts evaluated at global [P20, P80] extrapolated outside individual wells' climates.",
            "Decomposed predictors into well means (b_c, b_s) and standardized within-well deviations (dz_c, dz_s); modeled dz_c × dz_s + b_c·dz_s + b_s·dz_c and evaluated contrasts at strictly in-support within-well [P20, P80].",
            "Eliminated spurious between-well slope mixing; v2's humid −0.031 and arid +0.048 collapsed immediately to zero.",
        ],
        [
            "2. Omitted Quadratic Curvature (Ganzach 1997)",
            "Excluded dz_c² and dz_s² even though within-well Gini and dry interval correlate (r = +0.55 to +0.64), causing nonlinear curvature to masquerade as an interaction term.",
            "Added dz_c² and dz_s² to all primary Stage 3 & 4C models (retaining no_quads_gini_dry05 as explicit sensitivity).",
            "Prevents concave/convex diminishing-returns curvature from masquerading as a clustering interaction.",
        ],
        [
            "3. Short-T Nickell (1981) Dynamic-Panel Bias",
            "Included lagged dependent variable lag1_rel_rpsy_annual inside well-FE OLS even when wells had T = 2–4 water years (forcing −1/(T−1) ≈ −0.50 bias and dropping 491 Malakar WYs & 3,097 non-485 WYs).",
            "Replaced lag1_rel_rpsy_annual with exogenous prior-year rainfall lag1_log_ppt_annual (computed from continuous 1981–2026 PRISM; zero WYs lost); enforced T ≥ 4 in Stage 4C; moved lagged-y to long_T8_lag_rpsy (T ≥ 8) sensitivity.",
            "Eliminates Nickell attenuation & dynamic spillover while retaining all 485 Malakar wells (6,128 WYs).",
        ],
        [
            "4. Singletons, 3-Way Aridity Leverage & Empty-Stratum 0.0",
            "Singleton wells (T = 1) were included when computing means/SDs; 3-way log_aridity interaction stayed on inside single-climate strata; empty humid/non-humid strata emitted bogus 0.0 instead of NaN; HUC-2 dominance unchecked.",
            "Drop < min_wy_per_well wells before scaling; auto-disable 3-way log_aridity inside single-aridity strata; omit empty-stratum contrasts cleanly; report n_huc2, max_huc2_share, huc2_ci_reliable, and well-clustered t-stats.",
            "Revealed arid_hyper_non485 has only 5 HUC-2s with 71.7% of wells in HUC-2 13 (Rio Grande)—unreliable cluster bootstrap.",
        ],
        [
            "5. Boundary-Censored & Zero-Inflated Timing Metrics",
            "All-day ppt_gini is dominated by dry-day count (0 mm days); Oct-1 water-year cutoff censored winter dry spells; burstiness dropped cross-year wrap; parametric OLS lacked a model-free check.",
            "Added continuous Oct-1-crossing 7-day storm clustering (clust_rain_7d), wrapped Goh–Barabási burstiness (dry_burstiness_05mm_wrapped), non-zero-inflated wet-day Gini (ppt_gini_wet) & SDII (sdii_mm), plus model-free 2×2 within-well DiD.",
            "Uncovered consistent positive 7-day clustering boost (+0.010 to +0.026) and positive SDII × Clust7d synergy confirmed by 2×2 DiD.",
        ],
        [
            "6. Unscreened Stage 4C Desert WTF Signal-to-Noise Failure",
            "Pooled all valid-MRC non-Malakar USGS wells without inspecting pumping/stream flags or verifying whether annual RpSy even responds to annual rainfall.",
            "Merged Stage 4B pre-registered QC flags into Stage 4C; added stage4c_signal_audit.csv (β_logP, base R², rain-free RpSy share, % pumping) plus pre-registered clean & unpumped non-humid strata.",
            "Proved arid/hyper-arid USGS daily WTF is ~99% non-rainfall variance (base R² = 0.007, β_logP = +0.024 NS, 62.6% rain-free).",
        ],
    ]
    _add_styled_table(
        doc,
        ["Forensic Defect", "Version 2 Flaw", "Version 3 Fix", "Scientific Impact"],
        v2v3_rows,
        [1.22, 1.88, 2.02, 1.78],
        font_size=7.4,
    )

    _add_heading_2(doc, "2.3 Structural Architectural Assumptions Underlying Expectation 3 Testing")
    _add_body(
        doc,
        "Beyond implementation bugs, testing Expectation 3 at the annual water-year scale rests on six explicit structural assumptions. Documenting these assumptions—and how Version 3 tests or bounds each one—guards against over-interpreting annual regression coefficients:",
    )

    assump_rows = [
        [
            "A1. Water-Year Boundary (Oct 1–Sep 30)",
            "Assumes annual recharge integrates within-year precipitation without severe cross-boundary truncation.",
            "Mitigated for timing via continuous multi-year clust_rain_7d & wrapped burstiness, and for moisture carryover via exogenous lag1_log_ppt_annual (+0.133).",
        ],
        [
            "A2. Relative Annual RpSy Normalization (RpSy / mean)",
            "Assumes multiplicative well-specific Sy cancels when dividing each year by the well's long-term mean, and mean-reversion noise is additive.",
            "Stress-tested via log_rel_rpsy_annual (multiplicative log-scale) and variable-Sy rpsyu_05mm; both agree closely with primary levels.",
        ],
        [
            "A3. Linear-MRC WTF Approximation (Stage 4C)",
            "Assumes daily positive deviations above a single static linear recession curve represent rainfall-driven recharge rather than pumping recovery or stream-stage waves.",
            "Audited via stage4c_signal_audit.csv & pre-registered QC strata (nonhumid_no_pump_conf, all_clean_non485); fails in unscreened desert wells (62.6% rain-free RpSy).",
        ],
        [
            "A4. Annual Aggregation & Intra-Annual Seasonality",
            "Assumes a single annual timing index captures clustering effects even if cool-season frontal bursts and warm-season convective storms behave differently.",
            "Controlled via cool_season_share (+0.468) and annual PET (−0.068); seasonal decomposition of clust_rain_7d is prioritized for follow-up work.",
        ],
        [
            "A5. HUC-2 Block Bootstrap Independence",
            "Assumes ≥ 8 reasonably balanced HUC-2 basins (max share ≤ 50%) for valid spatial cluster-bootstrap confidence intervals.",
            "Explicitly checked via huc2_ci_reliable + well-clustered t-stats; holds in 6/7 Stage 4C strata and Malakar 485 (17 HUC-2s), fails in arid_hyper (5 HUC-2s, 72% HUC-2 13).",
        ],
        [
            "A6. Exclusion of Soil Moisture in Stage 3",
            "Assumes antecedent soil moisture is the physical mediator of annual rainfall clustering, so controlling for annual SM would block Expectation 3's total causal pathway.",
            "Enforced programmatically via assert_no_soil_moisture_in_stage3; causal mediation is isolated instead at the storm scale (Models 2A vs. 2B).",
        ],
    ]
    _add_styled_table(
        doc,
        ["Architectural Assumption", "Underlying Risk if Violated", "Version 3 Safeguard / Empirical Status"],
        assump_rows,
        [1.55, 2.55, 2.80],
        font_size=7.5,
    )

    _add_heading_1(doc, "3. Stage 1: Signal Check, Lag Structure, Noise Floor, and QC Flags (485 Wells)")
    ar_c = s1_wells["aridity_label"].value_counts().to_dict()
    _add_body(
        doc,
        f"Auditing all {s1['n_total_wells']} Malakar benchmark wells yields a median usable RpSy record of {s1['median_usable_years']:.1f} years, zero numerical artifacts, and {s1['n_smap_overlap_wells']} wells with ≥ 30 valid SMAP L3E days during 2015–2022. Crucially, {ar_c.get('humid', 0)} of the 485 wells ({100*ar_c.get('humid', 0)/485:.1f}%) sit in the UNEP Humid class, with only {485 - ar_c.get('humid', 0)} non-humid wells (dry sub-humid={ar_c.get('dry_subhumid', 0)}, semi-arid={ar_c.get('semi_arid', 0)}, arid={ar_c.get('arid', 0)}).",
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
        width_in=6.35,
    )

    nf = s1["noise_floor_rpsy_rel"]
    nfu = s1["noise_floor_rpsyu_rel"]
    lag0 = float(s1_lag.loc[s1_lag["lag_days"] == 0, "mean_rel_rpsy"].iloc[0])
    lag0_rise_mm = 1000.0 * float(s1_lag.loc[s1_lag["lag_days"] == 0, "mean_gwl_rise_m"].iloc[0])
    lag_tail = float(s1_lag[(s1_lag["lag_days"] >= 8) & (s1_lag["lag_days"] <= 13)]["mean_rel_rpsy"].mean())
    _add_body(
        doc,
        f"Impulse-response profiling across isolated storms (≥ 5 mm after ≥ 3 dry days) peaks sharply at day 0 (mean {lag0:.2f} × well daily mean; water-table rise {lag0_rise_mm:+.1f} mm) and decays back toward the lag 8–13 rain-free background plateau ({lag_tail:.2f} × mean) within three days (Figure 2). Subtracting this rain-free baseline yields a median per-well 75% excess-response duration of {s1['median_response_duration_p75']:.1f} days—defining W = {s1['recommended_response_window_days']} days (capturing ~95% of mean excess impulse). Across {nf['n_blocks']:,} rain-free 4-day blocks, daily RpSy spread varies minimally with days since last rain (Spearman ρ = {s1['rain_free_spearman_rho']:.4f}; Figure 3), yielding a 4-day P95 noise threshold of {nf['noise_threshold_rel']:.3f} × mean daily RpSy ({nfu['noise_threshold_rel']:.3f} for RpSyu) with empirical span scaling P95(L) ∝ L^{nf['noise_span_alpha']:.3f}.",
    )

    rf_rows = [
        [str(r["dsr_bin"]), f"{int(r['n_obs']):,}", f"{r['median']:.3f}", f"{r['iqr']:.3f}", f"{r['p90']:.3f}", f"{r['p95']:.3f}"]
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
        width_in=5.7,
    )
    _add_figure(
        doc,
        fig / "fig_stage1_rain_free_noise.png",
        3,
        "Distribution of relative daily RpSy on rain-free days (< 0.5 mm) binned by days since last rain, demonstrating near-invariance (Spearman ρ = -0.0459) and quantifying background MRC/WTF noise.",
        width_in=5.7,
    )

    _add_inference_box(
        doc,
        "Stage 1 Key Inferences & Hydrological Implications",
        [
            (
                "Fast Shallow-Aquifer Percolation Dominates the Malakar Benchmark: ",
                "Because excess water-table rise peaks on day 0 (+16.9 mm) and exhausts ~95% of its impulse by day 3, the Malakar 485 network primarily reflects shallow unconfined aquifers with fast pressure/percolation coupling.",
            ),
            (
                "Stationary Background Noise Validates Storm-Scale Dry Contrasts: ",
                "The negligible correlation between rain-free RpSy and days since last rain (ρ = -0.0459) confirms that Stage 2 dry-interval penalties reflect real physical soil desiccation rather than recession-curve drift.",
            ),
            (
                "Climate Imbalance & Confounder Flags Motivate Independent USGS Extension: ",
                "Because 93.4% of Malakar 485 wells are humid and 76.7% carry at least one environmental flag, clean-well sensitivities (113 wells) and pre-registered QC-stratified USGS expansion (Stages 4B–4C) are essential.",
            ),
        ],
    )

    _add_heading_1(doc, "4. Stage 2: Storm-Scale Response, Pre-Storm Soil Moisture, and Dry Spacing (2015–2022)")
    _add_body(
        doc,
        f"During the 2015–2022 SMAP–Malakar overlap, {aud_p['n_raw_episodes']:,} rainy episodes (≥ 0.5 mm) merge into {aud_p['n_merged_events']:,} disjoint [D_start, D_end + {sva['response_window_days']} d] windows; {aud_p['n_dropped_incomplete_rpsy_or_ppt']:,} incomplete windows are excluded transparently, leaving {aud_p['n_retained_events']:,} complete events and {sva['n_storms_matched']:,} storms matched to strict pre-storm SMAP L3E across 342 wells. Empirical [P10, P90] antecedent dry spacing spans {dry_lo_p}–{dry_hi_p} days.",
    )

    _add_body(
        doc,
        f"Stage 2 fits two complementary within-well fixed-effects two-part spline models on identical matched storms: Model 2A (Total Dry-Interval Model, omitting SMAP and collinear 14-day rainfall) provides the unconfounded test of Expectation 2, while Model 2B (+SMAP, omitting 14-day rainfall) tests Expectation 1 and quantifies topsoil moisture mediation. Adding pre-storm SMAP substantially improves matched storm-occurrence fit (ΔLogLik = +{sva['delta_loglik']:.2f}, and +{sva['delta_loglik_beyond_p14']:.2f} beyond prior 14-day rainfall; McFadden R² {sva['no_smap_mcfadden_r2']:.4f} → {sva['with_smap_mcfadden_r2']:.4f}; AUC {sva['no_smap_auc']:.4f} → {sva['with_smap_auc']:.4f}; positive within-R² {sva['no_smap_pos_within_r2']:.4f} → {sva['with_smap_pos_within_r2']:.4f}; Figure 6). All Stage 2→3 gate checks passed (gate passed = {s2_gate['passed']}).",
    )

    s2_table_specs = [
        ("Expectation 1 — Wet (P80) vs Dry (P20) SM (All)", "Model 2B (+SMAP)", s2b, "sm_wet80_vs_dry20"),
        ("Expectation 1 — Humid Wells Subset", "Model 2B (+SMAP)", s2b, "sm_wet_vs_dry_humid"),
        ("Expectation 1 — Non-Humid Wells Subset (Small N)", "Model 2B (+SMAP)", s2b, "sm_wet_vs_dry_nonhumid"),
        (f"Expectation 2 — Total Dry Interval ({dry_hi_p} d vs {dry_lo_p} d)", "Model 2A (Total)", s2a, "dry_p90_vs_p10"),
        ("Expectation 2 — Total Dry at High PET (P75)", "Model 2A (Total)", s2a, "dry_p90_vs_p10_high_pet"),
        ("Expectation 2 — Total Dry at Low PET (P25)", "Model 2A (Total)", s2a, "dry_p90_vs_p10_low_pet"),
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
        font_size=7.8,
    )

    _add_figure(
        doc,
        fig / "fig_stage2_response_curves.png",
        4,
        f"Partial expected storm recharge curves (E[rel RpSy], W = 3 d) versus storm depth at dry (P20, orange) and wet (P80, green) pre-storm SMAP soil moisture across all Malakar wells (n = {sva['n_storms_matched']:,}), humid wells (n = 57,573), and the small non-humid subset (n = 1,564).",
        width_in=6.45,
    )

    _add_heading_2(doc, "4.1 Sensitivity Across All 12 Rainfall, Window, Noise, Product, and Clean-Well Specifications")
    _add_body(
        doc,
        f"Across all {len(s2_spec_names)} sensitivity specifications (Table below and Figure 5), Expectation 1 (Model 2B Wet P80 vs Dry P20 SM) is strictly positive and precise in {n_exp1_pos}/{len(s2_spec_names)} tests (+20.8% to +56.7%, peaking on SMAP L4 0–100 cm root-zone moisture +54.1% and clean unflagged wells +56.7%). Expectation 2 (Model 2A Total Long P90 vs Short P10 Dry) is strictly negative and precise in {n_exp2_neg}/{len(s2_spec_names)} tests (−2.2% to −16.5%), and negative (−7.4% [−12.4%, +2.5%]) on the smaller recommended-only SMAP subset.",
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
        font_size=7.6,
    )

    _add_figure(
        doc,
        fig / "fig_stage2_contrasts_and_sensitivities.png",
        5,
        "Forest plot across all 12 Stage 2 sensitivity specifications (HUC-2 block-bootstrap 95% CIs) showing % change in expected relative RpSy for Expectation 1 (Model 2B Wet P80 vs Dry P20 SM, 12/12 strictly positive) and Expectation 2 (Model 2A Total Long P90 vs Short P10 Dry, 11/12 strictly negative).",
        width_in=6.45,
    )
    _add_figure(
        doc,
        fig / "fig_stage2_smap_value_added.png",
        6,
        f"Matched complete-case model comparison (n = {sva['n_storms_matched']:,} storms) comparing Model 2A (without SMAP) against Model 2B (+ pre-storm SMAP L3E): ΔLogLik = +{sva['delta_loglik']:.1f} (+{sva['delta_loglik_beyond_p14']:.1f} beyond 14-day rainfall), AUC {sva['no_smap_auc']:.4f} → {sva['with_smap_auc']:.4f}, and positive within-R² {sva['no_smap_pos_within_r2']:.4f} → {sva['with_smap_pos_within_r2']:.4f}.",
        width_in=5.4,
    )

    ws_hipet = _lookup(s2_sens, spec_name="win_short", model_type="model_2a_total_dry", contrast="dry_p90_vs_p10_high_pet_pct_ey")
    _add_inference_box(
        doc,
        "Stage 2 Key Inferences: Antecedent Moisture Priming & Dry-Interval Mediation",
        [
            (
                "Inference 2.1 — Soil Moisture Controls Both Triggering and Volume (Expectation 1): ",
                "Wet antecedent soils boost BOTH recharge probability (+7.9 pp) AND recharge volume (+3.9% log-scale). Strengthening to +54.1% under SMAP L4 0–100 cm root-zone moisture and +56.7% on clean unflagged wells indicates deep vadose storage exerts an even stronger control than 0–5 cm surficial retrievals alone.",
            ),
            (
                "Inference 2.2 — Topsoil Desiccation Mediates Roughly Two-Thirds of Expectation 2: ",
                f"In Model 2A, extending pre-storm dry spacing ({dry_lo_p} → {dry_hi_p} d) reduces recharge by −8.0%. Controlling for SMAP in Model 2B eliminates {smed['pct_dry_effect_mediated_by_smap']:.1f}% of the ΔE[Y] penalty and 80% of the occurrence penalty, directly tying Expectation 2 to evaporative soil drying.",
            ),
            (
                "Inference 2.3 — High-PET Drying Timescale Explains the Summer Contrast: ",
                f"Under high summer PET, surficial soil dries within ~2–3 days, flattening the 3→10 d contrast (−1.0% inconclusive) until shortened to W = 2 d (win_short, 9 d vs 2 d: {ws_hipet['estimate']:+.1f}% [{ws_hipet['ci95_low']:+.1f}%, {ws_hipet['ci95_high']:+.1f}%]) or evaluated in drier basins (Stage 4B dry sub-humid High-PET: −26.8%).",
            ),
            (
                "Inference 2.4 — Satellite Soil Moisture Adds Value Beyond Rainfall Indices: ",
                f"Even controlling for 14-day rainfall, pre-storm SMAP improves occurrence fit by ΔLogLik = +{sva['delta_loglik_beyond_p14']:.1f}, capturing soil texture, drainage, and transpiration memory that precipitation-only proxies miss.",
            ),
        ],
    )

    _add_heading_1(doc, "5. Stage 3: Post-Audit Annual Concentration, Clustering, and Burstiness (485 Malakar Wells)")
    c_ov = s3_col["overall"]
    c_bw = s3_col["gini_vs_burstiness05_wrapped"]
    c_gwc = s3_col["gini_wet_vs_clust7d"]
    c_sc = s3_col["sdii_vs_clust7d"]
    coef_map = s3_coef.set_index("feature")["beta"].to_dict()

    _add_body(
        doc,
        f"Replacing lagged dependent recharge with exogenous prior-year rainfall (lag1_log_ppt_annual) eliminates short-T Nickell bias while retaining ALL {int(s3_prim.loc['conc_diff_clustered_minus_isolated', 'n_wells'])} Malakar wells and {s3_stat['n_water_years_primary']:,} complete water years across 17 HUC-2 basins (max HUC-2 share = {100*float(s3_prim.loc['conc_diff_clustered_minus_isolated', 'max_huc2_share']):.1f}%, huc2_ci_reliable = True; median rain-free RpSy share = {100*s3_stat['median_rain_free_rpsy_share_humid']:.1f}% humid, {100*s3_stat['median_rain_free_rpsy_share_nonhumid']:.1f}% non-humid). Variance decomposition confirms why Version 2's raw FE interaction was biased: for all-day Gini and mean dry interval, only {100*c_ov['within_var_frac_c1']:.1f}% and {100*c_ov['within_var_frac_c2']:.1f}% of variance is within-well (within-r = {c_ov['within_r']:.3f}, VIF = {c_ov['within_vif']:.2f}; Figure 7). In contrast, the new non-zero-inflated and boundary-free metrics carry far higher within-well variation ({100*c_gwc['within_var_frac_c1']:.1f}% for wet-day Gini, {100*c_gwc['within_var_frac_c2']:.1f}% for 7-day clustering clust_rain_7d, and {100*c_bw['within_var_frac_c2']:.1f}% for wrapped burstiness) with virtually zero collinearity (wet-Gini vs. clust_rain_7d VIF = {c_gwc['within_vif']:.2f}; SDII vs. clust_rain_7d VIF = {c_sc['within_vif']:.2f}; Gini vs. wrapped burstiness VIF = {c_bw['within_vif']:.2f}).",
    )

    _add_body(
        doc,
        f"Pure within-well FE OLS with Ganzach quadratics (dz_c², dz_s²), 3-df spline log(annual P), and exogenous lag1_log_ppt explains {s3_prim.loc['conc_diff_clustered_minus_isolated', 'within_r2']:.3f} of within-well annual recharge variance (0.405–0.453 across all 13 specs), governed by annual rainfall (linear elasticity {s3_lin.loc['log_ppt_elasticity', 'estimate']:.3f} [{s3_lin.loc['log_ppt_elasticity', 'ci95_low']:.3f}, {s3_lin.loc['log_ppt_elasticity', 'ci95_high']:.3f}], well-t = +28.3), cool-season precipitation share ({coef_map['cool_season_share']:+.3f}), exogenous prior-year rainfall carryover ({coef_map['lag1_log_ppt_annual']:+.3f}), and annual PET ({coef_map['z_pet_annual']:+.3f} per SD). Across all 13 Malakar specifications (Table below and Figure 8), 12/13 concentration × spacing interaction contrasts cross zero (inconclusive)—including primary_gini_dry05 ({s3_prim.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f}, well-t = {s3_prim.loc['conc_diff_clustered_minus_isolated', 'well_cluster_t']:+.2f}), gini_x_burst05_wrapped ({s3_bwrap.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f}, reversing Version 2's borderline negative artifact), log_rel_rpsy, rpsyu_05mm, year_fe_gini_dry05, and clean_wells_only; only long_T8_lag_rpsy (which reintroduces lagged y on T ≥ 8) sits slightly negative ({s3_t8.loc['conc_diff_clustered_minus_isolated', 'estimate']:+.4f}, well-t = {s3_t8.loc['conc_diff_clustered_minus_isolated', 'well_cluster_t']:+.2f}). Crucially, however, on the boundary-free sdii_x_clust7d specification, the direct 7-day storm clustering main effect is STRICTLY POSITIVE and precise ({s3_sdii.loc['spacing_1sd_at_mean_conc', 'estimate']:+.4f} [{s3_sdii.loc['spacing_1sd_at_mean_conc', 'ci95_low']:+.4f}, {s3_sdii.loc['spacing_1sd_at_mean_conc', 'ci95_high']:+.4f}], well-t = {s3_sdii.loc['spacing_1sd_at_mean_conc', 'well_cluster_t']:+.2f}), and wet-day intensity (SDII) increases recharge specifically when storms are clustered ({s3_sdii.loc['conc_1sd_at_clustered', 'estimate']:+.4f} [{s3_sdii.loc['conc_1sd_at_clustered', 'ci95_low']:+.4f}, {s3_sdii.loc['conc_1sd_at_clustered', 'ci95_high']:+.4f}]) versus isolated ({s3_sdii.loc['conc_1sd_at_isolated', 'estimate']:+.4f}, crosses zero).",
    )

    s3_rows = []
    for sp in s3_eff["spec_name"].drop_duplicates():
        sub = s3_eff[s3_eff["spec_name"] == sp].set_index("effect_name")
        g_cl = sub.loc["conc_1sd_at_clustered"]
        g_df = sub.loc["conc_diff_clustered_minus_isolated"]
        g_sp = sub.loc["spacing_1sd_at_mean_conc"]
        metric_pair = (
            f"{g_df['conc_metric']} × {g_df['spacing_metric']}"
            .replace("mean_dry_interval_", "dry_")
            .replace("dry_burstiness_05mm_wrapped", "burst05_w")
            .replace("clust_rain_7d", "clust7d")
            .replace("ppt_gini_wet", "gini_wet")
            .replace("ppt_gini", "gini")
        )
        sp_txt = _fmt_val_ci(g_sp["estimate"], g_sp["ci95_low"], g_sp["ci95_high"], digits=3)
        if not bool(g_sp["inconclusive"]) and float(g_sp["estimate"]) > 0:
            sp_txt = f"{sp_txt} (+)"
        st_lbl = "Inconclusive" if bool(g_df["inconclusive"]) else ("Precise (< 0)" if float(g_df["estimate"]) < 0 else "Positive (> 0)")
        s3_rows.append(
            [
                sp,
                metric_pair,
                f"{int(g_df['n_water_years']):,} ({int(g_df['n_wells'])})",
                _fmt_val_ci(g_cl["estimate"], g_cl["ci95_low"], g_cl["ci95_high"], digits=3),
                _fmt_val_ci(g_df["estimate"], g_df["ci95_low"], g_df["ci95_high"], digits=3),
                sp_txt,
                st_lbl,
            ]
        )
    _add_styled_table(
        doc,
        ["Specification (13 Specs)", "Metrics", "WY (Wells)", "Conc. (Clustered)", "Clustered − Isolated", "Spacing/Clust Main", "Int. Status"],
        s3_rows,
        [1.06, 0.96, 0.68, 1.05, 1.15, 1.24, 0.76],
        font_size=7.1,
    )

    did3_rows = []
    for _, r in s3_did.iterrows():
        did3_rows.append(
            [
                str(r["spec_name"]).replace("malakar485__", ""),
                f"{r['conc_metric']} × {r['spacing_metric']}".replace("mean_dry_interval_", "dry_").replace("dry_burstiness_05mm_wrapped", "burst05_w"),
                f"{int(r['n_water_years']):,} ({int(r['n_wells'])})",
                f"{r['hi_minus_lo_clustered']:+.4f}",
                f"{r['hi_minus_lo_isolated']:+.4f}",
                _fmt_val_ci(r["did_clust_minus_isol"], r["ci95_low"], r["ci95_high"], digits=4),
                "Inconclusive" if bool(r["inconclusive"]) else "Positive (> 0)",
            ]
        )
    _add_styled_table(
        doc,
        ["Malakar 485 Model-Free 2×2 DiD", "Metrics", "WY (Wells)", "Hi−Lo (Clust)", "Hi−Lo (Isol)", "2×2 DiD (95% HUC-2 CI)", "Status"],
        did3_rows,
        [1.18, 1.22, 0.74, 0.72, 0.72, 1.54, 0.78],
        right_align_cols={3, 4},
        font_size=7.4,
    )

    _add_figure(
        doc,
        fig / "fig_stage3_gini_spacing_collinearity.png",
        7,
        "Within-well demeaned relationship between daily precipitation Gini index and mean inter-storm dry interval across 6,128 Malakar water years (within-well r = 0.549, VIF = 1.43). In contrast, wet-day Gini vs. 7-day clustering has within-r = -0.099 (VIF = 1.01) and carries ~70% within-well variance.",
        width_in=5.65,
    )
    _add_figure(
        doc,
        fig / "fig_stage3_concentration_spacing_effects.png",
        8,
        "Post-audit Stage 3 Expectation 3 contrasts across all 13 Malakar 485 specifications (pure within-well interactions + Ganzach quadratics + exogenous lag1_log_ppt, evaluated at within-well [P20, P80], 95% HUC-2 CIs). Twelve of 13 specs cross zero; only long_T8_lag_rpsy (with lagged y) is mildly negative (−0.010).",
        width_in=6.2,
    )

    _add_inference_box(
        doc,
        "Stage 3 Key Inferences: Honest Re-Evaluation of the 485-Well Benchmark",
        [
            (
                "Inference 3.1 — Total Volume, Seasonality, and Prior-Year Rainfall Dominate Annual Budgets: ",
                "Annual recharge scales nearly 1:1 with annual precipitation (elasticity +0.944, well-t = +28.3) and responds strongly to cool-season share (+0.468), exogenous prior-year rainfall carryover (+0.133), and lower annual PET (−0.068/SD).",
            ),
            (
                "Inference 3.2 — Order-Blind All-Day Gini × Mean Dry Interval Is Null in Malakar 485: ",
                "Once between-well slope mixing and short-T Nickell bias are removed, primary_gini_dry05 (−0.0071), wrapped burstiness (−0.0094), log_rel_rpsy (−0.0055), rpsyu (−0.0009), year-FE (−0.0068), and clean wells (−0.0165) all cross zero on both pure within-well FE OLS and model-free 2×2 DiD.",
            ),
            (
                "Inference 3.3 — Boundary-Free 7-Day Clustering Reveals the First Positive Annual Signal: ",
                "Measuring temporal clustering directly across water-year boundaries (clust_rain_7d: share of ≥5 mm rain within ≤7 d of a prior ≥5 mm day) separates genuine storm-sequence priming from dry-day counting, delivering a precise positive main effect (+0.0103, well-t = +2.88) and a positive DiD point estimate (+0.0215 [−0.0048, +0.0527]) even inside the humid Malakar benchmark—setting up the higher-power multi-climate Stage 4C test.",
            ),
        ],
    )

    _add_heading_1(doc, "6. Stage 4: Spatial Transfer Validation & 6,427-Well CONUS Extensions (Stages 4A–4C)")
    _add_heading_2(doc, "6.1 Stage 4A: Malakar Python Port & Leave-One-HUC2-Out Spatial Transfer (485 Wells)")
    val = s4["malakar_port_validation"]
    n_auc_imp = int((s4_cv["delta_auc_smap"] > 0).sum())
    n_r2_imp = int((s4_cv["delta_r2_smap"] > 0).sum())
    n_folds = len(s4_cv)
    _add_body(
        doc,
        f"Benchmarking the vectorized Python port of Malakar's linear MRC (dH/dt = a + bH on 6-day dry segments) and daily RpSy algorithm against the published 485-well archive confirms near-exact fidelity: median per-well daily correlation is r = {val['median_daily_pearson_r']:.4f} (P25 = {val['p25_daily_pearson_r']:.4f}) and median 4-day correlation is r = {val['median_4day_pearson_r']:.4f}. In {n_folds}-fold leave-one-HUC2-out CV (grouping basins < 5 wells into SMALL_HUC2_POOL), adding pre-storm SMAP lifts median out-of-region occurrence AUC from {s4['spatial_cv_median_auc_nosmap']:.3f} to {s4['spatial_cv_median_auc_smap']:.3f} ({n_auc_imp}/{n_folds} held-out basins improved) and raises positive-magnitude within-R² in {n_r2_imp}/{n_folds} basins (Figure 9).",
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
        font_size=7.8,
    )

    _add_figure(
        doc,
        fig / "fig_stage4_spatial_transfer.png",
        9,
        f"Leave-one-HUC2-out cross-validation across {n_folds} regional folds comparing Model 2A (No SMAP) vs Model 2B (+SMAP) on out-of-region within-well occurrence AUC (left; median 0.854 → 0.860, {n_auc_imp}/{n_folds} improved) and positive-magnitude within-R² gain (right; {n_r2_imp}/{n_folds} improved).",
        width_in=6.35,
    )

    _add_heading_2(doc, "6.2 Stage 4B: Independent CONUS Storm Extension Across All 5 UNEP Aridity Classes (6,427 Wells)")
    ext = s4["extension_summary"]
    n485_ar = s4_non485_w["aridity_label"].value_counts().to_dict()
    _add_body(
        doc,
        f"Streaming all {ext['n_non485_wells']:,} independent non-Malakar USGS daily wells (humid={n485_ar.get('humid',0):,}, semi_arid={n485_ar.get('semi_arid',0):,}, arid={n485_ar.get('arid',0):,}, dry_subhumid={n485_ar.get('dry_subhumid',0):,}, hyper_arid={n485_ar.get('hyper_arid',0):,}) identifies {ext['n_mrc_valid']:,} valid-MRC wells and 152,878 complete SMAP-era storms across 803 wells (2015–2026). Replicating Stage 2 with W = 3 d and per-stratum in-support [P10, P90] bounds strongly confirms BOTH storm-scale expectations (Table below and Figure 10): Expectation 1 is strictly positive overall ({ext_all_sm_pct['estimate']:+.1f}%), in humid (+48.0%), dry sub-humid ({ext_dsh_sm_pct['estimate']:+.1f}%; ΔP = +27.2 pp), AND semi-arid basins ({ext_sa_sm_pct['estimate']:+.1f}%; ΔP = +5.7 pp), while Expectation 2 (Model 2A Total) is strictly negative overall ({ext_all_dry_pct['estimate']:+.1f}%, {ext_all_med_pct:.1f}% SMAP-mediated), in humid wells (−12.1%; High-PET {ext_hum_hipet_pct['estimate']:+.1f}%; Low-PET −15.2%, {ext_hum_med_pct:.1f}% SMAP-mediated), and sharpest in dry sub-humid basins ({ext_dsh_dry_pct['estimate']:+.1f}% overall; High-PET {ext_dsh_hipet_pct['estimate']:+.1f}%; Low-PET −31.6%). In arid/hyper-arid basins, cool-season Low-PET recharge also shows a precise {ext_arid_lopet_pct['estimate']:+.1f}% dry-spell penalty.",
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
        "Independent Stage 4B CONUS storm extension across 803 non-Malakar USGS wells (152,878 storms) stratified by UNEP aridity class: Expectation 1 (left, Model 2B) is precisely positive in humid, dry sub-humid, and semi-arid basins; Expectation 2 (right, Model 2A Total) is precisely negative overall, in humid, and sharpest in dry sub-humid basins.",
        width_in=6.45,
    )

    _add_heading_2(doc, "6.3 Stage 4C: Signal Credibility Audit & Post-Audit CONUS Annual Expectation 3 (904 T ≥ 4 Wells)")
    _add_body(
        doc,
        f"Streaming the 1,586 artifact-free valid-MRC non-Malakar USGS wells yields 14,079 complete annual water years across 1,523 wells; enforcing T ≥ 4 water years per well (preventing short-panel instability) and exogenous lag1_log_ppt_annual yields {int(aud_map.loc['all_non485', 'n_water_years_t4']):,} water years across {int(aud_map.loc['all_non485', 'n_wells_t4'])} wells in {int(aud_map.loc['all_non485', 'n_huc2'])} HUC-2 basins. Before fitting any timing interaction, Version 3 audits basic hydrological signal credibility across seven climate and pre-registered QC strata (Table below and Figure 11).",
    )

    aud_rows = []
    for _, r in s4c_aud.iterrows():
        rel_str = "Reliable" if bool(r["huc2_ci_reliable"]) else f"Unreliable ({int(r['n_huc2'])} HUC2; {100*r['max_huc2_share']:.0f}% H{r['top_huc2']})"
        aud_rows.append(
            [
                str(r["aridity_stratum"]),
                f"{int(r['n_water_years_t4']):,} ({int(r['n_wells_t4'])})",
                f"{r['beta_logP_elasticity']:+.3f} ({r['t_logP']:+.1f})",
                f"{r['base_within_r2']:.3f}",
                f"{100*r['median_rain_free_rpsy_share']:.1f}%",
                f"{r['pct_pumping_flagged']:.1f}% / {r['pct_clean']:.1f}%",
                f"{r['median_rpsy_annual_mm']:,.0f} / {r['median_ppt_annual_mm']:,.0f}",
                rel_str,
            ]
        )
    _add_styled_table(
        doc,
        ["Stage 4C Stratum (T ≥ 4)", "WY (Wells)", "β_logP (t)", "Base R²", "Rain-Free", "Pump / Clean", "Med RpSy / P (mm)", "Credibility / HUC-2"],
        aud_rows,
        [1.14, 0.72, 0.80, 0.48, 0.56, 0.78, 0.96, 1.46],
        right_align_cols={3, 4},
        font_size=7.0,
    )

    _add_figure(
        doc,
        fig11_path,
        11,
        "Stage 4C signal credibility audit across 7 non-Malakar USGS strata (T ≥ 4 WYs/well). Panel A shows base rainfall within-R² and precipitation elasticity β_logP; Panel B shows median rain-free RpSy share (>3 d after ≥0.5 mm rain) and % pumping/irrigation-flagged water years. Unscreened arid/hyper-arid wells fail every credibility criterion (R² = 0.007, β_logP = +0.024 NS, 62.6% rain-free RpSy, 51.5% pumping-flagged, 71.7% in HUC-2 13).",
        width_in=6.5,
    )

    _add_warning_box(
        doc,
        "Critical Credibility Finding: Why Version 2's Arid/Hyper-Arid Claim Is Retracted",
        [
            (
                "Zero Detectable Annual Rainfall Elasticity in Unscreened Desert WTF: ",
                f"In arid_hyper_non485 (166 wells, 1,591 WYs), annual precipitation elasticity is β_logP = {aud_map.loc['arid_hyper_non485','beta_logP_elasticity']:+.3f} (t = {aud_map.loc['arid_hyper_non485','t_logP']:+.2f}, statistically indistinguishable from zero!), base within-R² is just {aud_map.loc['arid_hyper_non485','base_within_r2']:.4f} (< 1%), median annual estimated RpSy is {aud_map.loc['arid_hyper_non485','median_rpsy_annual_mm']:,.0f} mm against just {aud_map.loc['arid_hyper_non485','median_ppt_annual_mm']:,.0f} mm of rainfall (17× annual precipitation!), {100*aud_map.loc['arid_hyper_non485','median_rain_free_rpsy_share']:.1f}% of RpSy occurs > 3 days after rain, {aud_map.loc['arid_hyper_non485','pct_pumping_flagged']:.1f}% of WYs are pumping-flagged, and {aud_map.loc['arid_hyper_non485','pct_stream_near']:.1f}% sit within 250 m of a stream.",
            ),
            (
                "Single-Basin Cluster Concentration Invalidates Desert HUC-2 Bootstrap CIs: ",
                "71.7% of all arid/hyper-arid wells reside in a single basin (HUC-2 13, Rio Grande) across only 5 total HUC-2 clusters, rendering HUC-2 block-bootstrap intervals unreliable. Once pure within-well identification and quadratics are applied, arid_hyper collapses cleanly to +0.0008 (OLS) and −0.00004 (2×2 DiD).",
            ),
        ],
    )

    _add_body(
        doc,
        "Evaluating all seven strata with pure within-well FE OLS (+ quadratics + exogenous lag1_log_ppt) alongside model-free 2×2 within-well Difference-in-Differences (Table below and Figure 12) separates true hydrological signal from metric artifacts: (1) on the plan's original order-blind ppt_gini × mean_dry_interval_05mm, ALL 7/7 strata cross zero on both OLS and 2×2 DiD; (2) on boundary-free 7-day storm clustering (clust_rain_7d), the direct clustering main effect is STRICTLY POSITIVE and precise across EVERY credible rainfall-responsive stratum (All Non-485 +0.0111, well-t = +3.66; Humid +0.0120, well-t = +4.12; Semi-Arid +0.0261, well-t = +2.18; Unpumped Non-Humid +0.0150; Clean Wells +0.0193, well-t = +2.40—and holds identically under log_rel_rpsy_annual!); and (3) separating rainfall intensity from dry-day count (sdii_mm × clust_rain_7d and ppt_gini_wet × clust_rain_7d) uncovers a modest, positive clustering × intensity synergy in high-power rainfall-responsive strata, corroborated by model-free 2×2 DiD (All Non-485: SDII×Clust7d OLS +0.0160 [well-t = +4.41] & DiD +0.0250; Humid: OLS +0.0170 [well-t = +4.38] & DiD +0.0230; Semi-Arid: OLS +0.0182 [−0.0058, +0.0493] & DiD +0.0448 [+0.0142, +0.0934]). On wrapped burstiness (gini × burst05_wrap), unpumped non-humid wells (+0.0236 [+0.0140, +0.0334], DiD +0.0485 [−0.0002, +0.0861]) and clean wells (+0.0101 [+0.0005, +0.0444], well-t = +1.02) also lean positive, though with wider uncertainty.",
    )

    s4c_comp_rows = []
    for st_key, st_lbl in (
        ("all_non485", "All Non-485"),
        ("humid_non485", "Humid"),
        ("all_clean_non485", "All Clean"),
        ("semi_arid_non485", "Semi-Arid"),
        ("nonhumid_no_pump_conf", "Non-Humid (No Pump)"),
        ("nonhumid_non485", "All Non-Humid"),
        ("arid_hyper_non485", "Arid & Hyper*"),
    ):
        r_gd = _lookup(s4_ann, spec_name=f"{st_key}__gini_x_dry05", effect_name="conc_diff_clustered_minus_isolated")
        r_bw = _lookup(s4_ann, spec_name=f"{st_key}__gini_x_burst05_wrap", effect_name="conc_diff_clustered_minus_isolated")
        r_cl = _lookup(s4_ann, spec_name=f"{st_key}__gini_wet_x_clust7d", effect_name="spacing_1sd_at_mean_conc")
        r_cl_sd = _lookup(s4_ann, spec_name=f"{st_key}__sdii_x_clust7d", effect_name="spacing_1sd_at_mean_conc")
        r_sd_int = _lookup(s4_ann, spec_name=f"{st_key}__sdii_x_clust7d", effect_name="conc_diff_clustered_minus_isolated")
        d_sd = _lookup(s4c_did, spec_name=f"{st_key}__sdii_x_clust7d")

        def _mark(row_s, est_col="estimate"):
            s = _fmt_val_ci(row_s[est_col], row_s["ci95_low"], row_s["ci95_high"], digits=3)
            if not bool(row_s["inconclusive"]):
                return f"{s} *"
            return s

        if st_key == "arid_hyper_non485":
            verd = "Unreliable (R²=0.007)"
        elif (not bool(r_sd_int["inconclusive"]) and float(r_sd_int["estimate"]) > 0) and (not bool(d_sd["inconclusive"]) and float(d_sd["did_clust_minus_isol"]) > 0):
            verd = "Positive (Clust + Int + DiD)"
        elif (not bool(r_cl["inconclusive"]) or not bool(r_cl_sd["inconclusive"])) and (not bool(d_sd["inconclusive"]) and float(d_sd["did_clust_minus_isol"]) > 0):
            verd = "Positive (Clust + DiD)"
        elif (not bool(r_cl["inconclusive"]) or not bool(r_cl_sd["inconclusive"])):
            verd = "Positive (Clust Main)"
        else:
            verd = "Inconclusive"

        s4c_comp_rows.append(
            [
                st_lbl,
                _mark(r_gd),
                _mark(r_bw),
                _mark(r_cl),
                _mark(r_sd_int),
                _mark(d_sd, est_col="did_clust_minus_isol"),
                verd,
            ]
        )
    _add_styled_table(
        doc,
        [
            "Stage 4C Stratum (* = 95% CI ≠ 0)",
            "Gini × Dry05 (OLS Int)",
            "Gini × Burst_w (OLS Int)",
            "Clust7d Main (Wet-Gini)",
            "SDII × Clust7d (OLS Int)",
            "SDII × Clust7d (2×2 DiD)",
            "Post-Audit Verdict",
        ],
        s4c_comp_rows,
        [0.98, 1.02, 1.02, 1.02, 1.02, 1.02, 0.82],
        font_size=6.8,
    )

    _add_figure(
        doc,
        fig12_path,
        12,
        "Post-audit Expectation 3 forest plot across Malakar 485 and all 7 Stage 4C strata (pure within-well FE OLS + quadratics + exogenous lag1_log_ppt and model-free 2×2 DiD; 95% HUC-2 CIs). Panel A: original Gini × Mean Dry Interval is uniformly null (8/8). Panel B: direct 7-day storm clustering (clust_rain_7d) boosts annual recharge across Malakar, humid, semi-arid, unpumped non-humid, and clean wells. Panel C: intensity × clustering (SDII × Clust7d) shows positive synergy on OLS and/or 2×2 DiD in All Non-485, Humid, and Semi-Arid wells, while unscreened desert wells (red tint, R² = 0.007) sit at zero.",
        width_in=6.55,
    )

    _add_body(
        doc,
        "As a non-MRC fallback where daily RpSy could not be extracted cleanly, Stage 4B evaluated annual water-year water-level change (dGWL = end-of-WY minus start-of-WY median elevation, in m) across up to 27,618 water years in 2,297 wells (Table below; retained from the Stage 4B full run, while _fit_gwl_fallback_models has also been upgraded to pure within-well + quadratics for future end-to-end re-runs). Across all three fallback subsets, raw head changes remain uniformly inconclusive because net annual water-table change conflates recharge with groundwater pumping and regional drainage.",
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
        ["Fallback Sample (Stage 4B)", "Annual dGWL Contrast", "WY (Wells)", "Estimate", "95% HUC-2 CI", "Status"],
        gwl_rows,
        [1.75, 1.55, 0.88, 0.72, 1.25, 0.75],
        right_align_cols={2, 3},
        font_size=7.6,
    )

    _add_inference_box(
        doc,
        "Stage 4 Key Inferences: Honest Multi-Climate Synthesis & Observational Limits",
        [
            (
                "Inference 4.1 — Transition Climates Are Maximum Leverage Zones at the Storm Scale: ",
                "Dry sub-humid (+212.7% Exp. 1; −30.7% Exp. 2; −26.8% High-PET) and semi-arid (+61.0% Exp. 1) aquifers sit directly on the vadose-zone storage threshold, making pre-storm wetness and inter-storm dry spells decisive storm-scale controllers.",
            ),
            (
                "Inference 4.2 — Annual Expectation 3 Depends Critically on Measuring True Multi-Storm Clustering: ",
                "Under order-blind all-day Gini × mean dry interval, Expectation 3 is inconclusive across every climate (8/8). Once heavy-storm intensity (SDII / wet-day Gini) is separated from dry-day count and temporal clustering is measured continuously across water-year boundaries (clust_rain_7d), clustering itself raises annual recharge across every credible stratum (+0.010 to +0.026 per within-well SD) AND amplifies heavy-storm recharge in rainfall-responsive humid and semi-arid basins (+0.016 to +0.017 OLS; +0.023 to +0.045 model-free 2×2 DiD)—consistent with successive storms priming the soil profile within a 7-day moisture memory window.",
            ),
            (
                "Inference 4.3 — Version 2's Humid-vs-Arid Sign Flip Was an Artifact, Not a Physical Runoff Reversal: ",
                "Removing between-well slope mixing and Nickell bias erased Version 2's apparent humid negative interaction (−0.031 → −0.001 on Gini×Dry05, and +0.017 positive on SDII×Clust7d) AND erased Version 2's arid +0.048 (+0.001 OLS / 0.000 DiD). Rather than reversing sign in humid climates, multi-storm 7-day clustering modestly ENHANCES heavy-storm recharge in humid and semi-arid aquifers alike—mirroring the storm-scale Expectation 1 & 2 physics!",
            ),
            (
                "Inference 4.4 — Observational Ceiling of Unscreened Desert Daily WTF: ",
                "Unscreened arid/hyper-arid USGS daily wells fail basic annual rainfall validation (base R² = 0.007, β_logP = +0.024 NS, 62.6% rain-free RpSy, 51.5% pumping-flagged, 71.7% in HUC-2 13). Testing annual timing effects in hyper-arid/arid basins requires dedicated pumping-free monitoring wells, lysimeters, vadose-zone tracers, or multi-week distributed-lag models rather than automated single-recession WTF.",
            ),
        ],
    )

    _add_heading_1(doc, "7. Integrated Hydrological Synthesis, Honest Limitations, and Next Steps")
    _add_bullet(
        doc,
        "Consistent Threshold Physics Connects Storm and Annual Scales: ",
        "Across CONUS rainfall-responsive aquifers, all three expectations now tell a unified physical story without artificial contradictions: pre-storm soil wetness strongly amplifies episodic recharge (Expectation 1: +35% to +213%), longer dry intervals deplete soil moisture and weaken subsequent storm recharge (Expectation 2: −8% to −31%, ~65–68% mediated by SMAP), and when integrated over a water year (Expectation 3), delivering ≥5 mm rainfall in temporally clustered ≤7-day sequences consistently lifts annual recharge (+0.010 to +0.026 per within-well SD) and enhances heavy-storm recharge (+0.016 to +0.017 OLS; +0.023 to +0.045 model-free 2×2 DiD in humid and semi-arid basins)—while order-blind all-day Gini × mean dry interval fails to detect this effect because it conflates storm clustering with dry-day count.",
    )
    _add_bullet(
        doc,
        "Implications Under Climate Intensification (Heavier Storms + Longer Dry Spells): ",
        "In transition climates (dry sub-humid and semi-arid), longer high-PET dry spells sharply erode storm-scale recharge (−27% to −31%) unless intense rainfall arrives in back-to-back synoptic sequences within the ~7-day moisture memory window. Even in humid basins, back-to-back multi-day storm clustering modestly aids heavy-storm recharge, though total annual volume (elasticity +0.944) and cool-season precipitation share (+0.468) remain the dominant controls on annual aquifer replenishment.",
    )
    _add_bullet(
        doc,
        "Operational Value of Satellite Soil Moisture: ",
        "Pre-storm SMAP improves out-of-region recharge prediction across unseen HUC-2 basins (9/14 folds improved on both occurrence AUC and positive within-R²) and adds +160.8 ΔLogLik beyond 14-day rainfall proxies—supporting assimilation of L-band surface and L4 root-zone soil moisture into operational groundwater recharge forecasting.",
    )
    _add_bullet(
        doc,
        "Honest Limitations & Priority Next Steps: ",
        "1) Automated daily linear-MRC WTF cannot isolate annual rainfall timing in unscreened arid/hyper-arid USGS wells (base R² = 0.007; 62.6% rain-free RpSy)—future dryland tests should target verified pumping-free recharge sites, focused ephemeral-channel transmission monitoring, or multi-week distributed-lag models stratified by water-table depth (< 5 m vs. > 15 m); 2) decompose clust_rain_7d by season (cool-season frontal clusters vs. warm-season convective storms) to test whether the positive annual clustering effect concentrates in winter/spring; and 3) extend the validated pipeline to the optional GROW international well archive once acquired.",
    )

    out_docx = out / filename
    doc.save(str(out_docx))
    print(f"[build_docx_report_v3] Saved Version 3 Word report: {out_docx} ({out_docx.stat().st_size / 1e6:.2f} MB)")
    return out_docx


if __name__ == "__main__":
    build_report_v3(AnalysisConfig())
