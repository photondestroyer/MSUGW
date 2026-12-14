"""Stage 2: Storm-scale recharge analysis with pre-storm SMAP & sensitivity suite.

Implements:
- Disjoint storm segmentation & merging across response windows [D_start, D_end + W]
- Duration-scaled rain-free noise floor (empirical power-law scaling by total span)
- Strict UTC pre-storm SMAP alignment (< D_start - 12h UTC, within 72h prior)
- Clean two-step within-well FE spline architecture:
  * Model 2A (Total Dry-Interval Effect, NO SMAP / NO collinear precip_14d):
    primary test of Expectation 2 evaluated strictly at in-support [P10, P90] dry intervals
  * Model 2B (+SMAP Mediation Model, NO collinear precip_14d):
    primary test of Expectation 1 (P80 wet vs P20 dry SM) and SMAP mediation of Expectation 2
- HUC-2 region block bootstrap CIs + well-clustered SEs
- Full 12-specification sensitivity suite and Stage 2 -> Stage 3 gate evaluation.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.anti_leakage import (
    assert_disjoint_storm_windows,
    assert_in_support_contrast,
    assert_strict_prestorm_smap,
    assert_within_well_target,
)
from analysis.config import AnalysisConfig, get_peak_rss_mb
from analysis.io_utils import (
    date_to_prism_start_j2000_sec,
    load_malakar_recharge,
    load_pet_daily,
    load_prism_daily,
    load_smap_l3e,
    load_smap_l4_rootzone,
    load_smap_smos,
    load_well_metadata,
)
from analysis.modeling_utils import (
    FELogitResult,
    FEOLSResult,
    SplineSpec,
    fit_fe_logit,
    fit_fe_ols,
    fit_rcs_spec,
    predict_fe_logit_within,
    transform_rcs,
)


def _season_from_month(m: int) -> str:
    if m in (12, 1, 2):
        return "DJF"
    if m in (3, 4, 5):
        return "MAM"
    if m in (6, 7, 8):
        return "JJA"
    return "SON"


def _compute_empirical_percentiles(
    vals: np.ndarray,
    valid_mask: np.ndarray,
    compute_causal: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute full-record and optional O(m log m) causal expanding percentiles in [0, 1].

    Uses only soil moisture magnitudes (zero access to target recharge RpSy).
    """
    n = len(vals)
    full_pct = np.full(n, np.nan, dtype=np.float32)
    causal_pct = np.full(n, np.nan, dtype=np.float32)
    idx = np.where(valid_mask)[0]
    m = len(idx)
    if m == 0:
        return full_pct, causal_pct

    v = vals[idx].astype(np.float64)
    order = np.argsort(v, kind="mergesort")
    ranks = np.empty(m, dtype=np.float64)
    ranks[order] = (np.arange(m, dtype=np.float64) + 0.5) / float(m)
    full_pct[idx] = ranks.astype(np.float32)

    if not compute_causal:
        return full_pct, causal_pct

    # Exact O(m log m) causal expanding rank via coordinate-compressed Fenwick tree
    _, inv = np.unique(v, return_inverse=True)
    u = int(inv.max()) + 1
    bit = [0] * (u + 1)
    freq = [0] * (u + 1)

    for k in range(m):
        rk = int(inv[k]) + 1
        if k >= 10:
            less = 0
            p = rk - 1
            while p > 0:
                less += bit[p]
                p -= p & -p
            eq = freq[rk]
            causal_pct[idx[k]] = np.float32((less + 0.5 * eq) / float(k))
        freq[rk] += 1
        p = rk
        while p <= u:
            bit[p] += 1
            p += p & -p

    return full_pct, causal_pct


