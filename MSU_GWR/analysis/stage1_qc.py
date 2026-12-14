"""Stage 1: Recharge signal verification, rain-to-rise lag, noise floor, and QC flags.

Evaluates the 485 Malakar et al. (2025) wells (and exposes reusable helpers for
Stage 4B USGS wells) without treating rain-RpSy correlation as validation and
without silently dropping wells.
"""

from __future__ import annotations

import json
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import netCDF4
import numpy as np
import pandas as pd
from scipy import stats

from analysis.anti_leakage import assert_no_silent_well_drop
from analysis.config import AnalysisConfig, get_peak_rss_mb
from analysis.io_utils import (
    load_gwl_daily,
    load_malakar_recharge,
    load_prism_daily,
    load_smap_l3e,
    load_smap_l4_rootzone,
    load_smap_smos,
    load_well_metadata,
)


def compute_days_since_rain(ppt_row: np.ndarray, dry_thresh_mm: float = 0.5) -> np.ndarray:
    """Vectorized integer days since last day with ppt >= dry_thresh_mm (0 on rainy days)."""
    n = len(ppt_row)
    if n == 0:
        return np.array([], dtype=np.float32)
    idx = np.arange(n, dtype=np.int64)
    finite = np.isfinite(ppt_row)
    rain = finite & (ppt_row >= dry_thresh_mm)
    last_rain = np.maximum.accumulate(np.where(rain, idx, -1))
    last_nan = np.maximum.accumulate(np.where(~finite, idx, -1))
    valid = finite & (last_rain > last_nan) & (last_rain >= 0)
    return np.where(valid, (idx - last_rain).astype(np.float32), np.float32(np.nan))


def count_storms(ppt_row: np.ndarray, valid_mask: np.ndarray, thresh_mm: float) -> int:
    """Count distinct storm episodes (>= thresh_mm) within valid_mask."""
    wet = np.isfinite(ppt_row) & (ppt_row >= thresh_mm) & valid_mask
    if not np.any(wet):
        return 0
    starts = wet & np.concatenate(([False], ~wet[:-1]))
    starts[0] = wet[0]
    return int(np.sum(starts))


