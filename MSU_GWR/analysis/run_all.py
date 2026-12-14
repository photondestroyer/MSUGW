"""CLI runner and markdown report generator for Stages 1-4."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import pandas as pd

from analysis.config import AnalysisConfig, get_peak_rss_mb
from analysis.io_utils import build_or_load_prism_compact
from analysis.stage1_qc import run_stage1
from analysis.stage2_storms import run_stage2
from analysis.stage3_annual import run_stage3
from analysis.stage4_transfer import run_stage4


def _write_markdown_report(cfg: AnalysisConfig, timings: dict[str, float]) -> Path:
    """Summarize actual observed outputs from Stages 1-4 into analysis_report.md."""
    lines = [
        "# Storm Size, Storm Spacing, and Soil Moisture Controls on Aquifer Recharge",
        "",
        "## Execution Summary",
        f"- Peak process RSS observed: **{get_peak_rss_mb():.1f} MiB**",
        f"- Stage timings (s): `{json.dumps(timings)}`",
        "",
    ]

    s1_path = cfg.out_dir / "stage1_summary.json"
    if s1_path.exists():
        s1 = json.loads(s1_path.read_text(encoding="utf-8"))
        nf = s1["noise_floor_rpsy_rel"]
        lines += [
            "## Stage 1: Signal Check, Lag Window, Noise Floor & QC Flags (485 Wells)",
            f"- Total wells audited (no silent drops): **{s1['n_total_wells']}** "
            f"(clear artifacts: {s1['n_clear_artifact']}, any confounder: {s1['n_any_confounder']}, "
            f"clean wells: {s1['n_total_wells'] - s1['n_any_confounder']})",
            f"- Median usable record: **{s1['median_usable_years']:.1f} yr**; "
            f"SMAP L3E overlap wells (>=30 d): **{s1['n_smap_overlap_wells']}**",
            f"- Baseline-subtracted excess lag P75: **{s1['median_response_duration_p75']:.1f} d**; "
            f"recommended Stage 2 response window: **{s1['recommended_response_window_days']} d**",
            f"- Rain-free RpSy invariance: Spearman `rho = {s1['rain_free_spearman_rho']:.4f}` "
            f"(p = {s1['rain_free_spearman_p']:.3g}); "
            f"P95 noise = **{nf['noise_threshold_rel']:.3f}** x mean daily RpSy "
            f"(empirical span-scaling exponent `alpha = {nf.get('noise_span_alpha', 0.80):.3f}`)",
            "",
        ]

    s2_audit_p = cfg.out_dir / "stage2_audit.json"
    s2_gate_p = cfg.out_dir / "stage2_gate_decision.json"
    s2_2b_p = cfg.out_dir / "stage2_primary_contrasts.csv"
    s2_2a_p = cfg.out_dir / "stage2_total_dry_contrasts.csv"
    if s2_audit_p.exists() and s2_gate_p.exists() and s2_2b_p.exists():
        s2_raw = json.loads(s2_audit_p.read_text(encoding="utf-8"))
        s2a = s2_raw["smap_value_added"]
        med = s2_raw.get("smap_mediation", {})
        gate = json.loads(s2_gate_p.read_text(encoding="utf-8"))
        df_2b = pd.read_csv(s2_2b_p)
        lines += [
            "## Stage 2: Storm-Scale Response (Model 2A Total Dry-Interval & Model 2B +SMAP)",
            f"- Matched complete-case storms (W={s2a['response_window_days']} d): **{s2a['n_storms_matched']:,}** "
            f"(in-support dry interval P10–P90: {s2a['dry_lo_days']:.0f}–{s2a['dry_hi_days']:.0f} d)",
            f"- SMAP value added (Model 2B vs 2A): ΔLogLik = **{s2a['delta_loglik']:.2f}** "
            f"(beyond 14-day rain proxy: **+{s2a['delta_loglik_beyond_p14']:.2f}**), "
            f"AUC {s2a['no_smap_auc']:.4f} -> **{s2a['with_smap_auc']:.4f}**, "
            f"pos within-R2 {s2a['no_smap_pos_within_r2']:.4f} -> **{s2a['with_smap_pos_within_r2']:.4f}**",
            f"- SMAP mediation of Expectation 2 dry-interval effect: **{med.get('pct_dry_effect_mediated_by_smap', float('nan')):.1f}%** "
            f"overall (**{med.get('pct_high_pet_dry_mediated_by_smap', float('nan')):.1f}%** at high PET)",
            f"- Stage 2 -> Stage 3 Gate: **{'PASSED' if gate['passed'] else 'NOT PASSED'}**",
            "",
        ]
        if s2_2a_p.exists():
            df_2a = pd.read_csv(s2_2a_p)
            lines += [
                "### Model 2A (Total Dry-Interval Effect — Primary Test of Expectation 2)",
                "| Contrast | Estimate | 95% HUC-2 CI | Status |",
                "|---|---|---|---|",
            ]
            for _, r in df_2a.iterrows():
                st = "inconclusive (crosses 0)" if r["inconclusive"] else "precise (excludes 0)"
                lines.append(
                    f"| `{r['contrast']}` | {r['estimate']:+.4f} | [{r['ci95_low']:+.4f}, {r['ci95_high']:+.4f}] | {st} |"
                )
            lines.append("")

        lines += [
            "### Model 2B (+SMAP Mediation — Primary Test of Expectation 1)",
            "| Contrast | Estimate | 95% HUC-2 CI | Status |",
            "|---|---|---|---|",
        ]
        for _, r in df_2b.iterrows():
            st = "inconclusive (crosses 0)" if r["inconclusive"] else "precise (excludes 0)"
            lines.append(
                f"| `{r['contrast']}` | {r['estimate']:+.4f} | [{r['ci95_low']:+.4f}, {r['ci95_high']:+.4f}] | {st} |"
            )
        lines.append("")

    s3_st_p = cfg.out_dir / "stage3_status.json"
    s3_eff_p = cfg.out_dir / "stage3_effects.csv"
    if s3_st_p.exists():
        s3s = json.loads(s3_st_p.read_text(encoding="utf-8"))
        lines.append("## Stage 3: Annual Concentration (Gini) & Storm Spacing/Clustering")
        if s3s.get("status") != "completed":
            lines.append(f"- Status: **{s3s.get('status')}**")
        else:
            col = s3s["collinearity"]["overall"]
            lines += [
                f"- Complete/near-complete water-years analyzed: **{s3s['n_water_years_primary']:,}**",
                f"- Gini vs. dry-interval collinearity (within-well): r = **{col['within_r']:.3f}**, "
                f"R2 = {col['within_r2']:.3f}, VIF = **{col['within_vif']:.2f}**",
            ]
            if s3_eff_p.exists():
                dfe = pd.read_csv(s3_eff_p)
                sub = dfe[dfe["effect_name"] == "conc_diff_clustered_minus_isolated"]
                lines += [
                    "",
                    "| Annual Specification (Clustered − Isolated Diff) | WY (Wells) | Estimate | 95% CI | Status |",
                    "|---|---|---|---|---|",
                ]
                for _, r in sub.iterrows():
                    st = "inconclusive (crosses 0)" if r["inconclusive"] else "precise (excludes 0)"
                    lines.append(
                        f"| `{r['spec_name']}` | {int(r['n_water_years']):,} ({int(r['n_wells'])}) | "
                        f"{r['estimate']:+.4f} | [{r['ci95_low']:+.4f}, {r['ci95_high']:+.4f}] | {st} |"
                    )
        lines.append("")

    s4_p = cfg.out_dir / "stage4_summary.json"
    if s4_p.exists():
        s4 = json.loads(s4_p.read_text(encoding="utf-8"))
        val = s4["malakar_port_validation"]
        ext = s4["extension_summary"]
        lines += [
            "## Stage 4: Spatial Transfer & 6,427-Well CONUS Extension",
            f"- Python Malakar MRC/WTF validation (485 wells): median daily r = **{val['median_daily_pearson_r']:.4f}**, "
            f"median 4-day r = **{val['median_4day_pearson_r']:.4f}**",
            f"- Leave-one-HUC2-out CV ({s4['spatial_cv_folds']} folds): median OOS AUC "
            f"{s4['spatial_cv_median_auc_nosmap']:.3f} -> **{s4['spatial_cv_median_auc_smap']:.3f}** (+SMAP)",
        ]
        if not ext.get("skipped", True):
            lines.append(
                f"- Non-Malakar extension (6,427 USGS wells): valid MRC wells = **{ext['n_mrc_valid']:,}**, "
                f"SMAP-era storms = **{ext['n_smap_extension_storms']:,}**, "
                f"annual RpSy water-years = **{ext.get('n_annual_rpsy_wy_non485', 0):,}**, "
                f"dGWL fallback water-years = **{ext['n_gwl_fallback_wy']:,}**"
            )
        lines.append("")

    report_path = cfg.out_dir / "analysis_report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run MSU GWR rainfall-recharge analysis pipeline.")
    parser.add_argument("--stages", nargs="+", type=int, default=[1, 2, 3, 4], choices=[1, 2, 3, 4])
    parser.add_argument("--bootstrap", type=int, default=200)
    parser.add_argument("--force-stage3", action="store_true")
    parser.add_argument("--skip-stage4-extension", action="store_true")
    args = parser.parse_args(argv)

    cfg = AnalysisConfig(bootstrap_reps=args.bootstrap)
    cfg.ensure_dirs()
    build_or_load_prism_compact(cfg)

    timings: dict[str, float] = {}
    s1_summary: dict[str, Any] | None = None
    s2_gate: dict[str, Any] | None = None

    if 1 in args.stages:
        t0 = time.perf_counter()
        s1_summary = run_stage1(cfg)
        timings["stage1_s"] = round(time.perf_counter() - t0, 2)

    if 2 in args.stages:
        if s1_summary is None:
            s1_summary = json.loads((cfg.out_dir / "stage1_summary.json").read_text(encoding="utf-8"))
        t0 = time.perf_counter()
        s2_res = run_stage2(cfg, s1_summary)
        s2_gate = s2_res["gate"]
        timings["stage2_s"] = round(time.perf_counter() - t0, 2)

    if 3 in args.stages:
        if s2_gate is None:
            s2_gate = json.loads((cfg.out_dir / "stage2_gate_decision.json").read_text(encoding="utf-8"))
        t0 = time.perf_counter()
        run_stage3(cfg, s2_gate, force=args.force_stage3)
        timings["stage3_s"] = round(time.perf_counter() - t0, 2)

    if 4 in args.stages:
        if s1_summary is None:
            s1_summary = json.loads((cfg.out_dir / "stage1_summary.json").read_text(encoding="utf-8"))
        t0 = time.perf_counter()
        run_stage4(cfg, s1_summary, run_extension=not args.skip_stage4_extension)
        timings["stage4_s"] = round(time.perf_counter() - t0, 2)

    rpt = _write_markdown_report(cfg, timings)
    print(f"[run_all] Finished stages={args.stages}. Peak RSS={get_peak_rss_mb():.1f} MiB. Report: {rpt}")


if __name__ == "__main__":
    main()