def extract_storms_for_wells(
    well_meta_sub: pd.DataFrame,
    target_dates: np.ndarray,
    target_rpsy_mm: np.ndarray,
    ppt_dates: np.ndarray,
    ppt_mm: np.ndarray,
    pet_dates: np.ndarray,
    pet_mm: np.ndarray,
    sm_source: str,
    sm_data: dict[str, np.ndarray],
    mean_daily_rpsy_mm: np.ndarray,
    noise_threshold_rel: float,
    win_days: int,
    storm_thresh_mm: float,
    cfg: AnalysisConfig,
    overlap_start: np.datetime64 | None = None,
    overlap_end: np.datetime64 | None = None,
    qual_rec_only: bool = False,
    compute_causal: bool = False,
    noise_span_alpha: float = 0.80,
    noise_ref_span: float | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Build disjoint storm event table with zero-leakage pre-storm SMAP alignment.

    `noise_ref_span` is the block length (days) at which `noise_threshold_rel` was
    calibrated in Stage 1 (W_rec + 1); defaults to `win_days + 1`.
    """
    t_dates = target_dates
    if overlap_start is not None or overlap_end is not None:
        m_win = np.ones(len(t_dates), dtype=bool)
        if overlap_start is not None:
            m_win &= t_dates >= overlap_start
        if overlap_end is not None:
            m_win &= t_dates <= overlap_end
        col_slice = np.where(m_win)[0]
        t_dates = t_dates[col_slice]
        rpsy_sub = target_rpsy_mm[:, col_slice]
    else:
        rpsy_sub = target_rpsy_mm

    n_w, n_t = rpsy_sub.shape
    ppt_map = {d: i for i, d in enumerate(ppt_dates)}
    pet_map = {d: i for i, d in enumerate(pet_dates)}
    p_cols = np.array([ppt_map.get(d, -1) for d in t_dates], dtype=np.int64)
    e_cols = np.array([pet_map.get(d, -1) for d in t_dates], dtype=np.int64)
    vp = p_cols >= 0
    ve = e_cols >= 0

    storm_start_j2000_grid = date_to_prism_start_j2000_sec(t_dates)
    months_grid = pd.to_datetime(t_dates.astype(str)).month.to_numpy(dtype=np.int32)

    if sm_source in ("l3e", "smos"):
        if sm_source == "l3e":
            tm_pair = [sm_data["time_am"], sm_data["time_pm"]]
            val_pair = [sm_data["sm_am"], sm_data["sm_pm"]]
            rec_pair = [sm_data["qual_rec_am"], sm_data["qual_rec_pm"]]
        else:
            tm_pair = [
                sm_data["smap_time_am"],
                sm_data["smap_time_pm"],
                sm_data["smos_time_am"],
                sm_data["smos_time_pm"],
            ]
            val_pair = [
                sm_data["smap_sm_am"],
                sm_data["smap_sm_pm"],
                sm_data["smos_sm_am"],
                sm_data["smos_sm_pm"],
            ]
            rec_pair = [
                sm_data["smap_qual_rec_am"],
                sm_data["smap_qual_rec_pm"],
                sm_data["smos_qual_rec_am"],
                sm_data["smos_qual_rec_pm"],
            ]
    elif sm_source == "l4":
        l4_end_j2000 = sm_data["end_j2000"]
        l4_sm = sm_data["sm_rootzone"]
    else:
        raise ValueError(f"Unsupported sm_source={sm_source}")

    rows: list[dict[str, Any]] = []
    audit = {
        "n_raw_episodes": 0,
        "n_merged_events": 0,
        "n_dropped_incomplete_rpsy_or_ppt": 0,
        "n_retained_events": 0,
    }
    base_span = float(noise_ref_span) if noise_ref_span is not None else float(win_days + 1)
    lead = int(cfg.response_lead_days)

    for i in range(n_w):
        mu_r = float(mean_daily_rpsy_mm[i])
        if not np.isfinite(mu_r) or mu_r <= 0.0:
            continue
        meta_i = well_meta_sub.iloc[i]
        w_idx = int(meta_i["well_idx"])
        site_no = str(meta_i["site_no"])
        huc2 = str(meta_i["huc2"])
        arid_cls = int(meta_i["aridity_class"])
        arid_lbl = str(meta_i["aridity_label"])
        arid_idx = float(meta_i["aridity_index"])
        log_arid = float(np.log(np.clip(arid_idx, 0.05, 5.0))) if np.isfinite(arid_idx) else 0.0

        r_row = rpsy_sub[i].astype(np.float64)
        p_row = np.full(n_t, np.nan, dtype=np.float64)
        p_row[vp] = ppt_mm[i, p_cols[vp]]
        e_row = np.full(n_t, np.nan, dtype=np.float64)
        e_row[ve] = pet_mm[i, e_cols[ve]]

        if sm_source in ("l3e", "smos"):
            t_all = np.concatenate([arr[i] for arr in tm_pair])
            s_all = np.concatenate([arr[i] for arr in val_pair])
            q_all = np.concatenate([arr[i] for arr in rec_pair])
            ok = np.isfinite(t_all) & np.isfinite(s_all)
            if qual_rec_only:
                ok &= q_all
            t_ok = t_all[ok]
            s_ok = s_all[ok]
            q_ok = q_all[ok]
            if len(t_ok) > 0:
                ord_t = np.argsort(t_ok, kind="mergesort")
                t_ok = t_ok[ord_t]
                s_ok = s_ok[ord_t]
                q_ok = q_ok[ord_t]
                pct_full, pct_causal = _compute_empirical_percentiles(
                    s_ok, np.ones(len(s_ok), dtype=bool), compute_causal=compute_causal
                )
            else:
                pct_full = np.array([], dtype=np.float32)
                pct_causal = np.array([], dtype=np.float32)
        else:
            s_raw = l4_sm[i]
            ok = np.isfinite(s_raw)
            t_ok = l4_end_j2000[ok]
            s_ok = s_raw[ok]
            q_ok = np.ones(len(t_ok), dtype=bool)
            if len(t_ok) > 0:
                pct_full, pct_causal = _compute_empirical_percentiles(
                    s_ok, np.ones(len(s_ok), dtype=bool), compute_causal=compute_causal
                )
            else:
                pct_full = np.array([], dtype=np.float32)
                pct_causal = np.array([], dtype=np.float32)

        wet = np.isfinite(p_row) & (p_row >= storm_thresh_mm)
        if not np.any(wet):
            continue
        padded = np.concatenate(([False], wet, [False]))
        ep_starts = np.where(~padded[:-1] & padded[1:])[0]
        ep_ends = np.where(padded[:-1] & ~padded[1:])[0] - 1
        audit["n_raw_episodes"] += len(ep_starts)

        # Merge storms whose response windows [s - lead, e + win_days] overlap
        merged_starts: list[int] = [int(ep_starts[0])]
        merged_ends: list[int] = [int(ep_ends[0])]
        for s_next, e_next in zip(ep_starts[1:], ep_ends[1:]):
            if int(s_next) - lead <= merged_ends[-1] + win_days:
                merged_ends[-1] = int(e_next)
            else:
                merged_starts.append(int(s_next))
                merged_ends.append(int(e_next))
        audit["n_merged_events"] += len(merged_starts)

        for k, (st, en) in enumerate(zip(merged_starts, merged_ends)):
            win_start = st - lead
            win_end = en + win_days
            if win_end >= n_t or win_start < 0:
                audit["n_dropped_incomplete_rpsy_or_ppt"] += 1
                continue
            r_seg = r_row[win_start : win_end + 1]
            p_seg = p_row[st : en + 1]
            if not np.all(np.isfinite(r_seg)) or not np.all(np.isfinite(p_seg)):
                audit["n_dropped_incomplete_rpsy_or_ppt"] += 1
                continue

            storm_depth_mm = float(np.sum(p_seg))
            if storm_depth_mm < storm_thresh_mm:
                continue
            rpsy_ev_mm = float(np.sum(r_seg))
            rel_rpsy = rpsy_ev_mm / mu_r
            dur_days = int(en - st + 1)
            wet_days = int(np.sum(p_seg >= storm_thresh_mm))
            total_span = float(lead + dur_days + win_days)

            # Duration-scaled rain-free noise threshold eliminates multi-day noise bias
            eff_noise = noise_threshold_rel * ((total_span / base_span) ** noise_span_alpha)
            responded = 1 if rel_rpsy > eff_noise else 0
            responded_fixed = 1 if rel_rpsy > noise_threshold_rel else 0

            # First event has no observed predecessor in the (possibly sliced) record: leave NaN
            dry_int = float(st - merged_ends[k - 1] - 1) if k > 0 else float("nan")

            p14_lo = max(0, st - cfg.precip_pre_window_days)
            p14_slice = p_row[p14_lo:st]
            precip_14d = float(np.nansum(p14_slice)) if np.any(np.isfinite(p14_slice)) else np.nan

            e7_lo = max(0, st - cfg.pet_pre_window_days)
            e7_slice = e_row[e7_lo:st]
            pet_7d = float(np.nanmean(e7_slice)) if np.any(np.isfinite(e7_slice)) else np.nan

            # Pre-storm SMAP match strictly BEFORE D_start - 12:00 UTC
            t_cut = float(storm_start_j2000_grid[st])
            sm_val = np.nan
            sm_pct = np.nan
            sm_pct_c = np.nan
            sm_t_j2000 = np.nan
            sm_lead_d = np.nan
            sm_rec = False

            if len(t_ok) > 0:
                if sm_source == "l4":
                    pos = int(np.searchsorted(t_ok, t_cut, side="right")) - 1
                    if pos >= 0 and (t_cut - t_ok[pos]) <= cfg.prestorm_lookback_sec:
                        sm_val = float(s_ok[pos])
                        sm_pct = float(pct_full[pos])
                        sm_pct_c = float(pct_causal[pos])
                        sm_t_j2000 = float(min(t_ok[pos], t_cut - 1.0))
                        sm_lead_d = float((t_cut - sm_t_j2000) / 86400.0)
                        sm_rec = True
                else:
                    pos = int(np.searchsorted(t_ok, t_cut, side="left")) - 1
                    if pos >= 0 and (t_cut - t_ok[pos]) <= cfg.prestorm_lookback_sec:
                        sm_val = float(s_ok[pos])
                        sm_pct = float(pct_full[pos])
                        sm_pct_c = float(pct_causal[pos])
                        sm_t_j2000 = float(t_ok[pos])
                        sm_lead_d = float((t_cut - sm_t_j2000) / 86400.0)
                        sm_rec = bool(q_ok[pos])

            audit["n_retained_events"] += 1
            rows.append(
                {
                    "well_idx": w_idx,
                    "site_no": site_no,
                    "huc2": huc2,
                    "aridity_class": arid_cls,
                    "aridity_label": arid_lbl,
                    "aridity_index": arid_idx,
                    "log_aridity": log_arid,
                    "start_idx": st,
                    "end_idx": en,
                    "win_start_idx": win_start,
                    "win_end_idx": win_end,
                    "start_date": str(t_dates[st]),
                    "season": _season_from_month(int(months_grid[st])),
                    "storm_start_j2000": t_cut,
                    "storm_depth_mm": storm_depth_mm,
                    "duration_days": dur_days,
                    "wet_days": wet_days,
                    "dry_interval_days": dry_int,
                    "precip_14d_mm": precip_14d,
                    "pet_pre7d_mm": pet_7d,
                    "rpsy_event_mm": rpsy_ev_mm,
                    "rel_rpsy": rel_rpsy,
                    "responded": responded,
                    "responded_fixed": responded_fixed,
                    "sm_raw": sm_val,
                    "sm_pct": sm_pct,
                    "sm_pct_causal": sm_pct_c,
                    "sm_time_j2000": sm_t_j2000,
                    "sm_lead_days": sm_lead_d,
                    "sm_qual_recommended": sm_rec,
                }
            )

    df = pd.DataFrame(rows)
    if not df.empty:
        assert_disjoint_storm_windows(df)
        assert_strict_prestorm_smap(
            df["storm_start_j2000"].to_numpy(dtype=np.float64),
            df["sm_time_j2000"].to_numpy(dtype=np.float64),
            cfg.prestorm_lookback_sec,
        )
        assert_within_well_target(df, "rel_rpsy")
    return df, audit


@dataclass
class Stage2ModelBundle:
    """Container for fitted Stage 2 splines, two-part regressions, and contrasts."""

    include_smap: bool
    include_p14: bool
    sm_col: str
    knots: dict[str, SplineSpec]
    pet_center: float
    pet_scale: float
    dry_lo_days: float
    dry_hi_days: float
    feature_names: list[str]
    logit_res: FELogitResult
    ols_res: FEOLSResult
    smearing_factor: float
    contrasts: dict[str, float]


def _get_in_support_dry_bounds(dry_vals: np.ndarray) -> tuple[float, float]:
    """Return strictly in-support [P10, P90] dry-interval bounds (guarded against ties)."""
    dv = np.asarray(dry_vals, dtype=np.float64)
    dv = dv[np.isfinite(dv)]
    lo = float(np.percentile(dv, 10.0))
    hi = float(np.percentile(dv, 90.0))
    if hi <= lo + 1e-6:
        lo = float(np.min(dv))
        hi = float(np.max(dv))
    assert_in_support_contrast(dv, lo, hi, "dry_interval_days")
    return lo, hi


def _build_stage2_design(
    df: pd.DataFrame,
    knots: dict[str, SplineSpec],
    pet_center: float,
    pet_scale: float,
    include_smap: bool,
    sm_col: str,
    include_p14: bool = False,
) -> tuple[np.ndarray, list[str]]:
    """Build Stage 2 design matrix deterministically from pre-fitted training specs."""
    log_depth = np.log1p(df["storm_depth_mm"].to_numpy(dtype=np.float64))
    log_dry = np.log1p(df["dry_interval_days"].to_numpy(dtype=np.float64))
    log_dur = np.log1p(df["duration_days"].to_numpy(dtype=np.float64))
    z_pet = (df["pet_pre7d_mm"].to_numpy(dtype=np.float64) - pet_center) / pet_scale
    log_arid = df["log_aridity"].to_numpy(dtype=np.float64)

    b_depth, n_depth = transform_rcs(log_depth, knots["depth"])
    b_dry, n_dry = transform_rcs(log_dry, knots["dry"])
    z_dry = (log_dry - knots["dry"].center) / knots["dry"].scale

    season = df["season"].astype(str).to_numpy()
    s_mam = (season == "MAM").astype(np.float64)
    s_jja = (season == "JJA").astype(np.float64)
    s_son = (season == "SON").astype(np.float64)

    cols = [
        b_depth,
        b_dry,
        np.column_stack(
            [
                z_pet,
                log_dur,
                z_dry * z_pet,
                z_dry * log_arid,
                s_mam,
                s_jja,
                s_son,
            ]
        ),
    ]
    names = (
        n_depth
        + n_dry
        + [
            "z_pet",
            "log_dur",
            "dry_x_pet",
            "dry_x_aridity",
            "season_MAM",
            "season_JJA",
            "season_SON",
        ]
    )

    if include_p14:
        log_p14 = np.log1p(df["precip_14d_mm"].to_numpy(dtype=np.float64))
        cols.append(log_p14[:, None])
        names = names + ["log_p14"]

    if include_smap:
        sm_vals = df[sm_col].to_numpy(dtype=np.float64)
        b_sm, n_sm = transform_rcs(sm_vals, knots["sm"])
        sm_lead = df["sm_lead_days"].to_numpy(dtype=np.float64)
        cols.append(b_sm)
        cols.append(np.column_stack([sm_vals * log_arid, sm_lead]))
        names = names + n_sm + ["sm_x_aridity", "sm_lead_days"]

    return np.hstack(cols), names


def _predict_bundle_expected(
    bundle: Stage2ModelBundle,
    df: pd.DataFrame,
    group_codes: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (P(resp), E[log(Y)|resp], E[rel_rpsy]) keeping well FE fixed."""
    X, _ = _build_stage2_design(
        df,
        bundle.knots,
        bundle.pet_center,
        bundle.pet_scale,
        bundle.include_smap,
        bundle.sm_col,
        include_p14=bundle.include_p14,
    )
    prob = predict_fe_logit_within(bundle.logit_res, X, group_codes)
    g_map = {gid: i for i, gid in enumerate(bundle.ols_res.group_ids)}
    alpha_y = np.array(
        [bundle.ols_res.alpha_by_group[g_map[gc]] if gc in g_map else 0.0 for gc in group_codes],
        dtype=np.float64,
    )
    log_mag = alpha_y + X @ bundle.ols_res.beta
    exp_y = prob * np.exp(np.clip(log_mag, -15.0, 10.0)) * bundle.smearing_factor
    return prob, log_mag, exp_y


def _sigmoid_vec(eta: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(eta, -30.0, 30.0)))