def analyze_well_lag_and_qc(
    well_meta: pd.DataFrame,
    rpsy_mm: np.ndarray,
    ppt_mm: np.ndarray,
    depth_clean_ft: np.ndarray,
    sentinel_mask: np.ndarray,
    smap_l3e: dict[str, np.ndarray] | None,
    rpsy_dates: np.ndarray,
    ppt_dates: np.ndarray,
    gwl_dates: np.ndarray,
    cfg: AnalysisConfig,
    max_wells_for_rain_free: int = 500,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compute per-well QC flags, coverage, lag curve, and rain-free diagnostics."""
    # Align date grids cleanly onto rpsy_dates (common analysis window)
    ppt_idx_map = {d: i for i, d in enumerate(ppt_dates)}
    gwl_idx_map = {d: i for i, d in enumerate(gwl_dates)}
    p_cols = np.array([ppt_idx_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    g_cols = np.array([gwl_idx_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    valid_p_date = p_cols >= 0
    valid_g_date = g_cols >= 0

    n_w, n_t = rpsy_mm.shape
    max_lag = cfg.max_lag_days

    # SMAP overlap mapping if provided
    smap_mam_frozen_frac = np.full(n_w, np.nan, dtype=np.float64)
    smap_l3e_valid_days = np.zeros(n_w, dtype=np.int32)
    if smap_l3e is not None:
        sdates = smap_l3e["dates"]
        in_window = (sdates >= rpsy_dates[0]) & (sdates <= rpsy_dates[-1])
        months = pd.to_datetime(sdates.astype(str)).month.to_numpy()
        mam = in_window & np.isin(months, [3, 4, 5])
        valid_sm = np.isfinite(smap_l3e["sm_am"]) | np.isfinite(smap_l3e["sm_pm"])
        smap_l3e_valid_days = np.sum(valid_sm[:, in_window], axis=1).astype(np.int32)
        froz = smap_l3e["frozen_am"] | smap_l3e["frozen_pm"]
        obs_mam = np.sum((valid_sm | froz)[:, mam], axis=1)
        froz_mam = np.sum(froz[:, mam], axis=1)
        smap_mam_frozen_frac = np.where(obs_mam > 0, froz_mam / np.maximum(obs_mam, 1), np.nan)

    rpsy_months = pd.to_datetime(rpsy_dates.astype(str)).month.to_numpy()
    mam_mask = np.isin(rpsy_months, [3, 4, 5])
    jja_mask = np.isin(rpsy_months, [6, 7, 8])

    well_rows: list[dict[str, Any]] = []
    lag_accum = np.zeros((n_w, max_lag + 1), dtype=np.float64)
    lag_gwl_accum = np.zeros((n_w, max_lag + 1), dtype=np.float64)
    lag_counts = np.zeros(n_w, dtype=np.int32)

    rain_free_records: list[dict[str, float | int]] = []
    store_rf_step = max(1, n_w // max_wells_for_rain_free)

    for i in range(n_w):
        r_row = rpsy_mm[i].astype(np.float64)
        p_row = np.full(n_t, np.nan, dtype=np.float64)
        p_row[valid_p_date] = ppt_mm[i, p_cols[valid_p_date]]

        d_row = np.full(n_t, np.nan, dtype=np.float64)
        d_row[valid_g_date] = depth_clean_ft[i, g_cols[valid_g_date]]
        sent_cnt = int(np.sum(sentinel_mask[i, g_cols[valid_g_date]]))

        valid_r = np.isfinite(r_row)
        n_valid_r = int(np.sum(valid_r))
        mean_r = float(np.nanmean(r_row)) if n_valid_r > 0 else np.nan
        std_r = float(np.nanstd(r_row)) if n_valid_r > 0 else np.nan
        pos_days = int(np.sum(r_row[valid_r] > 0.0)) if n_valid_r > 0 else 0

        usable_years = n_valid_r / 365.25
        n_storms_05 = count_storms(p_row, valid_r, cfg.storm_thresh_primary_mm)
        n_storms_10 = count_storms(p_row, valid_r, cfg.storm_thresh_sens_mm)

        # Isolated events for lag curve: ppt >= 5 mm preceded by >= 3 dry days (< 0.5 mm)
        dsr = compute_days_since_rain(p_row, cfg.dry_day_thresh_mm)
        prev_dsr = np.concatenate(([0.0], dsr[:-1]))
        iso = (
            np.isfinite(p_row)
            & (p_row >= cfg.isolated_rain_min_mm)
            & np.isfinite(prev_dsr)
            & (prev_dsr >= cfg.isolated_pre_dry_days)
        )
        iso_idx = np.where(iso)[0]
        rel_daily = np.where(
            valid_r & np.isfinite(mean_r) & (mean_r > 0),
            r_row / mean_r,
            np.nan,
        )
        # Water-table rise in meters (depth decreases -> rise is positive)
        gwl_rise_m = np.full(n_t, np.nan, dtype=np.float64)
        gwl_rise_m[1:] = (d_row[:-1] - d_row[1:]) * 0.3048

        ev_cnt = 0
        peak_lags_ev: list[int] = []
        for idx in iso_idx:
            if idx + max_lag >= n_t:
                continue
            seg_r = rel_daily[idx : idx + max_lag + 1]
            if np.sum(np.isfinite(seg_r)) < max_lag + 1:
                continue
            # Also skip if another rain >= 5mm falls inside lag 1..max_lag so curve is clean
            if np.any(p_row[idx + 1 : idx + max_lag + 1] >= cfg.isolated_rain_min_mm):
                continue
            lag_accum[i] += seg_r
            seg_g = np.nan_to_num(gwl_rise_m[idx : idx + max_lag + 1], nan=0.0)
            lag_gwl_accum[i] += seg_g
            ev_cnt += 1
            if np.nanmax(seg_r) > 0:
                peak_lags_ev.append(int(np.nanargmax(seg_r)))
        lag_counts[i] = ev_cnt

        peak_lag = (
            int(np.argmax(lag_accum[i])) if (ev_cnt > 0 and np.max(lag_accum[i]) > 0) else -1
        )
        # Duration until 75% of cumulative 0..7d EXCESS isolated response above rain-free tail (lags 8..13)
        dur_p75 = np.nan
        if ev_cnt > 0:
            mean_curve = lag_accum[i] / float(ev_cnt)
            base_tail = (
                float(np.mean(mean_curve[8 : min(14, len(mean_curve))]))
                if len(mean_curve) > 8
                else 0.0
            )
            excess_8 = np.maximum(mean_curve[:8] - base_tail, 0.0)
            tot_ex = float(np.sum(excess_8))
            if tot_ex > 1e-8:
                c7 = np.cumsum(excess_8) / tot_ex
                hit = np.where(c7 >= 0.75)[0]
                dur_p75 = float(hit[0] + 1) if len(hit) > 0 else 7.0

        # Trapped air diagnostic: intense rain >= 25 mm causing sharp spike (>3x P90 daily rise)
        # that reverses by >= 70% within 1-2 days
        pos_rises = gwl_rise_m[np.isfinite(gwl_rise_m) & (gwl_rise_m > 0)]
        p90_rise = float(np.percentile(pos_rises, 90)) if len(pos_rises) >= 20 else np.nan
        trapped_count = 0
        if np.isfinite(p90_rise) and p90_rise > 0:
            heavy_idx = np.where(np.isfinite(p_row) & (p_row >= 25.0))[0]
            for hi in heavy_idx:
                if hi + 3 >= n_t:
                    continue
                seg_rise = gwl_rise_m[hi : hi + 2]
                if not np.any(np.isfinite(seg_rise)):
                    continue
                rise_01 = float(np.nanmax(seg_rise))
                if rise_01 <= 3.0 * p90_rise:
                    continue
                # Compare GWL peak within 0..1d back to 2..3d
                base_d = d_row[hi - 1] if hi >= 1 else d_row[hi]
                seg_peak = d_row[hi : hi + 2]
                seg_post = d_row[hi + 2 : hi + 4]
                if not (np.isfinite(base_d) and np.any(np.isfinite(seg_peak)) and np.any(np.isfinite(seg_post))):
                    continue
                peak_d = float(np.nanmin(seg_peak))
                post_d = float(np.nanmin(seg_post))
                amp = (base_d - peak_d) * 0.3048
                rem = (base_d - post_d) * 0.3048
                if amp > 0 and (amp - rem) >= 0.70 * amp:
                    trapped_count += 1

        # Snowmelt check: fraction of MAM RpSy on days with rolling 5-day rain < 2 mm
        p_roll5 = (
            pd.Series(np.nan_to_num(p_row, nan=0.0))
            .rolling(5, min_periods=1)
            .sum()
            .to_numpy()
        )
        mam_valid = valid_r & mam_mask
        mam_total_r = float(np.sum(r_row[mam_valid])) if np.any(mam_valid) else 0.0
        mam_dry_r = (
            float(np.sum(r_row[mam_valid & (p_roll5 < 2.0)])) if np.any(mam_valid) else 0.0
        )
        mam_dry_rpsy_frac = mam_dry_r / mam_total_r if mam_total_r > 0 else 0.0

        # Pumping / rapid summer drawdown reversals without rain
        jja_dry = valid_r & jja_mask & (p_roll5 < 1.0)
        jja_diff_ft = np.diff(d_row, prepend=np.nan)
        jja_abs_std = float(np.nanstd(jja_diff_ft[jja_dry])) if np.sum(jja_dry) >= 30 else 0.0
        jja_rapid_rev = 0
        if np.sum(jja_dry) >= 30 and jja_abs_std > 0:
            # Count days with > 0.3 ft drop followed within 1d by > 0.3 ft recovery on dry JJA days
            drop_rec = (
                (jja_diff_ft[:-1] > 0.3) & (jja_diff_ft[1:] < -0.3) & jja_dry[1:]
            )
            jja_rapid_rev = int(np.sum(drop_rec))

        # Rain-free sample collection (subsampled for massive Stage 4 batches)
        if i % store_rf_step == 0 and np.isfinite(mean_r) and mean_r > 0:
            rf_mask = valid_r & np.isfinite(dsr) & (dsr >= 3.0)
            rf_idx = np.where(rf_mask)[0]
            if len(rf_idx) > 0:
                # Sample up to 400 rain-free days per well to keep diagnostics crisp and compact
                if len(rf_idx) > 400:
                    step_d = max(1, len(rf_idx) // 400)
                    rf_idx = rf_idx[::step_d][:400]
                for ti in rf_idx:
                    rain_free_records.append(
                        {
                            "well_idx": int(well_meta.iloc[i]["well_idx"]),
                            "days_since_rain": float(dsr[ti]),
                            "rpsy_mm": float(r_row[ti]),
                            "rel_rpsy_daily": float(rel_daily[ti]),
                        }
                    )

        meta_i = well_meta.iloc[i]
        aq_type = str(meta_i["aqfr_type_cd"]).strip()
        stream_d = float(meta_i["dist_to_flowline_m"])
        irr1 = float(meta_i["lanid_irr_1km_mean"])
        irr5 = float(meta_i["lanid_irr_5km_max"])
        urb1 = float(meta_i["nlcd_urban_1km"])

        flag_confined = aq_type == "C"
        flag_aqfr_missing = aq_type == ""
        flag_stream_near = np.isfinite(stream_d) and (stream_d <= 250.0)
        flag_pumping = (
            (np.isfinite(irr1) and irr1 >= 0.10)
            or (np.isfinite(irr5) and irr5 >= 0.25)
            or (np.isfinite(urb1) and urb1 >= 0.50)
            or (jja_rapid_rev >= 10)
        )
        flag_snowmelt = (
            (np.isfinite(smap_mam_frozen_frac[i]) and smap_mam_frozen_frac[i] >= 0.05)
            or (float(meta_i["lat"]) >= 38.0 and mam_dry_rpsy_frac >= 0.25)
        )
        flag_trapped_air = trapped_count >= 2
        flag_gwl_sentinel = sent_cnt > 0
        flag_clear_artifact = (
            (n_valid_r < cfg.min_usable_days)
            or not np.isfinite(mean_r)
            or (mean_r <= 0.0)
            or not np.isfinite(std_r)
            or (std_r <= 1e-8)
            or (pos_days < 10)
        )

        well_rows.append(
            {
                "well_idx": int(meta_i["well_idx"]),
                "site_no": str(meta_i["site_no"]),
                "huc2": str(meta_i["huc2"]),
                "aridity_class": int(meta_i["aridity_class"]),
                "aridity_label": str(meta_i["aridity_label"]),
                "aridity_index": float(meta_i["aridity_index"]),
                "aqfr_type_cd": aq_type,
                "n_valid_rpsy_days": n_valid_r,
                "usable_years": round(usable_years, 3),
                "mean_daily_rpsy_mm": mean_r,
                "n_storms_05mm": n_storms_05,
                "n_storms_10mm": n_storms_10,
                "smap_l3e_valid_days": int(smap_l3e_valid_days[i]),
                "smap_mam_frozen_frac": float(smap_mam_frozen_frac[i]),
                "n_isolated_events": ev_cnt,
                "peak_lag_days": peak_lag,
                "response_duration_p75": dur_p75,
                "mam_dry_rpsy_frac": mam_dry_rpsy_frac,
                "jja_rapid_reversals": jja_rapid_rev,
                "trapped_air_events": trapped_count,
                "gwl_sentinel_count": sent_cnt,
                "flag_confined": bool(flag_confined),
                "flag_aqfr_missing": bool(flag_aqfr_missing),
                "flag_stream_near": bool(flag_stream_near),
                "flag_pumping_irrigation": bool(flag_pumping),
                "flag_snowmelt": bool(flag_snowmelt),
                "flag_trapped_air": bool(flag_trapped_air),
                "flag_gwl_sentinel": bool(flag_gwl_sentinel),
                "flag_clear_artifact": bool(flag_clear_artifact),
                "flag_any_confounder": bool(
                    flag_confined
                    or flag_stream_near
                    or flag_pumping
                    or flag_snowmelt
                    or flag_trapped_air
                ),
            }
        )

    df_wells = pd.DataFrame(well_rows)
    df_rf = pd.DataFrame(rain_free_records)

    # Aggregate mean lag response curve across wells with isolated events
    has_iso = lag_counts > 0
    lag_rows = []
    if np.any(has_iso):
        mean_curves = lag_accum[has_iso] / lag_counts[has_iso, None]
        mean_gwl_curves = lag_gwl_accum[has_iso] / lag_counts[has_iso, None]
        for lag in range(max_lag + 1):
            col = mean_curves[:, lag]
            gcol = mean_gwl_curves[:, lag]
            lag_rows.append(
                {
                    "lag_days": lag,
                    "n_wells": int(np.sum(has_iso)),
                    "mean_rel_rpsy": float(np.nanmean(col)),
                    "median_rel_rpsy": float(np.nanmedian(col)),
                    "p25_rel_rpsy": float(np.nanpercentile(col, 25)),
                    "p75_rel_rpsy": float(np.nanpercentile(col, 75)),
                    "mean_gwl_rise_m": float(np.nanmean(gcol)),
                }
            )
    df_lag = pd.DataFrame(lag_rows)
    return df_wells, df_rf, df_lag


def compute_rain_free_window_noise(
    rpsy_mm: np.ndarray,
    ppt_mm: np.ndarray,
    rpsy_dates: np.ndarray,
    ppt_dates: np.ndarray,
    mean_daily_rpsy_mm: np.ndarray,
    win_days: int,
    dry_thresh_mm: float = 0.5,
    quantile: float = 0.95,
) -> dict[str, float]:
    """Compute the empirical W-day rain-free noise floor (in units of rel_rpsy).

    Samples strictly rain-free W-day blocks (>= 3 days after any rain >= 0.5 mm and
    containing zero rain >= 0.5 mm inside the W-day block) to quantify the MRC/WTF
    background noise against which Stage 2 storm responses are detected.
    """
    ppt_idx_map = {d: i for i, d in enumerate(ppt_dates)}
    p_cols = np.array([ppt_idx_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    valid_p = p_cols >= 0

    samples: list[np.ndarray] = []
    n_w, n_t = rpsy_mm.shape
    for i in range(n_w):
        mu = mean_daily_rpsy_mm[i]
        if not np.isfinite(mu) or mu <= 0:
            continue
        p_row = np.full(n_t, np.nan, dtype=np.float64)
        p_row[valid_p] = ppt_mm[i, p_cols[valid_p]]
        r_row = rpsy_mm[i].astype(np.float64)
        dsr = compute_days_since_rain(p_row, dry_thresh_mm)
        # A block [t, t+win_days] (length win_days+1) is completely rain-free after >=3 dry days
        # iff dsr[t + win_days] >= 3 + win_days.
        span = win_days + 1
        csum_r = np.nancumsum(np.where(np.isfinite(r_row), r_row, 0.0))
        csum_ok = np.cumsum(np.isfinite(r_row).astype(np.int32))
        ends = np.where(np.isfinite(dsr) & (dsr >= 3.0 + win_days))[0]
        ends = ends[ends >= span]
        if len(ends) == 0:
            continue
        starts = ends - span
        cnt_ok = csum_ok[ends] - csum_ok[starts]
        keep = cnt_ok == span
        if not np.any(keep):
            continue
        ends_k = ends[keep]
        starts_k = starts[keep]
        block_rel = (csum_r[ends_k] - csum_r[starts_k]) / mu
        # Stride by span to avoid overlapping block autocorrelation
        samples.append(block_rel[:: max(1, span)])

    if not samples:
        return {"n_blocks": 0, "noise_median_rel": 0.0, "noise_p90_rel": 0.0, "noise_threshold_rel": 0.0}

    all_s = np.concatenate(samples)
    return {
        "n_blocks": int(len(all_s)),
        "noise_median_rel": float(np.median(all_s)),
        "noise_p90_rel": float(np.percentile(all_s, 90)),
        "noise_threshold_rel": float(np.percentile(all_s, quantile * 100.0)),
    }


def _plot_stage1_figures(
    cfg: AnalysisConfig,
    df_wells: pd.DataFrame,
    df_rf: pd.DataFrame,
    df_lag: pd.DataFrame,
    rpsy_dates: np.ndarray,
    rpsy_mm: np.ndarray,
    ppt_dates: np.ndarray,
    ppt_mm: np.ndarray,
    gwl_dates: np.ndarray,
    depth_clean_ft: np.ndarray,
) -> None:
    """Create the three Stage 1 diagnostic figures."""
    # 1. Example hydrographs (clean humid, clean dry/semi-arid, flagged confounder)
    fig, axes = plt.subplots(3, 1, figsize=(11, 8.5), sharex=False)
    clean = df_wells[(~df_wells["flag_clear_artifact"]) & (~df_wells["flag_any_confounder"])]
    humid_ex = clean[clean["aridity_class"] == 5].sort_values("smap_l3e_valid_days", ascending=False).head(1)
    arid_ex = clean[clean["aridity_class"] < 5].sort_values("smap_l3e_valid_days", ascending=False).head(1)
    conf_ex = df_wells[(~df_wells["flag_clear_artifact"]) & (df_wells["flag_any_confounder"])].sort_values("smap_l3e_valid_days", ascending=False).head(1)
    picks = pd.concat([humid_ex, arid_ex, conf_ex], ignore_index=True)

    p_map = {d: i for i, d in enumerate(ppt_dates)}
    g_map = {d: i for i, d in enumerate(gwl_dates)}
    r_pd = pd.to_datetime(rpsy_dates.astype(str))
    win_mask = (rpsy_dates >= np.datetime64("2018-01-01")) & (rpsy_dates <= np.datetime64("2019-12-31"))

    for ax, (_, row) in zip(axes, picks.iterrows()):
        wi = int(row["well_idx"])
        sub_dates = rpsy_dates[win_mask]
        x_dt = r_pd[win_mask]
        r_vals = rpsy_mm[wi, win_mask]
        p_idx = np.array([p_map[d] for d in sub_dates])
        g_idx = np.array([g_map.get(d, -1) for d in sub_dates])
        p_vals = ppt_mm[wi, p_idx]
        d_vals = np.where(g_idx >= 0, -depth_clean_ft[wi, np.maximum(g_idx, 0)] * 0.3048, np.nan)

        ax.bar(x_dt, p_vals, width=1.5, color="#4a90d9", alpha=0.45, label="PRISM PPT (mm/d)")
        ax.plot(x_dt, r_vals, color="#1b7837", lw=1.1, label="Malakar RpSy (mm/d)")
        ax2 = ax.twinx()
        ax2.plot(x_dt, d_vals, color="#762a83", lw=1.0, alpha=0.8, label="-Depth to water (m)")
        tag = "Flagged" if row["flag_any_confounder"] else row["aridity_label"]
        ax.set_title(
            f"USGS {row['site_no']} (HUC2 {row['huc2']}, {tag}, peak lag={row['peak_lag_days']} d)",
            fontsize=10,
        )
        ax.set_ylabel("PPT / RpSy (mm/d)")
        ax2.set_ylabel("Rel. GWL (m)")
    axes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Stage 1 Example Hydrographs (2018-2019): Rainfall, Depth-to-Water & RpSy", fontsize=12)
    fig.tight_layout()
    fig.savefig(cfg.fig_dir / "fig_stage1_example_hydrographs.png", dpi=200)
    plt.close(fig)

    # 2. Rain-free noise invariance plot
    if not df_rf.empty:
        bins = [3, 5, 7, 10, 14, 21, 999]
        labels = ["3-4", "5-6", "7-9", "10-13", "14-20", "21+"]
        df_rf["bin"] = pd.cut(df_rf["days_since_rain"], bins=bins, labels=labels, right=False)
        stats_df = (
            df_rf.groupby("bin", observed=True)["rel_rpsy_daily"]
            .agg(
                median="median",
                p75=lambda s: np.percentile(s, 75),
                p90=lambda s: np.percentile(s, 90),
                p95=lambda s: np.percentile(s, 95),
                n="count",
            )
            .reset_index()
        )
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        x = np.arange(len(stats_df))
        ax.plot(x, stats_df["median"], marker="o", label="Median", color="#1b7837")
        ax.plot(x, stats_df["p75"], marker="s", ls="--", label="P75", color="#4575b4")
        ax.plot(x, stats_df["p90"], marker="^", ls=":", label="P90", color="#d73027")
        ax.plot(x, stats_df["p95"], marker="d", ls="-.", label="P95", color="#8c510a")
        ax.set_xticks(x)
        ax.set_xticklabels(stats_df["bin"])
        ax.set_xlabel("Days since last rain (>= 0.5 mm)")
        ax.set_ylabel("Daily RpSy / well mean RpSy")
        ax.set_title("Stage 1 Check: Rain-Free RpSy Spread vs. Time Since Last Rain")
        ax.legend(frameon=False)
        ax.grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(cfg.fig_dir / "fig_stage1_rain_free_noise.png", dpi=200)
        plt.close(fig)

    # 3. Rain-to-rise lag curve
    if not df_lag.empty:
        fig, ax1 = plt.subplots(figsize=(7.5, 4.5))
        l = df_lag["lag_days"]
        ax1.plot(l, df_lag["mean_rel_rpsy"], marker="o", color="#1b7837", label="Mean rel. RpSy")
        ax1.fill_between(
            l,
            df_lag["p25_rel_rpsy"],
            df_lag["p75_rel_rpsy"],
            color="#1b7837",
            alpha=0.2,
            label="IQR across wells",
        )
        ax2 = ax1.twinx()
        ax2.plot(l, df_lag["mean_gwl_rise_m"] * 1000.0, marker="s", ls="--", color="#762a83", label="Mean GWL rise (mm)")
        ax1.set_xlabel("Lag after isolated >= 5 mm storm (days)")
        ax1.set_ylabel("Relative daily RpSy")
        ax2.set_ylabel("Mean water-table rise (mm)")
        ax1.set_title("Stage 1 Rain-to-Rise Impulse Profile (Isolated Storms >= 5 mm)")
        ax1.grid(alpha=0.25)
        ax1.legend(loc="upper right", frameon=False)
        fig.tight_layout()
        fig.savefig(cfg.fig_dir / "fig_stage1_lag_distribution.png", dpi=200)
        plt.close(fig)


def run_stage1(cfg: AnalysisConfig) -> dict[str, Any]:
    """Execute Stage 1 diagnostics on all 485 Malakar wells and persist outputs."""
    cfg.ensure_dirs()
    print("[Stage 1] Loading Malakar 485 metadata, recharge, PRISM, PET, GWL, and SMAP overlap...")
    df_meta = load_well_metadata(cfg)
    rpsy_dates, site_no_r, rpsy_mm, rpsyu_mm = load_malakar_recharge(cfg)

    meta_m = df_meta[df_meta["in_malakar"] == 1].copy().reset_index(drop=True)
    # Align ordering strictly to recharge_rpsy_malakar2025.nc
    order_map = {s: i for i, s in enumerate(meta_m["site_no"])}
    perm = [order_map[s] for s in site_no_r]
    meta_m = meta_m.iloc[perm].reset_index(drop=True)
    well_idx = meta_m["well_idx"].to_numpy(dtype=np.int64)

    ppt_dates, ppt_mm = load_prism_daily(cfg, well_idx, scale="4km")
    gwl_dates, depth_clean_ft, _flags, sentinel_mask = load_gwl_daily(cfg, well_idx)
    smap_l3e = load_smap_l3e(cfg, well_idx)
    smap_smos = load_smap_smos(cfg, well_idx, l3e_data=smap_l3e)
    smap_l4 = load_smap_l4_rootzone(cfg, well_idx)

    df_wells, df_rf, df_lag = analyze_well_lag_and_qc(
        meta_m,
        rpsy_mm,
        ppt_mm,
        depth_clean_ft,
        sentinel_mask,
        smap_l3e,
        rpsy_dates,
        ppt_dates,
        gwl_dates,
        cfg,
    )
    assert_no_silent_well_drop(site_no_r, df_wells["site_no"].tolist(), "Stage 1 well table")

    # Add SMAP-SMOS & SMAP L4 overlap counts (2015-03-31 to 2022-09-30)
    smos_in = (smap_smos["dates"] >= rpsy_dates[0]) & (smap_smos["dates"] <= rpsy_dates[-1])
    smos_valid = (
        np.isfinite(smap_smos["smap_sm_am"])
        | np.isfinite(smap_smos["smap_sm_pm"])
        | np.isfinite(smap_smos["smos_sm_am"])
        | np.isfinite(smap_smos["smos_sm_pm"])
    )
    df_wells["smap_smos_valid_days"] = np.sum(smos_valid[:, smos_in], axis=1).astype(np.int32)
    df_wells["smap_l4_valid_steps"] = np.sum(np.isfinite(smap_l4["sm_rootzone"]), axis=1).astype(np.int32)

    # Determine Stage 2 recommended response window from empirical Stage 1 lag P75
    valid_dur = df_wells.loc[~df_wells["flag_clear_artifact"], "response_duration_p75"].dropna()
    med_dur = float(np.median(valid_dur)) if len(valid_dur) > 0 else float(cfg.default_response_window_days)
    w_rec = int(np.clip(round(med_dur), cfg.min_response_window_days, cfg.max_response_window_days))

    noise_stats = compute_rain_free_window_noise(
        rpsy_mm,
        ppt_mm,
        rpsy_dates,
        ppt_dates,
        df_wells["mean_daily_rpsy_mm"].to_numpy(),
        win_days=w_rec,
        dry_thresh_mm=cfg.dry_day_thresh_mm,
        quantile=cfg.rain_free_noise_quantile,
    )
    # Fit empirical power-law span scaling P95(K) ~ P95(W+1) * (K / (W+1))**alpha
    # across rain-free block spans so multi-day storms are judged against duration-matched noise
    span_grid = [2, 3, 4, 5, 7]
    p95_by_span: dict[int, float] = {}
    for sp in span_grid:
        st_sp = compute_rain_free_window_noise(
            rpsy_mm,
            ppt_mm,
            rpsy_dates,
            ppt_dates,
            df_wells["mean_daily_rpsy_mm"].to_numpy(),
            win_days=sp - 1,
            dry_thresh_mm=cfg.dry_day_thresh_mm,
            quantile=cfg.rain_free_noise_quantile,
        )
        if st_sp["noise_threshold_rel"] > 0:
            p95_by_span[sp] = float(st_sp["noise_threshold_rel"])
    if len(p95_by_span) >= 2:
        lx = np.log(np.array(list(p95_by_span.keys()), dtype=np.float64))
        ly = np.log(np.array(list(p95_by_span.values()), dtype=np.float64))
        noise_span_alpha = float(np.polyfit(lx, ly, 1)[0])
    else:
        noise_span_alpha = 0.80
    noise_stats["noise_span_alpha"] = noise_span_alpha
    noise_stats["p95_by_span"] = {str(k): v for k, v in p95_by_span.items()}

    # Also compute noise floor for RpSyu for consistent Stage 2 sensitivity comparison
    mean_rpsyu = np.nanmean(rpsyu_mm, axis=1)
    noise_rpsyu = compute_rain_free_window_noise(
        rpsyu_mm,
        ppt_mm,
        rpsy_dates,
        ppt_dates,
        mean_rpsyu,
        win_days=w_rec,
        dry_thresh_mm=cfg.dry_day_thresh_mm,
        quantile=cfg.rain_free_noise_quantile,
    )
    noise_rpsyu["noise_span_alpha"] = noise_span_alpha

    if len(df_rf) >= 30:
        rho, pval = stats.spearmanr(df_rf["days_since_rain"], df_rf["rel_rpsy_daily"])
    else:
        rho, pval = float("nan"), float("nan")

    # Rain-free binned summary table
    bins = [3, 5, 7, 10, 14, 21, 999]
    labels = ["3-4", "5-6", "7-9", "10-13", "14-20", "21+"]
    rf_summary = pd.DataFrame()
    if not df_rf.empty:
        df_rf["dsr_bin"] = pd.cut(df_rf["days_since_rain"], bins=bins, labels=labels, right=False)
        rf_summary = (
            df_rf.groupby("dsr_bin", observed=True)["rel_rpsy_daily"]
            .agg(
                n_obs="count",
                median="median",
                iqr=lambda s: float(np.percentile(s, 75) - np.percentile(s, 25)),
                p90=lambda s: float(np.percentile(s, 90)),
                p95=lambda s: float(np.percentile(s, 95)),
            )
            .reset_index()
        )

    _plot_stage1_figures(
        cfg,
        df_wells,
        df_rf,
        df_lag,
        rpsy_dates,
        rpsy_mm,
        ppt_dates,
        ppt_mm,
        gwl_dates,
        depth_clean_ft,
    )

    # Save tables
    df_wells.to_parquet(cfg.out_dir / "stage1_well_summary.parquet", index=False)
    df_wells.to_csv(cfg.out_dir / "stage1_well_summary.csv", index=False)
    rf_summary.to_parquet(cfg.out_dir / "stage1_rain_free_diagnostics.parquet", index=False)
    rf_summary.to_csv(cfg.out_dir / "stage1_rain_free_diagnostics.csv", index=False)
    df_lag.to_parquet(cfg.out_dir / "stage1_lag_diagnostics.parquet", index=False)
    df_lag.to_csv(cfg.out_dir / "stage1_lag_diagnostics.csv", index=False)

    valid_peaks = df_wells.loc[df_wells["peak_lag_days"] >= 0, "peak_lag_days"]
    summary = {
        "n_total_wells": int(len(df_wells)),
        "n_clear_artifact": int(df_wells["flag_clear_artifact"].sum()),
        "n_any_confounder": int(df_wells["flag_any_confounder"].sum()),
        "n_confined": int(df_wells["flag_confined"].sum()),
        "n_aqfr_missing_kept": int(df_wells["flag_aqfr_missing"].sum()),
        "n_stream_near": int(df_wells["flag_stream_near"].sum()),
        "n_pumping_irrigation": int(df_wells["flag_pumping_irrigation"].sum()),
        "n_snowmelt": int(df_wells["flag_snowmelt"].sum()),
        "n_trapped_air": int(df_wells["flag_trapped_air"].sum()),
        "n_gwl_sentinel": int(df_wells["flag_gwl_sentinel"].sum()),
        "n_smap_overlap_wells": int((df_wells["smap_l3e_valid_days"] >= 30).sum()),
        "median_usable_years": float(df_wells["usable_years"].median()),
        "median_peak_lag_days": float(valid_peaks.median()) if len(valid_peaks) else float("nan"),
        "median_response_duration_p75": med_dur,
        "recommended_response_window_days": w_rec,
        "rain_free_spearman_rho": float(rho),
        "rain_free_spearman_p": float(pval),
        "noise_floor_rpsy_rel": noise_stats,
        "noise_floor_rpsyu_rel": noise_rpsyu,
        "peak_rss_mb": float(get_peak_rss_mb()),
    }
    with open(cfg.out_dir / "stage1_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(
        f"[Stage 1] Complete: 485 wells flagged (clear_artifact={summary['n_clear_artifact']}, "
        f"smap_wells={summary['n_smap_overlap_wells']}); W_rec={w_rec} d; "
        f"noise P95={noise_stats['noise_threshold_rel']:.3f}; rho={rho:.4f}."
    )
    return summary