def _eval_contrasts_from_matrices(
    beta_logit: np.ndarray,
    alpha_logit: np.ndarray,
    beta_ols: np.ndarray,
    alpha_ols: np.ndarray,
    smearing: float,
    g_codes: np.ndarray,
    X_pairs: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray | None]],
    logit_g_ids: np.ndarray,
    ols_g_ids: np.ndarray,
) -> dict[str, float]:
    """Evaluate all counterfactual contrasts (absolute & proportional %) from precomputed X."""
    l_map = {int(gid): i for i, gid in enumerate(logit_g_ids)}
    o_map = {int(gid): i for i, gid in enumerate(ols_g_ids)}
    alpha_p = np.array(
        [alpha_logit[l_map[int(gc)]] if int(gc) in l_map else 0.0 for gc in g_codes],
        dtype=np.float64,
    )
    alpha_m = np.array(
        [alpha_ols[o_map[int(gc)]] if int(gc) in o_map else 0.0 for gc in g_codes],
        dtype=np.float64,
    )
    # Wells without a fitted intercept in either part have no identified baseline; leave them out
    fitted = np.array([int(gc) in l_map and int(gc) in o_map for gc in g_codes], dtype=bool)

    out: dict[str, float] = {}
    for base_name, (X_hi, X_lo, sub_mask) in X_pairs.items():
        sub_mask = fitted if sub_mask is None else (sub_mask & fitted)
        if int(np.sum(sub_mask)) < 10:
            if base_name in ("sm_wet_vs_dry_humid", "sm_wet_vs_dry_nonhumid"):
                out[f"{base_name}_dey"] = float("nan")
                out[f"{base_name}_dprob"] = float("nan")
                out[f"{base_name}_pct_ey"] = float("nan")
            continue
        ap = alpha_p[sub_mask]
        am = alpha_m[sub_mask]
        Xh = X_hi[sub_mask]
        Xl = X_lo[sub_mask]

        p_hi = _sigmoid_vec(ap + Xh @ beta_logit)
        p_lo = _sigmoid_vec(ap + Xl @ beta_logit)
        m_hi = am + Xh @ beta_ols
        m_lo = am + Xl @ beta_ols
        y_hi = p_hi * np.exp(np.clip(m_hi, -15.0, 10.0)) * smearing
        y_lo = p_lo * np.exp(np.clip(m_lo, -15.0, 10.0)) * smearing

        mean_y_hi = float(np.mean(y_hi))
        mean_y_lo = float(np.mean(y_lo))
        dp = float(np.mean(p_hi - p_lo))
        dm = float(np.mean(m_hi - m_lo))
        dy = mean_y_hi - mean_y_lo
        pct_ey = 100.0 * dy / max(mean_y_lo, 1e-9)

        if base_name in ("sm_wet_vs_dry_humid", "sm_wet_vs_dry_nonhumid"):
            out[f"{base_name}_dey"] = dy
            out[f"{base_name}_dprob"] = dp
            out[f"{base_name}_pct_ey"] = pct_ey
        else:
            out[f"{base_name}_dprob"] = dp
            out[f"{base_name}_dlogmag"] = dm
            out[f"{base_name}_dey"] = dy
            out[f"{base_name}_pct_ey"] = pct_ey
    return out


def _build_contrast_matrices(
    df: pd.DataFrame,
    knots: dict[str, SplineSpec],
    pet_center: float,
    pet_scale: float,
    include_smap: bool,
    include_p14: bool,
    sm_col: str,
    dry_lo: float,
    dry_hi: float,
) -> dict[str, tuple[np.ndarray, np.ndarray, np.ndarray | None]]:
    """Build strictly in-support counterfactual design matrix pairs once per dataset."""
    p25_d, p75_d = np.percentile(df["storm_depth_mm"].to_numpy(), [25.0, 75.0])
    p20_pet, p80_pet = np.percentile(df["pet_pre7d_mm"].to_numpy(), [20.0, 80.0])
    assert_in_support_contrast(df["storm_depth_mm"].to_numpy(), float(p25_d), float(p75_d), "storm_depth_mm")
    assert_in_support_contrast(df["dry_interval_days"].to_numpy(), dry_lo, dry_hi, "dry_interval_days")

    def _make_cf(mods: dict[str, float]) -> np.ndarray:
        d_cf = df.copy()
        for k, v in mods.items():
            d_cf[k] = v
        Xm, _ = _build_stage2_design(
            d_cf, knots, pet_center, pet_scale, include_smap, sm_col, include_p14=include_p14
        )
        return Xm

    X_pairs: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray | None]] = {
        "storm_p75_vs_p25": (
            _make_cf({"storm_depth_mm": float(p75_d)}),
            _make_cf({"storm_depth_mm": float(p25_d)}),
            None,
        ),
        "dry_p90_vs_p10": (
            _make_cf({"dry_interval_days": dry_hi}),
            _make_cf({"dry_interval_days": dry_lo}),
            None,
        ),
        "dry_p90_vs_p10_high_pet": (
            _make_cf({"dry_interval_days": dry_hi, "pet_pre7d_mm": float(p80_pet)}),
            _make_cf({"dry_interval_days": dry_lo, "pet_pre7d_mm": float(p80_pet)}),
            None,
        ),
        "dry_p90_vs_p10_low_pet": (
            _make_cf({"dry_interval_days": dry_hi, "pet_pre7d_mm": float(p20_pet)}),
            _make_cf({"dry_interval_days": dry_lo, "pet_pre7d_mm": float(p20_pet)}),
            None,
        ),
    }

    if include_smap:
        assert_in_support_contrast(df[sm_col].to_numpy(), 0.20, 0.80, sm_col)
        humid_m = df["aridity_class"].to_numpy() == 5
        nonhumid_m = df["aridity_class"].to_numpy() < 5
        X_sm_hi = _make_cf({sm_col: 0.80})
        X_sm_lo = _make_cf({sm_col: 0.20})
        X_pairs["sm_wet80_vs_dry20"] = (X_sm_hi, X_sm_lo, None)
        X_pairs["sm_wet_vs_dry_humid"] = (X_sm_hi, X_sm_lo, humid_m)
        X_pairs["sm_wet_vs_dry_nonhumid"] = (X_sm_hi, X_sm_lo, nonhumid_m)

    return X_pairs


def fit_two_part_stage2_model(
    df: pd.DataFrame,
    cfg: AnalysisConfig,
    include_smap: bool = True,
    include_p14: bool = False,
    sm_col: str = "sm_pct",
    pre_knots: dict[str, SplineSpec] | None = None,
    pre_pet_stats: tuple[float, float] | None = None,
    group_col: str = "well_idx",
) -> Stage2ModelBundle:
    """Fit the Stage 2 two-part within-well FE spline model strictly on df."""
    if pre_knots is None:
        knots = {
            "depth": fit_rcs_spec(np.log1p(df["storm_depth_mm"].to_numpy()), "depth", cfg.spline_df),
            "dry": fit_rcs_spec(np.log1p(df["dry_interval_days"].to_numpy()), "dry", cfg.spline_df),
        }
        if include_smap:
            knots["sm"] = fit_rcs_spec(df[sm_col].to_numpy(), "sm", cfg.spline_df)
    else:
        knots = pre_knots

    if pre_pet_stats is None:
        p_vals = df["pet_pre7d_mm"].to_numpy(dtype=np.float64)
        pet_center = float(np.mean(p_vals))
        pet_scale = float(np.std(p_vals)) or 1.0
    else:
        pet_center, pet_scale = pre_pet_stats

    dry_lo, dry_hi = _get_in_support_dry_bounds(df["dry_interval_days"].to_numpy())

    X, feat_names = _build_stage2_design(
        df, knots, pet_center, pet_scale, include_smap, sm_col, include_p14=include_p14
    )
    y_resp = df["responded"].to_numpy(dtype=np.float64)
    g_codes = df[group_col].to_numpy(dtype=np.int64)

    logit_res = fit_fe_logit(
        X, y_resp, g_codes, feat_names, l2_slope_penalty=cfg.logit_l2_slope_penalty
    )

    pos_mask = (df["responded"].to_numpy() == 1) & (df["rel_rpsy"].to_numpy() > 0.0)
    X_pos = X[pos_mask]
    y_pos = np.log(df.loc[pos_mask, "rel_rpsy"].to_numpy(dtype=np.float64))
    g_pos = g_codes[pos_mask]
    ols_res = fit_fe_ols(X_pos, y_pos, g_pos, feat_names)

    smearing = 1.0
    if len(ols_res.group_ids) > 0:
        g_map = {gid: i for i, gid in enumerate(ols_res.group_ids)}
        in_fit = np.array([gc in g_map for gc in g_pos])
        if np.any(in_fit):
            a_vec = np.array([ols_res.alpha_by_group[g_map[gc]] for gc in g_pos[in_fit]])
            resid_pos = y_pos[in_fit] - (a_vec + X_pos[in_fit] @ ols_res.beta)
            smearing = float(np.mean(np.exp(np.clip(resid_pos, -5.0, 5.0))))

    X_pairs = _build_contrast_matrices(
        df, knots, pet_center, pet_scale, include_smap, include_p14, sm_col, dry_lo, dry_hi
    )
    contrasts = _eval_contrasts_from_matrices(
        logit_res.beta,
        logit_res.alpha_by_group,
        ols_res.beta,
        ols_res.alpha_by_group,
        smearing,
        g_codes,
        X_pairs,
        logit_res.group_ids,
        ols_res.group_ids,
    )

    return Stage2ModelBundle(
        include_smap=include_smap,
        include_p14=include_p14,
        sm_col=sm_col,
        knots=knots,
        pet_center=pet_center,
        pet_scale=pet_scale,
        dry_lo_days=dry_lo,
        dry_hi_days=dry_hi,
        feature_names=feat_names,
        logit_res=logit_res,
        ols_res=ols_res,
        smearing_factor=smearing,
        contrasts=contrasts,
    )


def bootstrap_stage2_contrasts(
    df: pd.DataFrame,
    cfg: AnalysisConfig,
    point_bundle: Stage2ModelBundle,
    sm_col: str = "sm_pct",
    reps: int | None = None,
) -> pd.DataFrame:
    """Compute HUC-2 region block-bootstrap 95% CIs using precomputed counterfactual matrices."""
    b_reps = cfg.bootstrap_reps if reps is None else reps
    rng = np.random.default_rng(cfg.seed)

    X_base, feat_names = _build_stage2_design(
        df,
        point_bundle.knots,
        point_bundle.pet_center,
        point_bundle.pet_scale,
        point_bundle.include_smap,
        sm_col,
        include_p14=point_bundle.include_p14,
    )
    y_resp = df["responded"].to_numpy(dtype=np.float64)
    rel_y = df["rel_rpsy"].to_numpy(dtype=np.float64)
    pos_all = (y_resp == 1.0) & (rel_y > 0.0)
    log_y_all = np.where(pos_all, np.log(np.maximum(rel_y, 1e-12)), 0.0)

    X_pairs = _build_contrast_matrices(
        df,
        point_bundle.knots,
        point_bundle.pet_center,
        point_bundle.pet_scale,
        point_bundle.include_smap,
        point_bundle.include_p14,
        sm_col,
        point_bundle.dry_lo_days,
        point_bundle.dry_hi_days,
    )

    regions = sorted(df["huc2"].astype(str).unique())
    n_reg = len(regions)
    reg_indices = {r: np.where(df["huc2"].astype(str).to_numpy() == r)[0] for r in regions}

    contrast_names = list(point_bundle.contrasts.keys())
    boot_vals: dict[str, list[float]] = {k: [] for k in contrast_names}

    max_w = int(df["well_idx"].max()) + 1
    well_arr = df["well_idx"].to_numpy(dtype=np.int64)
    beta_l_init = point_bundle.logit_res.beta

    for _ in range(b_reps):
        drawn_regs = rng.choice(regions, size=n_reg, replace=True)
        idx_list = []
        boot_w_list = []
        for rep_slot, reg in enumerate(drawn_regs):
            r_idx = reg_indices[reg]
            idx_list.append(r_idx)
            boot_w_list.append(well_arr[r_idx] + rep_slot * max_w)
        all_idx = np.concatenate(idx_list)
        gb = np.concatenate(boot_w_list)

        try:
            Xb = X_base[all_idx]
            yb = y_resp[all_idx]
            l_res = fit_fe_logit(
                Xb,
                yb,
                gb,
                feat_names,
                l2_slope_penalty=cfg.logit_l2_slope_penalty,
                beta_init=beta_l_init,
            )
            pm = pos_all[all_idx]
            Xp = Xb[pm]
            yp = log_y_all[all_idx][pm]
            gp = gb[pm]
            o_res = fit_fe_ols(Xp, yp, gp, feat_names)

            smear = 1.0
            if len(o_res.group_ids) > 0:
                g_map = {int(gid): i for i, gid in enumerate(o_res.group_ids)}
                in_fit = np.array([int(gc) in g_map for gc in gp])
                if np.any(in_fit):
                    a_vec = np.array([o_res.alpha_by_group[g_map[int(gc)]] for gc in gp[in_fit]])
                    resid_p = yp[in_fit] - (a_vec + Xp[in_fit] @ o_res.beta)
                    smear = float(np.mean(np.exp(np.clip(resid_p, -5.0, 5.0))))

            X_pairs_b = {
                cname: (
                    Xh[all_idx],
                    Xl[all_idx],
                    None if smask is None else smask[all_idx],
                )
                for cname, (Xh, Xl, smask) in X_pairs.items()
            }
            c_b = _eval_contrasts_from_matrices(
                l_res.beta,
                l_res.alpha_by_group,
                o_res.beta,
                o_res.alpha_by_group,
                smear,
                gb,
                X_pairs_b,
                l_res.group_ids,
                o_res.group_ids,
            )
            for k in contrast_names:
                boot_vals[k].append(c_b.get(k, float("nan")))
        except Exception:
            for k in contrast_names:
                boot_vals[k].append(float("nan"))

    rows = []
    for k in contrast_names:
        est = float(point_bundle.contrasts[k])
        arr = np.asarray(boot_vals[k], dtype=np.float64)
        arr = arr[np.isfinite(arr)]
        if len(arr) >= 20:
            lo, hi = np.percentile(arr, [2.5, 97.5])
            se = float(np.std(arr, ddof=1))
            inconc = bool(lo <= 0.0 <= hi)
        else:
            lo, hi, se, inconc = float("nan"), float("nan"), float("nan"), True
        rows.append(
            {
                "contrast": k,
                "estimate": est,
                "boot_se": se,
                "ci95_low": float(lo),
                "ci95_high": float(hi),
                "n_boot_valid": int(len(arr)),
                "inconclusive": inconc,
                "dry_lo_days": point_bundle.dry_lo_days,
                "dry_hi_days": point_bundle.dry_hi_days,
            }
        )
    return pd.DataFrame(rows)


def _prepare_complete_stage2(df_raw: pd.DataFrame, sm_col: str = "sm_pct") -> pd.DataFrame:
    """Filter strictly to rows with finite covariates/target."""
    req = [
        "storm_depth_mm",
        "dry_interval_days",
        "precip_14d_mm",
        "pet_pre7d_mm",
        "duration_days",
        "rel_rpsy",
        sm_col,
        "sm_lead_days",
    ]
    mask = np.ones(len(df_raw), dtype=bool)
    for c in req:
        mask &= np.isfinite(df_raw[c].to_numpy(dtype=np.float64))
    return df_raw.loc[mask].copy().reset_index(drop=True)


def _compute_response_curves(
    bundle: Stage2ModelBundle, df: pd.DataFrame
) -> pd.DataFrame:
    """Compute partial response curves over storm depth across dry/wet SM & dry/humid aridity."""
    d_grid = np.geomspace(
        float(np.percentile(df["storm_depth_mm"], 5)),
        float(np.percentile(df["storm_depth_mm"], 95)),
        12,
    )
    rows = []
    for arid_grp, mask in [
        ("all_wells", np.ones(len(df), dtype=bool)),
        ("humid", df["aridity_class"].to_numpy() == 5),
        ("non_humid", df["aridity_class"].to_numpy() < 5),
    ]:
        sub = df.loc[mask]
        if len(sub) < 25:
            continue
        gc = sub["well_idx"].to_numpy(dtype=np.int64)
        for sm_label, sm_val in [("dry_p20", 0.20), ("wet_p80", 0.80)]:
            for d_mm in d_grid:
                d_cf = sub.copy()
                d_cf["storm_depth_mm"] = float(d_mm)
                d_cf[bundle.sm_col] = float(sm_val)
                p, _lm, ey = _predict_bundle_expected(bundle, d_cf, gc)
                rows.append(
                    {
                        "aridity_group": arid_grp,
                        "sm_regime": sm_label,
                        "storm_depth_mm": float(d_mm),
                        "mean_prob_response": float(np.mean(p)),
                        "mean_expected_rel_rpsy": float(np.mean(ey)),
                        "n_storms": int(len(sub)),
                    }
                )
    return pd.DataFrame(rows)


def _plot_stage2_figures(
    cfg: AnalysisConfig,
    curves_df: pd.DataFrame,
    sens_df: pd.DataFrame,
    smap_compare: dict[str, Any],
) -> None:
    """Generate the three Stage 2 figures."""
    if not curves_df.empty:
        groups = [g for g in ("all_wells", "humid", "non_humid") if g in curves_df["aridity_group"].values]
        fig, axes = plt.subplots(1, len(groups), figsize=(4.8 * len(groups), 4.3), sharey=False)
        if len(groups) == 1:
            axes = [axes]
        for ax, grp in zip(axes, groups):
            sub_g = curves_df[curves_df["aridity_group"] == grp]
            for reg, col, lbl in [
                ("dry_p20", "#d95f02", "Dry pre-storm SM (P20)"),
                ("wet_p80", "#1b9e77", "Wet pre-storm SM (P80)"),
            ]:
                sr = sub_g[sub_g["sm_regime"] == reg]
                ax.plot(sr["storm_depth_mm"], sr["mean_expected_rel_rpsy"], marker="o", ms=3.5, color=col, label=lbl)
            ax.set_xscale("log")
            ax.set_xlabel("Storm depth (mm)")
            ax.set_ylabel("Expected relative RpSy")
            ax.set_title(f"{grp} (n={int(sub_g['n_storms'].iloc[0]):,} storms)")
            ax.grid(alpha=0.25)
            ax.legend(frameon=False, fontsize=8)
        fig.suptitle("Stage 2 Storm Response Curves by Pre-Storm SMAP Soil Moisture", fontsize=11)
        fig.tight_layout()
        fig.savefig(cfg.fig_dir / "fig_stage2_response_curves.png", dpi=200)
        plt.close(fig)

    if not sens_df.empty:
        fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), sharey=True)
        specs_order = list(sens_df["spec_name"].drop_duplicates())
        for ax, model_tag, c_name, title, color in [
            (axes[0], "model_2b_smap", "sm_wet80_vs_dry20_pct_ey", "Expectation 1 (Model 2B): Wet P80 vs Dry P20 SM (% ΔE[Y])", "#1b9e77"),
            (axes[1], "model_2a_total_dry", "dry_p90_vs_p10_pct_ey", "Expectation 2 (Model 2A Total): Long P90 vs Short P10 Dry (% ΔE[Y])", "#2b8cbe"),
        ]:
            sub = (
                sens_df[(sens_df["model_type"] == model_tag) & (sens_df["contrast"] == c_name)]
                .set_index("spec_name")
                .reindex(specs_order)
                .reset_index()
            )
            y_pos = np.arange(len(sub))
            ax.axvline(0.0, color="black", ls="--", lw=1.0)
            ax.errorbar(
                sub["estimate"],
                y_pos,
                xerr=[
                    sub["estimate"] - sub["ci95_low"],
                    sub["ci95_high"] - sub["estimate"],
                ],
                fmt="o",
                color=color,
                ecolor=color,
                capsize=3,
            )
            ax.set_yticks(y_pos)
            ax.set_yticklabels(sub["spec_name"], fontsize=8.5)
            ax.set_xlabel("% change in expected relative RpSy")
            ax.set_title(title, fontsize=9.2)
            ax.grid(alpha=0.25)
        fig.suptitle("Stage 2 Sensitivity Contrasts (In-Support, HUC-2 Block Bootstrap 95% CIs)", fontsize=11)
        fig.tight_layout()
        fig.savefig(cfg.fig_dir / "fig_stage2_contrasts_and_sensitivities.png", dpi=200)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    metrics = ["AUC (Occurrence)", "McFadden R2 x10", "Within-R2 (Pos Mag) x10"]
    no_sm = [
        smap_compare["no_smap_auc"],
        smap_compare["no_smap_mcfadden_r2"] * 10.0,
        smap_compare["no_smap_pos_within_r2"] * 10.0,
    ]
    w_sm = [
        smap_compare["with_smap_auc"],
        smap_compare["with_smap_mcfadden_r2"] * 10.0,
        smap_compare["with_smap_pos_within_r2"] * 10.0,
    ]
    x = np.arange(len(metrics))
    ax.bar(x - 0.18, no_sm, width=0.34, label="Model 2A (Without SMAP)", color="#999999")
    ax.bar(x + 0.18, w_sm, width=0.34, label="Model 2B (+ Pre-Storm SMAP)", color="#1b9e77")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_title(f"Matched Model Comparison (+SMAP ΔLL={smap_compare['delta_loglik']:.1f})")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(cfg.fig_dir / "fig_stage2_smap_value_added.png", dpi=200)
    plt.close(fig)


def evaluate_stage2_gate(
    stage1_summary: dict[str, Any],
    contrasts_2b_df: pd.DataFrame,
    contrasts_2a_df: pd.DataFrame,
    n_storms_primary: int,
    cfg: AnalysisConfig,
) -> dict[str, Any]:
    """Evaluate explicit Stage 2 -> Stage 3 gate criteria."""
    rho = abs(float(stage1_summary.get("rain_free_spearman_rho", 1.0)))
    noise_invariant = np.isfinite(rho) and (rho <= cfg.gate_max_rain_free_spearman_abs)
    enough_wells = int(stage1_summary.get("n_smap_overlap_wells", 0)) >= cfg.gate_min_smap_overlap_wells
    enough_storms = int(n_storms_primary) >= cfg.gate_min_storms

    sm_ok = bool(
        ~contrasts_2b_df.loc[
            contrasts_2b_df["contrast"] == "sm_wet80_vs_dry20_dey", "inconclusive"
        ].iloc[0]
    )
    dry_ok = bool(
        ~contrasts_2a_df.loc[
            contrasts_2a_df["contrast"] == "dry_p90_vs_p10_dey", "inconclusive"
        ].iloc[0]
    )
    any_precise_signal = sm_ok or dry_ok

    passed = bool(noise_invariant and enough_wells and enough_storms and any_precise_signal)
    return {
        "passed": passed,
        "noise_invariant_ok": bool(noise_invariant),
        "rain_free_abs_rho": rho,
        "enough_smap_wells_ok": bool(enough_wells),
        "n_storms_primary": int(n_storms_primary),
        "enough_storms_ok": bool(enough_storms),
        "smap_contrast_precise": sm_ok,
        "dry_interval_contrast_precise": dry_ok,
        "any_precise_stage2_signal_ok": bool(any_precise_signal),
        "reason": "All Stage 1 noise and Stage 2 sample/precision checks passed."
        if passed
        else "One or more Stage 2->3 diagnostic criteria did not pass; Stage 3 requires --force-stage3.",
    }


def _mediated_share_pct(total: float, direct: float, total_precise: bool) -> float:
    """Percent of the Model 2A total effect removed by adding SMAP (Model 2B), or NaN.

    Difference method: 100 * (1 - direct / total). Reported only when the total effect is
    precise (its bootstrap CI excludes 0) and 0 <= direct / total <= 1, i.e. when the result
    is a genuine share in [0, 100]%; otherwise NaN so reports never print e.g. 586%.
    """
    if not (total_precise and np.isfinite(total) and np.isfinite(direct) and total != 0.0):
        return float("nan")
    ratio = direct / total
    return float(100.0 * (1.0 - ratio)) if 0.0 <= ratio <= 1.0 else float("nan")


def run_stage2(cfg: AnalysisConfig, stage1_summary: dict[str, Any]) -> dict[str, Any]:
    """Run Stage 2 storm-scale analysis (Models 2A & 2B) and 12-spec sensitivity suite."""
    cfg.ensure_dirs()
    print("[Stage 2] Loading Malakar 485 data & SMAP products (2015-03-31 to 2022-09-30)...")
    df_wells_s1 = pd.read_parquet(cfg.out_dir / "stage1_well_summary.parquet")
    df_meta = load_well_metadata(cfg)
    rpsy_dates, site_no_r, rpsy_mm, rpsyu_mm = load_malakar_recharge(cfg)

    meta_m = df_meta[df_meta["in_malakar"] == 1].copy().reset_index(drop=True)
    order_map = {s: i for i, s in enumerate(meta_m["site_no"])}
    meta_m = meta_m.iloc[[order_map[s] for s in site_no_r]].reset_index(drop=True)
    well_idx = meta_m["well_idx"].to_numpy(dtype=np.int64)

    ppt_dates, ppt_4km = load_prism_daily(cfg, well_idx, scale="4km")
    _, ppt_800m = load_prism_daily(cfg, well_idx, scale="800m")
    pet_dates, pet_mm = load_pet_daily(cfg, well_idx)
    smap_l3e = load_smap_l3e(cfg, well_idx)
    smap_smos = load_smap_smos(cfg, well_idx, l3e_data=smap_l3e)
    smap_l4 = load_smap_l4_rootzone(cfg, well_idx)

    w_rec = int(stage1_summary["recommended_response_window_days"])
    nf_rpsy_dict = stage1_summary["noise_floor_rpsy_rel"]
    noise_rpsy = float(nf_rpsy_dict["noise_threshold_rel"])
    noise_alpha = float(nf_rpsy_dict.get("noise_span_alpha", 0.80))
    noise_rpsyu = float(stage1_summary["noise_floor_rpsyu_rel"]["noise_threshold_rel"])
    mean_rpsy = df_wells_s1["mean_daily_rpsy_mm"].to_numpy(dtype=np.float64)
    mean_rpsyu = np.nanmean(rpsyu_mm, axis=1)

    ov_start = np.datetime64("2015-03-31")
    ov_end = np.datetime64("2022-09-30")

    df_prim_raw, audit_prim = extract_storms_for_wells(
        meta_m,
        rpsy_dates,
        rpsy_mm,
        ppt_dates,
        ppt_4km,
        pet_dates,
        pet_mm,
        "l3e",
        smap_l3e,
        mean_rpsy,
        noise_rpsy,
        win_days=w_rec,
        storm_thresh_mm=cfg.storm_thresh_primary_mm,
        cfg=cfg,
        overlap_start=ov_start,
        overlap_end=ov_end,
        compute_causal=True,
        noise_span_alpha=noise_alpha,
        noise_ref_span=w_rec + 1,
    )
    flag_map = dict(zip(df_wells_s1["site_no"], df_wells_s1["flag_clear_artifact"]))
    conf_map = dict(zip(df_wells_s1["site_no"], df_wells_s1["flag_any_confounder"]))
    df_prim_raw["flag_clear_artifact"] = df_prim_raw["site_no"].map(flag_map).astype(bool)
    df_prim_raw["flag_any_confounder"] = df_prim_raw["site_no"].map(conf_map).astype(bool)
    df_prim_raw.to_parquet(cfg.out_dir / "stage2_storms_primary.parquet", index=False)

    df_prim = _prepare_complete_stage2(
        df_prim_raw[~df_prim_raw["flag_clear_artifact"]], sm_col="sm_pct"
    )
    print(
        f"[Stage 2] Primary complete storms (W={w_rec}d): {len(df_prim):,} across "
        f"{df_prim['well_idx'].nunique()} wells (med dur={df_prim['duration_days'].median():.1f}d, "
        f"dry P10-P90={np.percentile(df_prim['dry_interval_days'],10):.0f}-{np.percentile(df_prim['dry_interval_days'],90):.0f}d)"
    )

    mod_2a = fit_two_part_stage2_model(df_prim, cfg, include_smap=False, include_p14=False, sm_col="sm_pct")
    mod_2b = fit_two_part_stage2_model(df_prim, cfg, include_smap=True, include_p14=False, sm_col="sm_pct")
    mod_no_p14 = fit_two_part_stage2_model(df_prim, cfg, include_smap=False, include_p14=True, sm_col="sm_pct")
    mod_sm_p14 = fit_two_part_stage2_model(df_prim, cfg, include_smap=True, include_p14=True, sm_col="sm_pct")

    smap_compare = {
        "n_storms_matched": int(len(df_prim)),
        "response_window_days": w_rec,
        "noise_span_alpha": noise_alpha,
        "dry_lo_days": float(mod_2a.dry_lo_days),
        "dry_hi_days": float(mod_2a.dry_hi_days),
        "with_smap_loglik": float(mod_2b.logit_res.log_likelihood),
        "no_smap_loglik": float(mod_2a.logit_res.log_likelihood),
        "delta_loglik": float(mod_2b.logit_res.log_likelihood - mod_2a.logit_res.log_likelihood),
        "delta_loglik_beyond_p14": float(mod_sm_p14.logit_res.log_likelihood - mod_no_p14.logit_res.log_likelihood),
        "with_smap_mcfadden_r2": float(mod_2b.logit_res.mcfadden_r2),
        "no_smap_mcfadden_r2": float(mod_2a.logit_res.mcfadden_r2),
        "with_smap_auc": float(mod_2b.logit_res.auc_in_sample),
        "no_smap_auc": float(mod_2a.logit_res.auc_in_sample),
        "with_smap_pos_within_r2": float(mod_2b.ols_res.within_r2),
        "no_smap_pos_within_r2": float(mod_2a.ols_res.within_r2),
        "with_smap_pos_rmse": float(mod_2b.ols_res.rmse_within),
        "no_smap_pos_rmse": float(mod_2a.ols_res.rmse_within),
        "n_wells_dropped_logit_invariant": int(mod_2b.logit_res.n_wells_dropped_invariant),
    }

    dry_2a_dey = float(mod_2a.contrasts["dry_p90_vs_p10_dey"])
    dry_2b_dey = float(mod_2b.contrasts["dry_p90_vs_p10_dey"])
    dry_2a_hi = float(mod_2a.contrasts["dry_p90_vs_p10_high_pet_dey"])
    dry_2b_hi = float(mod_2b.contrasts["dry_p90_vs_p10_high_pet_dey"])
    prim_2a_ci = bootstrap_stage2_contrasts(df_prim, cfg, mod_2a, sm_col="sm_pct")
    prim_2a_ci["spec_name"] = "primary_4km_l3e"
    prim_2a_ci["model_type"] = "model_2a_total_dry"

    def _precise(contrast: str) -> bool:
        row = prim_2a_ci.loc[prim_2a_ci["contrast"] == contrast, "inconclusive"]
        return bool(len(row)) and not bool(row.iloc[0])

    mediation_summary = {
        "dry_p90_vs_p10_total_2a_dey": dry_2a_dey,
        "dry_p90_vs_p10_direct_2b_dey": dry_2b_dey,
        "pct_dry_effect_mediated_by_smap": _mediated_share_pct(
            dry_2a_dey, dry_2b_dey, _precise("dry_p90_vs_p10_dey")
        ),
        "dry_high_pet_total_2a_dey": dry_2a_hi,
        "dry_high_pet_direct_2b_dey": dry_2b_hi,
        "pct_high_pet_dry_mediated_by_smap": _mediated_share_pct(
            dry_2a_hi, dry_2b_hi, _precise("dry_p90_vs_p10_high_pet_dey")
        ),
    }

    prim_2b_ci = bootstrap_stage2_contrasts(df_prim, cfg, mod_2b, sm_col="sm_pct")
    prim_2b_ci["spec_name"] = "primary_4km_l3e"
    prim_2b_ci["model_type"] = "model_2b_smap"

    curves_df = _compute_response_curves(mod_2b, df_prim)

    sens_frames = [prim_2b_ci, prim_2a_ci]
    sens_audits: dict[str, Any] = {"primary_4km_l3e": audit_prim}
    sens_boot = min(cfg.bootstrap_reps, 100)

    sens_specs = [
        ("thresh_1mm", rpsy_mm, mean_rpsy, noise_rpsy, ppt_4km, "l3e", smap_l3e, w_rec, cfg.storm_thresh_sens_mm, False, "sm_pct", noise_alpha),
        ("prism_800m", rpsy_mm, mean_rpsy, noise_rpsy, ppt_800m, "l3e", smap_l3e, w_rec, cfg.storm_thresh_primary_mm, False, "sm_pct", noise_alpha),
        ("win_short", rpsy_mm, mean_rpsy, noise_rpsy, ppt_4km, "l3e", smap_l3e, max(1, w_rec - 1), cfg.storm_thresh_primary_mm, False, "sm_pct", noise_alpha),
        ("win_long", rpsy_mm, mean_rpsy, noise_rpsy, ppt_4km, "l3e", smap_l3e, w_rec + 2, cfg.storm_thresh_primary_mm, False, "sm_pct", noise_alpha),
        ("rpsyu", rpsyu_mm, mean_rpsyu, noise_rpsyu, ppt_4km, "l3e", smap_l3e, w_rec, cfg.storm_thresh_primary_mm, False, "sm_pct", noise_alpha),
        ("smap_rec_only", rpsy_mm, mean_rpsy, noise_rpsy, ppt_4km, "l3e", smap_l3e, w_rec, cfg.storm_thresh_primary_mm, True, "sm_pct", noise_alpha),
        ("smap_smos", rpsy_mm, mean_rpsy, noise_rpsy, ppt_4km, "smos", smap_smos, w_rec, cfg.storm_thresh_primary_mm, False, "sm_pct", noise_alpha),
        ("smap_l4_rootzone", rpsy_mm, mean_rpsy, noise_rpsy, ppt_4km, "l4", smap_l4, w_rec, cfg.storm_thresh_primary_mm, False, "sm_pct", noise_alpha),
    ]

    for sname, r_arr, mu_arr, nf, p_arr, sm_src, sm_d, wd, th, q_only, sm_col_use, alpha_use in sens_specs:
        print(f"[Stage 2] Sensitivity run: {sname}...")
        df_s_raw, aud_s = extract_storms_for_wells(
            meta_m,
            rpsy_dates,
            r_arr,
            ppt_dates,
            p_arr,
            pet_dates,
            pet_mm,
            sm_src,
            sm_d,
            mu_arr,
            nf,
            win_days=wd,
            storm_thresh_mm=th,
            cfg=cfg,
            overlap_start=ov_start,
            overlap_end=ov_end,
            qual_rec_only=q_only,
            compute_causal=False,
            noise_span_alpha=alpha_use,
            noise_ref_span=w_rec + 1,  # both noise floors were calibrated at W_rec, whatever wd is
        )
        df_s_raw["flag_clear_artifact"] = df_s_raw["site_no"].map(flag_map).astype(bool)
        df_s = _prepare_complete_stage2(df_s_raw[~df_s_raw["flag_clear_artifact"]], sm_col=sm_col_use)
        sens_audits[sname] = aud_s
        if len(df_s) >= 200:
            m2a_s = fit_two_part_stage2_model(df_s, cfg, include_smap=False, include_p14=False, sm_col=sm_col_use)
            ci2a_s = bootstrap_stage2_contrasts(df_s, cfg, m2a_s, sm_col=sm_col_use, reps=sens_boot)
            ci2a_s["spec_name"] = sname
            ci2a_s["model_type"] = "model_2a_total_dry"
            sens_frames.append(ci2a_s)

            m2b_s = fit_two_part_stage2_model(df_s, cfg, include_smap=True, include_p14=False, sm_col=sm_col_use)
            ci2b_s = bootstrap_stage2_contrasts(df_s, cfg, m2b_s, sm_col=sm_col_use, reps=sens_boot)
            ci2b_s["spec_name"] = sname
            ci2b_s["model_type"] = "model_2b_smap"
            sens_frames.append(ci2b_s)

    df_fixed = df_prim_raw[~df_prim_raw["flag_clear_artifact"]].copy()
    df_fixed["responded"] = df_fixed["responded_fixed"]
    for extra_name, sub_df, col_u in [
        ("fixed_noise_thresh", df_fixed, "sm_pct"),
        ("sm_pct_causal", df_prim_raw[~df_prim_raw["flag_clear_artifact"]], "sm_pct_causal"),
        ("clean_wells_only", df_prim_raw[(~df_prim_raw["flag_clear_artifact"]) & (~df_prim_raw["flag_any_confounder"])], "sm_pct"),
    ]:
        print(f"[Stage 2] Sensitivity run: {extra_name}...")
        df_e = _prepare_complete_stage2(sub_df, sm_col=col_u)
        if len(df_e) >= 200:
            m2a_e = fit_two_part_stage2_model(df_e, cfg, include_smap=False, include_p14=False, sm_col=col_u)
            ci2a_e = bootstrap_stage2_contrasts(df_e, cfg, m2a_e, sm_col=col_u, reps=sens_boot)
            ci2a_e["spec_name"] = extra_name
            ci2a_e["model_type"] = "model_2a_total_dry"
            sens_frames.append(ci2a_e)

            m2b_e = fit_two_part_stage2_model(df_e, cfg, include_smap=True, include_p14=False, sm_col=col_u)
            ci2b_e = bootstrap_stage2_contrasts(df_e, cfg, m2b_e, sm_col=col_u, reps=sens_boot)
            ci2b_e["spec_name"] = extra_name
            ci2b_e["model_type"] = "model_2b_smap"
            sens_frames.append(ci2b_e)

    sens_df = pd.concat(sens_frames, ignore_index=True)

    pd.DataFrame(
        {
            "feature": mod_2b.feature_names,
            "logit_beta": mod_2b.logit_res.beta,
            "logit_se_well": mod_2b.logit_res.se_well,
            "ols_pos_beta": mod_2b.ols_res.beta,
            "ols_pos_se_well": mod_2b.ols_res.se_well,
        }
    ).to_csv(cfg.out_dir / "stage2_model_coefficients.csv", index=False)

    prim_2b_ci.to_csv(cfg.out_dir / "stage2_primary_contrasts.csv", index=False)
    prim_2a_ci.to_csv(cfg.out_dir / "stage2_total_dry_contrasts.csv", index=False)
    sens_df.to_parquet(cfg.out_dir / "stage2_sensitivity_table.parquet", index=False)
    sens_df.to_csv(cfg.out_dir / "stage2_sensitivity_table.csv", index=False)
    curves_df.to_parquet(cfg.out_dir / "stage2_response_curves.parquet", index=False)
    curves_df.to_csv(cfg.out_dir / "stage2_response_curves.csv", index=False)

    gate = evaluate_stage2_gate(stage1_summary, prim_2b_ci, prim_2a_ci, len(df_prim), cfg)
    with open(cfg.out_dir / "stage2_gate_decision.json", "w", encoding="utf-8") as f:
        json.dump(gate, f, indent=2)
    with open(cfg.out_dir / "stage2_audit.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "smap_value_added": smap_compare,
                "smap_mediation": mediation_summary,
                "audits": sens_audits,
                "peak_rss_mb": float(get_peak_rss_mb()),
            },
            f,
            indent=2,
        )

    _plot_stage2_figures(cfg, curves_df, sens_df, smap_compare)

    print(
        f"[Stage 2] Complete: SMAP dLL={smap_compare['delta_loglik']:.1f} "
        f"(beyond P14={smap_compare['delta_loglik_beyond_p14']:.1f}), "
        f"Dry total={dry_2a_dey:+.3f} -> direct={dry_2b_dey:+.3f} "
        f"({mediation_summary['pct_dry_effect_mediated_by_smap']:.1f}% SMAP-mediated), "
        f"Gate={gate['passed']} (RSS={get_peak_rss_mb():.0f} MB)."
    )
    return {
        "smap_compare": smap_compare,
        "smap_mediation": mediation_summary,
        "gate": gate,
        "primary_contrasts": prim_2b_ci.to_dict(orient="records"),
        "total_dry_contrasts": prim_2a_ci.to_dict(orient="records"),
        "peak_rss_mb": float(get_peak_rss_mb()),
    }
