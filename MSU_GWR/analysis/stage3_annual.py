"""Stage 3: Annual water-year concentration (Gini) and storm spacing/clustering analysis.

Evaluates Expectation 3 across full water-year records strictly omitting soil
moisture (a mediator of rainfall timing), implementing post-audit econometric
and hydrometric safeguards:
- Pure within-well interactions (Giesselmann & Schmidt-Catran, 2022) isolating
  year-to-year clustering within each well from between-well climate heterogeneity
- Optional within-well quadratic curvature controls (Ganzach, 1997)
- Exogenous prior-year precipitation memory (`lag1_log_ppt_annual`) preventing
  short-T Nickell (1981) dynamic-panel bias and avoiding well/year attrition
- Boundary-free clustering metrics: continuous-series 7-day storm clustering
  fraction (`clust_rain_7d`) and wrapped full-year Goh-Barabasi burstiness
  (`dry_burstiness_05mm_wrapped`), plus wet-day Gini (`ppt_gini_wet`) and `sdii_mm`
- Strict singleton removal prior to centering/quantiles, within-well [P20, P80]
  contrast support, empty-stratum NaN safety, HUC-2 cluster reliability flags,
  and model-free 2x2 within-well Difference-in-Differences (DiD) validation.
"""

from __future__ import annotations

import json
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.anti_leakage import (
    assert_in_support_contrast,
    assert_no_soil_moisture_in_stage3,
    assert_within_well_target,
)
from analysis.config import AnalysisConfig, get_peak_rss_mb
from analysis.io_utils import (
    load_malakar_recharge,
    load_pet_daily,
    load_prism_daily,
    load_well_metadata,
)
from analysis.modeling_utils import FEOLSResult, fit_fe_ols, fit_rcs_spec, transform_rcs
from analysis.stage1_qc import compute_days_since_rain


def compute_gini(vals: np.ndarray) -> float:
    """Compute exact Gini coefficient over non-negative daily precipitation totals."""
    v = np.asarray(vals, dtype=np.float64)
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 2:
        return float("nan")
    v = np.maximum(v, 0.0)
    tot = float(np.sum(v))
    if tot <= 0.0:
        return float("nan")
    s = np.sort(v, kind="mergesort")
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float(np.sum((2.0 * idx - n - 1.0) * s) / (n * tot))


def _episode_gaps(ppt_row: np.ndarray, thresh_mm: float, wrap_boundary: bool = False) -> np.ndarray:
    """Return inter-storm dry-spell durations (days) for episodes >= thresh_mm.

    When `wrap_boundary=True`, appends the combined pre-first + post-last dry gap
    `(len(ppt_row) - 1 - ends[-1]) + starts[0]` so storms clustered inside a single
    monsoon/winter window are never misclassified as regularly spaced.
    """
    wet = np.isfinite(ppt_row) & (ppt_row >= thresh_mm)
    if int(np.sum(wet)) < 2:
        return np.array([], dtype=np.float64)
    padded = np.concatenate(([False], wet, [False]))
    starts = np.where(~padded[:-1] & padded[1:])[0]
    ends = np.where(padded[:-1] & ~padded[1:])[0] - 1
    if len(starts) < 2:
        return np.array([], dtype=np.float64)
    internal = (starts[1:] - ends[:-1] - 1).astype(np.float64)
    if not wrap_boundary:
        return internal
    boundary_gap = float((len(ppt_row) - 1 - ends[-1]) + starts[0])
    return np.append(internal, boundary_gap)


def compute_mean_dry_interval(ppt_row: np.ndarray, thresh_mm: float = 0.5) -> float:
    """Compute mean dry-spell duration (days) between distinct wet episodes."""
    gaps = _episode_gaps(ppt_row, thresh_mm, wrap_boundary=False)
    return float(np.mean(gaps)) if len(gaps) >= 1 else float("nan")


def compute_wy_timing_metrics(
    ppt_wy: np.ndarray,
    prev_dsr5_wy: np.ndarray | None = None,
) -> dict[str, float]:
    """Compute annual precipitation concentration, spacing, intensity, and boundary-free clustering."""
    ok_p = np.isfinite(ppt_wy)
    pv = ppt_wy[ok_p]
    gini_all = compute_gini(pv)
    wet_vals = pv[pv >= 0.5]
    gini_wet = compute_gini(wet_vals) if len(wet_vals) >= 5 else float("nan")
    sdii_mm = float(np.mean(wet_vals)) if len(wet_vals) >= 3 else float("nan")
    wet_day_frac = float(len(wet_vals) / len(pv)) if len(pv) > 0 else float("nan")

    g05 = _episode_gaps(ppt_wy, 0.5, wrap_boundary=False)
    g10 = _episode_gaps(ppt_wy, 1.0, wrap_boundary=False)
    g50 = _episode_gaps(ppt_wy, 5.0, wrap_boundary=False)
    g05_w = _episode_gaps(ppt_wy, 0.5, wrap_boundary=True)
    g50_w = _episode_gaps(ppt_wy, 5.0, wrap_boundary=True)

    def _burst(g: np.ndarray) -> float:
        if len(g) < 3:
            return float("nan")
        mu = float(np.mean(g))
        sd = float(np.std(g))
        return float((sd - mu) / (sd + mu)) if (sd + mu) > 1e-12 else float("nan")

    # Boundary-free 7-day clustering fraction of >=5 mm rainfall (uses continuous multi-year dsr5)
    big = ok_p & (ppt_wy >= 5.0)
    p_big_tot = float(np.sum(ppt_wy[big])) if np.any(big) else 0.0
    if p_big_tot > 0.0 and prev_dsr5_wy is not None:
        clust_mask = big & np.isfinite(prev_dsr5_wy) & (prev_dsr5_wy <= 7.0)
        clust_rain_7d = float(np.sum(ppt_wy[clust_mask]) / p_big_tot)
    elif p_big_tot > 0.0:
        # Fallback if called on standalone single-WY array without continuous context
        dsr5_local = compute_days_since_rain(ppt_wy, 5.0)
        prev_local = np.empty_like(dsr5_local)
        prev_local[0] = np.nan
        prev_local[1:] = dsr5_local[:-1] + 1.0
        clust_mask = big & np.isfinite(prev_local) & (prev_local <= 7.0)
        clust_rain_7d = float(np.sum(ppt_wy[clust_mask]) / p_big_tot)
    else:
        clust_rain_7d = float("nan")

    return {
        "ppt_gini": gini_all,
        "ppt_gini_wet": gini_wet,
        "sdii_mm": sdii_mm,
        "wet_day_frac": wet_day_frac,
        "mean_dry_interval_05mm": float(np.mean(g05)) if len(g05) >= 1 else float("nan"),
        "mean_dry_interval_10mm": float(np.mean(g10)) if len(g10) >= 1 else float("nan"),
        "mean_dry_interval_5mm": float(np.mean(g50)) if len(g50) >= 1 else float("nan"),
        "dry_burstiness_05mm": _burst(g05),
        "dry_burstiness_05mm_wrapped": _burst(g05_w),
        "dry_burstiness_5mm_wrapped": _burst(g50_w),
        "clust_frac_5mm": float(np.mean(g50 <= 3.0)) if len(g50) >= 2 else float("nan"),
        "clust_rain_7d": clust_rain_7d,
    }


def aggregate_water_years(
    meta_m: pd.DataFrame,
    rpsy_dates: np.ndarray,
    rpsy_mm: np.ndarray,
    rpsyu_mm: np.ndarray | None,
    ppt_dates: np.ndarray,
    ppt_mm: np.ndarray,
    pet_dates: np.ndarray,
    pet_mm: np.ndarray,
    cfg: AnalysisConfig,
) -> pd.DataFrame:
    """Aggregate complete/near-complete Oct-Sep water years per well with continuous boundary metrics."""
    dt_idx = pd.to_datetime(rpsy_dates.astype(str))
    months = dt_idx.month.to_numpy(dtype=np.int32)
    years = dt_idx.year.to_numpy(dtype=np.int32)
    water_years = np.where(months >= 10, years + 1, years)
    cool_mask_grid = np.isin(months, [10, 11, 12, 1, 2, 3])

    ppt_map = {d: i for i, d in enumerate(ppt_dates)}
    pet_map = {d: i for i, d in enumerate(pet_dates)}
    p_cols = np.array([ppt_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    e_cols = np.array([pet_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    vp = p_cols >= 0
    ve = e_cols >= 0

    # Also build full PRISM water-year lookup so exogenous lag1_log_ppt_annual loses zero WYs
    ppt_dt = pd.to_datetime(ppt_dates.astype(str))
    ppt_m = ppt_dt.month.to_numpy(dtype=np.int32)
    ppt_y = ppt_dt.year.to_numpy(dtype=np.int32)
    ppt_wys = np.where(ppt_m >= 10, ppt_y + 1, ppt_y)
    ppt_wy_slices = {int(wy): np.where(ppt_wys == wy)[0] for wy in sorted(np.unique(ppt_wys))}

    uniq_wys = sorted(np.unique(water_years))
    wy_slices = {int(wy): np.where(water_years == wy)[0] for wy in uniq_wys}

    rows: list[dict[str, Any]] = []
    n_w = len(meta_m)
    for i in range(n_w):
        mi = meta_m.iloc[i]
        p_full = ppt_mm[i].astype(np.float64)

        # Continuous multi-year days-since-rain on full PRISM timeline (zero Oct 1 edge censoring)
        dsr05_full = compute_days_since_rain(p_full, 0.5)
        dsr5_full = compute_days_since_rain(p_full, 5.0)
        prev_dsr5_full = np.empty_like(dsr5_full)
        prev_dsr5_full[0] = np.nan
        prev_dsr5_full[1:] = dsr5_full[:-1] + 1.0

        p_row = np.full(len(rpsy_dates), np.nan, dtype=np.float64)
        p_row[vp] = p_full[p_cols[vp]]
        dsr05_row = np.full(len(rpsy_dates), np.nan, dtype=np.float64)
        dsr05_row[vp] = dsr05_full[p_cols[vp]]
        prev_dsr5_row = np.full(len(rpsy_dates), np.nan, dtype=np.float64)
        prev_dsr5_row[vp] = prev_dsr5_full[p_cols[vp]]

        e_row = np.full(len(rpsy_dates), np.nan, dtype=np.float64)
        e_row[ve] = pet_mm[i, e_cols[ve]]
        r_row = rpsy_mm[i].astype(np.float64)
        ru_row = rpsyu_mm[i].astype(np.float64) if rpsyu_mm is not None else None

        # Precompute exogenous annual precipitation per WY on full PRISM record for lag1_log_ppt
        ppt_by_wy: dict[int, float] = {}
        for wy_p, p_idx in ppt_wy_slices.items():
            if len(p_idx) < 360:
                continue
            pv_w = p_full[p_idx]
            ok_pw = np.isfinite(pv_w)
            if int(np.sum(ok_pw)) >= cfg.wy_min_valid_ppt_days:
                tot_pw = float(np.sum(pv_w[ok_pw])) * (float(len(p_idx)) / float(np.sum(ok_pw)))
                if tot_pw > 1.0:
                    ppt_by_wy[wy_p] = tot_pw

        arid_idx = float(mi["aridity_index"])
        log_arid = float(np.log(np.clip(arid_idx, 0.05, 5.0))) if np.isfinite(arid_idx) else 0.0

        for wy in uniq_wys:
            wy_i = int(wy)
            idx = wy_slices[wy_i]
            n_days_wy = len(idx)
            if n_days_wy < 360:
                continue
            r_wy = r_row[idx]
            p_wy = p_row[idx]
            e_wy = e_row[idx]

            ok_r = np.isfinite(r_wy)
            ok_p = np.isfinite(p_wy)
            n_r = int(np.sum(ok_r))
            n_p = int(np.sum(ok_p))
            if n_r < cfg.wy_min_valid_rpsy_days or n_p < cfg.wy_min_valid_ppt_days:
                continue

            rpsy_sum = float(np.sum(r_wy[ok_r]))
            rpsy_ann = rpsy_sum * (float(n_days_wy) / float(n_r))
            # Share of annual RpSy arriving on rain-free days (>3d after >=0.5mm rain)
            dry_day_wy = np.isfinite(dsr05_row[idx]) & (dsr05_row[idx] > 3.0)
            rpsy_dry = float(np.sum(r_wy[ok_r & dry_day_wy]))
            rain_free_share = float(rpsy_dry / rpsy_sum) if rpsy_sum > 0.0 else float("nan")

            if ru_row is not None:
                ru_wy = ru_row[idx]
                ok_ru = np.isfinite(ru_wy)
                rpsyu_ann = (
                    float(np.sum(ru_wy[ok_ru])) * (float(n_days_wy) / float(np.sum(ok_ru)))
                    if int(np.sum(ok_ru)) >= cfg.wy_min_valid_rpsy_days
                    else float("nan")
                )
            else:
                rpsyu_ann = float("nan")

            ppt_ann = float(np.sum(p_wy[ok_p])) * (float(n_days_wy) / float(n_p))
            if ppt_ann <= 1.0:
                continue
            prev_p = ppt_by_wy.get(wy_i - 1, float("nan"))
            lag1_log_ppt = float(np.log(prev_p)) if np.isfinite(prev_p) and prev_p > 1.0 else float("nan")

            cool_p = float(np.nansum(p_wy[cool_mask_grid[idx]]))
            cool_share = float(np.clip(cool_p / float(np.sum(p_wy[ok_p])), 0.0, 1.0))
            pet_ann = (
                float(np.nanmean(e_wy)) * float(n_days_wy)
                if np.sum(np.isfinite(e_wy)) >= 300
                else float("nan")
            )

            tm = compute_wy_timing_metrics(p_wy, prev_dsr5_wy=prev_dsr5_row[idx])
            rows.append(
                {
                    "well_idx": int(mi["well_idx"]),
                    "site_no": str(mi["site_no"]),
                    "huc2": str(mi["huc2"]),
                    "aridity_class": int(mi["aridity_class"]),
                    "aridity_label": str(mi["aridity_label"]),
                    "aridity_index": arid_idx,
                    "log_aridity": log_arid,
                    "water_year": wy_i,
                    "n_valid_rpsy_days": n_r,
                    "n_valid_ppt_days": n_p,
                    "rpsy_annual_mm": rpsy_ann,
                    "rpsyu_annual_mm": rpsyu_ann,
                    "rain_free_rpsy_share": rain_free_share,
                    "ppt_annual_mm": ppt_ann,
                    "lag1_log_ppt_annual": lag1_log_ppt,
                    "cool_season_share": cool_share,
                    "pet_annual_mm": pet_ann,
                    **tm,
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    well_mean_r = df.groupby("well_idx")["rpsy_annual_mm"].transform("mean")
    df = df.loc[well_mean_r > 0].copy().reset_index(drop=True)
    mean_r_post = df.groupby("well_idx")["rpsy_annual_mm"].transform("mean")
    df["rel_rpsy_annual"] = df["rpsy_annual_mm"] / mean_r_post

    mean_ru_post = df.groupby("well_idx")["rpsyu_annual_mm"].transform("mean")
    df["rel_rpsyu_annual"] = np.where(
        np.isfinite(mean_ru_post) & (mean_ru_post > 0),
        df["rpsyu_annual_mm"] / mean_ru_post,
        np.nan,
    )

    df = df.sort_values(["well_idx", "water_year"]).reset_index(drop=True)
    prev_wy = df.groupby("well_idx")["water_year"].shift(1)
    prev_rel = df.groupby("well_idx")["rel_rpsy_annual"].shift(1)
    df["lag1_rel_rpsy_annual"] = np.where(prev_wy == (df["water_year"] - 1), prev_rel, np.nan)
    assert_within_well_target(df, "rel_rpsy_annual")
    return df


def compute_collinearity_audit(df: pd.DataFrame) -> dict[str, Any]:
    """Audit within-well correlation, VIF, and within-well variance shares."""
    def _pair_stats(sub: pd.DataFrame, c1: str, c2: str) -> dict[str, float]:
        s = sub[["well_idx", c1, c2]].dropna()
        vc = s.groupby("well_idx")["well_idx"].transform("count")
        s = s[vc >= 2]
        if len(s) < 20:
            return {
                "n_wy": int(len(s)),
                "raw_r": float("nan"),
                "within_r": float("nan"),
                "within_r2": float("nan"),
                "within_vif": float("nan"),
                "within_var_frac_c1": float("nan"),
                "within_var_frac_c2": float("nan"),
            }
        raw_r = float(np.corrcoef(s[c1], s[c2])[0, 1])
        d1 = s[c1] - s.groupby("well_idx")[c1].transform("mean")
        d2 = s[c2] - s.groupby("well_idx")[c2].transform("mean")
        w_r = float(np.corrcoef(d1, d2)[0, 1]) if np.std(d1) > 0 and np.std(d2) > 0 else float("nan")
        w_r2 = w_r * w_r if np.isfinite(w_r) else float("nan")
        vif = 1.0 / max(1.0 - w_r2, 1e-6) if np.isfinite(w_r2) else float("nan")
        vf1 = float(np.var(d1) / max(np.var(s[c1]), 1e-12))
        vf2 = float(np.var(d2) / max(np.var(s[c2]), 1e-12))
        return {
            "n_wy": int(len(s)),
            "raw_r": raw_r,
            "within_r": w_r,
            "within_r2": float(w_r2),
            "within_vif": float(vif),
            "within_var_frac_c1": vf1,
            "within_var_frac_c2": vf2,
        }

    return {
        "overall": _pair_stats(df, "ppt_gini", "mean_dry_interval_05mm"),
        "humid": _pair_stats(df[df["aridity_class"] == 5], "ppt_gini", "mean_dry_interval_05mm"),
        "non_humid": _pair_stats(df[df["aridity_class"] < 5], "ppt_gini", "mean_dry_interval_05mm"),
        "gini_vs_burstiness05_wrapped": _pair_stats(df, "ppt_gini", "dry_burstiness_05mm_wrapped"),
        "gini_wet_vs_clust7d": _pair_stats(df, "ppt_gini_wet", "clust_rain_7d"),
        "sdii_vs_clust7d": _pair_stats(df, "sdii_mm", "clust_rain_7d"),
        "gini_wet_vs_dry5mm": _pair_stats(df, "ppt_gini_wet", "mean_dry_interval_5mm"),
    }


def compute_nonparametric_did(
    df_wy: pd.DataFrame,
    spec_name: str,
    y_col: str,
    conc_col: str,
    spacing_col: str,
    higher_is_clustered: bool,
    cfg: AnalysisConfig,
    min_wy_per_well: int = 4,
    reps: int | None = None,
) -> dict[str, Any]:
    """Model-free 2x2 within-well DiD on residualized y (after well FE + spline logP + cool + PET + lag1_log_ppt)."""
    req = [y_col, "ppt_annual_mm", conc_col, spacing_col, "cool_season_share", "pet_annual_mm", "lag1_log_ppt_annual"]
    sub = df_wy.dropna(subset=req).copy()
    vc = sub.groupby("well_idx")["well_idx"].transform("count")
    sub = sub[vc >= min_wy_per_well].copy().reset_index(drop=True)
    if len(sub) < 40 or sub["well_idx"].nunique() < 5:
        return {
            "spec_name": spec_name,
            "conc_metric": conc_col,
            "spacing_metric": spacing_col,
            "did_clust_minus_isol": float("nan"),
            "ci95_low": float("nan"),
            "ci95_high": float("nan"),
            "inconclusive": True,
            "hi_minus_lo_clustered": float("nan"),
            "hi_minus_lo_isolated": float("nan"),
            "n_water_years": int(len(sub)),
            "n_wells": int(sub["well_idx"].nunique()) if len(sub) else 0,
            "n_huc2": int(sub["huc2"].nunique()) if len(sub) else 0,
            "base_within_r2": float("nan"),
        }

    log_p = np.log(sub["ppt_annual_mm"].to_numpy(dtype=np.float64))
    ppt_spec = fit_rcs_spec(log_p, "log_ppt", 3)

    def _did_once(d: pd.DataFrame, gcol: str = "well_idx") -> tuple[float, float, float, float]:
        bp, pn = transform_rcs(np.log(d["ppt_annual_mm"].to_numpy(dtype=np.float64)), ppt_spec)
        pet_s = d["pet_annual_mm"].to_numpy(dtype=np.float64)
        pet_z = (pet_s - np.mean(pet_s)) / (np.std(pet_s) or 1.0)
        Xc = np.hstack(
            [
                bp,
                np.column_stack(
                    [
                        d["cool_season_share"].to_numpy(dtype=np.float64),
                        pet_z,
                        d["lag1_log_ppt_annual"].to_numpy(dtype=np.float64),
                    ]
                ),
            ]
        )
        y = d[y_col].to_numpy(dtype=np.float64)
        g_codes = d[gcol].to_numpy(dtype=np.int64)
        rc = fit_fe_ols(Xc, y, g_codes, pn + ["cool", "zpet", "lag1_logP"])
        g_map = {gid: idx for idx, gid in enumerate(rc.group_ids)}
        gi = np.array([g_map.get(w, -1) for w in g_codes], dtype=np.int64)
        ok = gi >= 0
        resid = y[ok] - (rc.alpha_by_group[gi[ok]] + Xc[ok] @ rc.beta)
        dc = d[conc_col].to_numpy(dtype=np.float64)[ok] - d.groupby(gcol)[conc_col].transform("mean").to_numpy(dtype=np.float64)[ok]
        ds = d[spacing_col].to_numpy(dtype=np.float64)[ok] - d.groupby(gcol)[spacing_col].transform("mean").to_numpy(dtype=np.float64)[ok]
        hi_c = dc >= 0.0
        clust = (ds >= 0.0) if higher_is_clustered else (ds < 0.0)
        m11 = resid[hi_c & clust]
        m01 = resid[(~hi_c) & clust]
        m10 = resid[hi_c & (~clust)]
        m00 = resid[(~hi_c) & (~clust)]
        if min(len(m11), len(m01), len(m10), len(m00)) < 5:
            return float("nan"), float("nan"), float("nan"), float(rc.within_r2)
        d_cl = float(np.mean(m11) - np.mean(m01))
        d_is = float(np.mean(m10) - np.mean(m00))
        return d_cl - d_is, d_cl, d_is, float(rc.within_r2)

    did_pt, d_cl_pt, d_is_pt, base_r2 = _did_once(sub)
    b_reps = cfg.bootstrap_reps if reps is None else reps
    rng = np.random.default_rng(cfg.seed + 31)
    regions = sorted(sub["huc2"].astype(str).unique())
    reg_idx = {r: np.where(sub["huc2"].astype(str).to_numpy() == r)[0] for r in regions}
    max_w = int(sub["well_idx"].max()) + 1
    well_arr = sub["well_idx"].to_numpy(dtype=np.int64)

    b_vals: list[float] = []
    for _ in range(b_reps):
        drawn = rng.choice(regions, size=len(regions), replace=True)
        il, wl = [], []
        for slot, r in enumerate(drawn):
            ri = reg_idx[r]
            il.append(ri)
            wl.append(well_arr[ri] + slot * max_w)
        db = sub.iloc[np.concatenate(il)].copy()
        db["boot_w"] = np.concatenate(wl)
        bv, _, _, _ = _did_once(db, gcol="boot_w")
        if np.isfinite(bv):
            b_vals.append(bv)
    arr = np.asarray(b_vals, dtype=np.float64)
    lo, hi = np.percentile(arr, [2.5, 97.5]) if len(arr) >= 20 else (float("nan"), float("nan"))
    return {
        "spec_name": spec_name,
        "conc_metric": conc_col,
        "spacing_metric": spacing_col,
        "did_clust_minus_isol": float(did_pt),
        "ci95_low": float(lo),
        "ci95_high": float(hi),
        "inconclusive": bool(lo <= 0.0 <= hi) if np.isfinite(lo) else True,
        "hi_minus_lo_clustered": float(d_cl_pt),
        "hi_minus_lo_isolated": float(d_is_pt),
        "n_water_years": int(len(sub)),
        "n_wells": int(sub["well_idx"].nunique()),
        "n_huc2": int(len(regions)),
        "base_within_r2": float(base_r2),
    }


def _fit_stage3_ols_once(
    df: pd.DataFrame,
    y_col: str,
    conc_col: str,
    spacing_col: str,
    higher_is_clustered: bool,
    c_wsd: float,
    s_wsd: float,
    c_bmean: float,
    c_bsd: float,
    s_bmean: float,
    s_bsd: float,
    dzs_p20: float,
    dzs_p80: float,
    pet_mean: float,
    pet_std: float,
    log_a_mean: float,
    ppt_spline_spec,
    use_ppt_spline: bool = True,
    memory_mode: str = "lag1_log_ppt",
    pure_within_interaction: bool = True,
    include_quadratics: bool = True,
    include_aridity_interactions: bool = True,
    wy_categories: list[int] | None = None,
    group_col: str = "well_idx",
) -> tuple[FEOLSResult, dict[str, float], dict[str, float]]:
    """Fit pure within-well FE Stage 3 OLS and return Expectation 3 contrasts + well-clustered SEs."""
    c_raw = df[conc_col].to_numpy(dtype=np.float64)
    s_raw = df[spacing_col].to_numpy(dtype=np.float64)
    c_bar = df.groupby(group_col)[conc_col].transform("mean").to_numpy(dtype=np.float64)
    s_bar = df.groupby(group_col)[spacing_col].transform("mean").to_numpy(dtype=np.float64)

    # Pure within-well standardized deviations (in units of within-well SD)
    dzc = (c_raw - c_bar) / c_wsd
    dzs = (s_raw - s_bar) / s_wsd
    bc = (c_bar - c_bmean) / c_bsd
    bs = (s_bar - s_bmean) / s_bsd

    log_p = np.log(df["ppt_annual_mm"].to_numpy(dtype=np.float64))
    cool = df["cool_season_share"].to_numpy(dtype=np.float64)
    z_pet = (df["pet_annual_mm"].to_numpy(dtype=np.float64) - pet_mean) / pet_std
    la_c = df["log_aridity"].to_numpy(dtype=np.float64) - log_a_mean

    if use_ppt_spline:
        bp, p_names = transform_rcs(log_p, ppt_spline_spec)
        cols_list = [bp]
        feat_names = list(p_names)
    else:
        cols_list = [log_p[:, None]]
        feat_names = ["log_ppt_annual"]

    k0 = len(feat_names)
    if pure_within_interaction:
        # Giesselmann & Schmidt-Catran (2022) pure within-well interaction + between*within cross-terms
        int_cs = dzc * dzs
        cols_list.append(np.column_stack([dzc, dzs, int_cs, bc * dzs, bs * dzc]))
        feat_names.extend(["dz_conc", "dz_spacing", "dz_conc_x_dz_spacing", "b_conc_x_dz_spacing", "b_spacing_x_dz_conc"])
    else:
        zc_p = (c_raw - c_bmean) / c_bsd
        zs_p = (s_raw - s_bmean) / s_bsd
        int_cs = zc_p * zs_p
        cols_list.append(np.column_stack([zc_p, zs_p, int_cs]))
        feat_names.extend(["z_conc", "z_spacing", "z_conc_x_z_spacing"])

    idx_c = k0
    idx_s = k0 + 1
    idx_cs = k0 + 2

    idx_ca = idx_sa = idx_csa = -1
    if include_aridity_interactions:
        idx_ca = len(feat_names)
        idx_sa = idx_ca + 1
        idx_csa = idx_ca + 2
        cols_list.append(np.column_stack([dzc * la_c, dzs * la_c, int_cs * la_c]))
        feat_names.extend(["dz_conc_x_log_aridity", "dz_spacing_x_log_aridity", "dz_int_x_log_aridity"])

    if include_quadratics:
        # Ganzach (1997) safeguard preventing curved main effects from leaking into interaction
        cols_list.append(np.column_stack([dzc * dzc, dzs * dzs]))
        feat_names.extend(["dz_conc_sq", "dz_spacing_sq"])

    cols_list.append(np.column_stack([cool, z_pet]))
    feat_names.extend(["cool_season_share", "z_pet_annual"])

    if memory_mode == "lag1_log_ppt":
        cols_list.append(df["lag1_log_ppt_annual"].to_numpy(dtype=np.float64)[:, None])
        feat_names.append("lag1_log_ppt_annual")
    elif memory_mode == "lag1_rel_rpsy":
        cols_list.append(df["lag1_rel_rpsy_annual"].to_numpy(dtype=np.float64)[:, None])
        feat_names.append("lag1_rel_rpsy_annual")

    if wy_categories is not None and len(wy_categories) > 1:
        wy_arr = df["water_year"].to_numpy(dtype=np.int64)
        wy_mat = np.column_stack([(wy_arr == wv).astype(np.float64) for wv in wy_categories[1:]])
        cols_list.append(wy_mat)
        feat_names.extend([f"wy_{wv}" for wv in wy_categories[1:]])

    assert_no_soil_moisture_in_stage3(feat_names)
    X = np.hstack(cols_list)
    y = df[y_col].to_numpy(dtype=np.float64)
    res = fit_fe_ols(X, y, df[group_col].to_numpy(dtype=np.int64), feat_names)

    b = res.beta
    se = res.se_well
    b_c, b_s, b_cs = float(b[idx_c]), float(b[idx_s]), float(b[idx_cs])
    b_ca = float(b[idx_ca]) if idx_ca >= 0 else 0.0
    b_csa = float(b[idx_csa]) if idx_csa >= 0 else 0.0

    zs_clust = dzs_p80 if higher_is_clustered else dzs_p20
    zs_isol = dzs_p20 if higher_is_clustered else dzs_p80
    dz_span = zs_clust - zs_isol

    def _conc_slope(zs_val: float, la_val: float) -> float:
        return float(b_c + b_cs * zs_val + b_ca * la_val + b_csa * zs_val * la_val)

    eff_clust = _conc_slope(zs_clust, 0.0)
    eff_isol = _conc_slope(zs_isol, 0.0)
    diff_all = eff_clust - eff_isol

    # Only compute humid / non-humid split contrasts when BOTH strata are actually present
    hum_m = df["aridity_class"].to_numpy() == 5
    non_m = df["aridity_class"].to_numpy() < 5
    if include_aridity_interactions and int(np.sum(hum_m)) >= 10 and int(np.sum(non_m)) >= 10:
        la_hum = float(np.mean(la_c[hum_m]))
        la_non = float(np.mean(la_c[non_m]))
        diff_hum = _conc_slope(zs_clust, la_hum) - _conc_slope(zs_isol, la_hum)
        diff_non = _conc_slope(zs_clust, la_non) - _conc_slope(zs_isol, la_non)
    else:
        diff_hum = float("nan")
        diff_non = float("nan")

    contrasts = {
        "conc_1sd_at_clustered": eff_clust,
        "conc_1sd_at_isolated": eff_isol,
        "conc_diff_clustered_minus_isolated": diff_all,
        "spacing_1sd_at_mean_conc": b_s,
        "conc_diff_humid": diff_hum,
        "conc_diff_nonhumid": diff_non,
        "log_ppt_elasticity": float(b[0]) if not use_ppt_spline else float("nan"),
    }
    well_se_map = {
        "conc_diff_clustered_minus_isolated": abs(dz_span) * float(se[idx_cs]),
        "spacing_1sd_at_mean_conc": float(se[idx_s]),
        "log_ppt_elasticity": float(se[0]) if not use_ppt_spline else float("nan"),
    }
    return res, contrasts, well_se_map


def fit_stage3_spec(
    df_wy: pd.DataFrame,
    spec_name: str,
    y_col: str,
    conc_col: str,
    spacing_col: str,
    higher_is_clustered: bool,
    cfg: AnalysisConfig,
    use_ppt_spline: bool = True,
    memory_mode: str = "lag1_log_ppt",
    pure_within_interaction: bool = True,
    include_quadratics: bool = True,
    include_aridity_interactions: bool | None = None,
    include_year_fe: bool = False,
    min_wy_per_well: int = 2,
    reps: int | None = None,
) -> tuple[pd.DataFrame, FEOLSResult]:
    """Fit post-audit Stage 3 FE model + HUC-2 block bootstrap for one specification."""
    req = [
        y_col,
        "ppt_annual_mm",
        conc_col,
        spacing_col,
        "cool_season_share",
        "pet_annual_mm",
        "log_aridity",
    ]
    if memory_mode == "lag1_log_ppt":
        req.append("lag1_log_ppt_annual")
    elif memory_mode == "lag1_rel_rpsy":
        req.append("lag1_rel_rpsy_annual")

    sub = df_wy.dropna(subset=req).copy()
    # CRITICAL FIX 4a: Drop singleton (and <min_wy_per_well) wells BEFORE computing scalers & quantiles
    vc = sub.groupby("well_idx")["well_idx"].transform("count")
    sub = sub[vc >= max(2, int(min_wy_per_well))].copy().reset_index(drop=True)

    if len(sub) < 40 or sub["well_idx"].nunique() < 5:
        empty_res = FEOLSResult(
            beta=np.array([]),
            se_well=np.array([]),
            feature_names=[],
            group_ids=np.array([]),
            alpha_by_group=np.array([]),
            n_obs=len(sub),
            n_wells=int(sub["well_idx"].nunique()) if len(sub) else 0,
            n_wells_dropped_singleton=0,
            within_r2=float("nan"),
            rmse_within=float("nan"),
        )
        return pd.DataFrame(), empty_res

    # Auto-disable 3-way log_aridity inside narrow single-aridity strata (Fix 4b)
    if include_aridity_interactions is None:
        has_both_classes = (
            int(np.sum(sub["aridity_class"] == 5)) >= 15
            and int(np.sum(sub["aridity_class"] < 5)) >= 15
        )
        include_aridity_interactions = bool(has_both_classes)

    # Compute strictly estimation-sample within-well & between-well scalers
    c_bar_s = sub.groupby("well_idx")[conc_col].transform("mean")
    s_bar_s = sub.groupby("well_idx")[spacing_col].transform("mean")
    dc_s = (sub[conc_col] - c_bar_s).to_numpy(dtype=np.float64)
    ds_s = (sub[spacing_col] - s_bar_s).to_numpy(dtype=np.float64)

    c_wsd = float(np.std(dc_s)) or 1.0
    s_wsd = float(np.std(ds_s)) or 1.0
    c_bmean = float(np.mean(sub[conc_col]))
    c_bsd = float(np.std(sub[conc_col])) or 1.0
    s_bmean = float(np.mean(sub[spacing_col]))
    s_bsd = float(np.std(sub[spacing_col])) or 1.0

    # Strictly in-support within-well [P20, P80] contrast bounds
    dzs_all = ds_s / s_wsd
    dzs_p20, dzs_p80 = np.percentile(dzs_all, [20.0, 80.0])
    assert_in_support_contrast(dzs_all, float(dzs_p20), float(dzs_p80), f"within_{spacing_col}")

    pet_mean = float(np.mean(sub["pet_annual_mm"]))
    pet_std = float(np.std(sub["pet_annual_mm"])) or 1.0
    log_a_mean = float(np.mean(sub["log_aridity"]))
    ppt_spec = fit_rcs_spec(np.log(sub["ppt_annual_mm"].to_numpy(dtype=np.float64)), "log_ppt", 3)
    wy_cats = sorted(int(w) for w in sub["water_year"].unique()) if include_year_fe else None

    point_res, point_c, well_se_map = _fit_stage3_ols_once(
        sub,
        y_col,
        conc_col,
        spacing_col,
        higher_is_clustered,
        c_wsd,
        s_wsd,
        c_bmean,
        c_bsd,
        s_bmean,
        s_bsd,
        float(dzs_p20),
        float(dzs_p80),
        pet_mean,
        pet_std,
        log_a_mean,
        ppt_spec,
        use_ppt_spline=use_ppt_spline,
        memory_mode=memory_mode,
        pure_within_interaction=pure_within_interaction,
        include_quadratics=include_quadratics,
        include_aridity_interactions=include_aridity_interactions,
        wy_categories=wy_cats,
    )

    b_reps = cfg.bootstrap_reps if reps is None else reps
    rng = np.random.default_rng(cfg.seed)
    huc_series = sub["huc2"].astype(str)
    regions = sorted(huc_series.unique())
    n_reg = len(regions)
    reg_idx = {r: np.where(huc_series.to_numpy() == r)[0] for r in regions}
    huc_well_counts = sub.groupby(huc_series)["well_idx"].nunique()
    max_huc2_share = float(huc_well_counts.max() / max(huc_well_counts.sum(), 1))
    huc2_ci_reliable = bool((n_reg >= 8) and (max_huc2_share <= 0.50))

    max_w = int(sub["well_idx"].max()) + 1
    well_arr = sub["well_idx"].to_numpy(dtype=np.int64)

    boot_dict: dict[str, list[float]] = {k: [] for k in point_c}
    for _ in range(b_reps):
        drawn = rng.choice(regions, size=n_reg, replace=True)
        idx_l, bw_l = [], []
        for slot, r in enumerate(drawn):
            ri = reg_idx[r]
            idx_l.append(ri)
            bw_l.append(well_arr[ri] + slot * max_w)
        df_b = sub.iloc[np.concatenate(idx_l)].copy()
        df_b["boot_well_idx"] = np.concatenate(bw_l)
        _, bc, _ = _fit_stage3_ols_once(
            df_b,
            y_col,
            conc_col,
            spacing_col,
            higher_is_clustered,
            c_wsd,
            s_wsd,
            c_bmean,
            c_bsd,
            s_bmean,
            s_bsd,
            float(dzs_p20),
            float(dzs_p80),
            pet_mean,
            pet_std,
            log_a_mean,
            ppt_spec,
            use_ppt_spline=use_ppt_spline,
            memory_mode=memory_mode,
            pure_within_interaction=pure_within_interaction,
            include_quadratics=include_quadratics,
            include_aridity_interactions=include_aridity_interactions,
            wy_categories=wy_cats,
            group_col="boot_well_idx",
        )
        for k, v in bc.items():
            boot_dict[k].append(v)

    rows = []
    for k, est in point_c.items():
        if not np.isfinite(est):
            continue
        arr = np.asarray(boot_dict[k], dtype=np.float64)
        arr = arr[np.isfinite(arr)]
        lo, hi = (
            np.percentile(arr, [2.5, 97.5]) if len(arr) >= 20 else (float("nan"), float("nan"))
        )
        se = float(np.std(arr, ddof=1)) if len(arr) >= 20 else float("nan")
        w_se = float(well_se_map.get(k, float("nan")))
        w_t = float(est / w_se) if (np.isfinite(w_se) and w_se > 1e-12) else float("nan")
        rows.append(
            {
                "spec_name": spec_name,
                "conc_metric": conc_col,
                "spacing_metric": spacing_col,
                "effect_name": k,
                "estimate": float(est),
                "boot_se": se,
                "ci95_low": float(lo),
                "ci95_high": float(hi),
                "well_cluster_se": w_se,
                "well_cluster_t": w_t,
                "inconclusive": bool(lo <= 0.0 <= hi) if np.isfinite(lo) else True,
                "n_water_years": int(point_res.n_obs),
                "n_wells": int(point_res.n_wells),
                "n_huc2": int(n_reg),
                "max_huc2_share": float(max_huc2_share),
                "huc2_ci_reliable": huc2_ci_reliable,
                "within_r2": float(point_res.within_r2),
            }
        )
    return pd.DataFrame(rows), point_res


def _plot_stage3_figures(
    cfg: AnalysisConfig, df_wy: pd.DataFrame, collin: dict[str, Any], eff_df: pd.DataFrame
) -> None:
    """Create Stage 3 collinearity and post-audit pure-within-well Expectation 3 forest plot."""
    sub = df_wy[["well_idx", "ppt_gini", "mean_dry_interval_05mm", "aridity_class"]].dropna()
    g_dm = sub["ppt_gini"] - sub.groupby("well_idx")["ppt_gini"].transform("mean")
    d_dm = sub["mean_dry_interval_05mm"] - sub.groupby("well_idx")["mean_dry_interval_05mm"].transform("mean")
    fig, ax = plt.subplots(figsize=(6.8, 4.8))
    hum = sub["aridity_class"].to_numpy() == 5
    ax.scatter(d_dm[hum], g_dm[hum], s=5, alpha=0.22, color="#2b8cbe", label="Humid")
    ax.scatter(d_dm[~hum], g_dm[~hum], s=8, alpha=0.45, color="#d95f02", label="Non-humid")
    ax.axhline(0, color="grey", lw=0.7)
    ax.axvline(0, color="grey", lw=0.7)
    ax.set_xlabel("Within-well demeaned mean dry interval (days)")
    ax.set_ylabel("Within-well demeaned daily precip Gini")
    r_ov = collin["overall"]["within_r"]
    vif_ov = collin["overall"]["within_vif"]
    ax.set_title(f"Stage 3 Collinearity Check: Within-Well r={r_ov:.3f}, VIF={vif_ov:.2f}")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(cfg.fig_dir / "fig_stage3_gini_spacing_collinearity.png", dpi=200)
    plt.close(fig)

    sub_e = eff_df[eff_df["effect_name"] == "conc_diff_clustered_minus_isolated"].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9.0, 5.4))
    y = np.arange(len(sub_e))
    ax.axvline(0.0, color="black", ls="--", lw=1.0)
    for yi, r in sub_e.iterrows():
        est = float(r["estimate"])
        lo = float(r["ci95_low"])
        hi = float(r["ci95_high"])
        mface = "#1b7837" if not bool(r["inconclusive"]) else "#ffffff"
        ax.errorbar(
            est,
            yi,
            xerr=[[max(0.0, est - lo)], [max(0.0, hi - est)]],
            fmt="o",
            color="#1b7837",
            markerfacecolor=mface,
            markeredgewidth=1.5,
            markersize=6.5,
            capsize=3.5,
        )
    ax.set_yticks(y)
    ax.set_yticklabels(sub_e["spec_name"], fontsize=8.5)
    ax.set_xlabel("Pure Within-Well Δ Conc. Effect (Clustered − Isolated, Within-Well P20/P80, 95% HUC-2 CI)")
    ax.set_title("Stage 3 Expectation 3 (Malakar 485 — Pure Within-Well + Quadratics + Exogenous Lag P)")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(cfg.fig_dir / "fig_stage3_concentration_spacing_effects.png", dpi=200)
    plt.close(fig)


def run_stage3(
    cfg: AnalysisConfig,
    stage2_gate: dict[str, Any],
    force: bool = False,
) -> dict[str, Any]:
    """Run post-audit Stage 3 annual concentration/spacing/clustering models on Malakar 485."""
    cfg.ensure_dirs()
    if not stage2_gate.get("passed", False) and not force:
        msg = {
            "status": "skipped_by_stage2_gate",
            "gate": stage2_gate,
            "peak_rss_mb": float(get_peak_rss_mb()),
        }
        with open(cfg.out_dir / "stage3_status.json", "w", encoding="utf-8") as f:
            json.dump(msg, f, indent=2)
        print("[Stage 3] Gated off because Stage 2 gate did not pass (use --force-stage3 to override).")
        return msg

    print("[Stage 3] Aggregating full 1982-2022 water years for Malakar 485 wells (post-audit Exp 3)...")
    df_s1 = pd.read_parquet(cfg.out_dir / "stage1_well_summary.parquet")
    df_meta = load_well_metadata(cfg)
    rpsy_dates, site_no_r, rpsy_mm, rpsyu_mm = load_malakar_recharge(cfg)

    meta_m = df_meta[df_meta["in_malakar"] == 1].copy().reset_index(drop=True)
    order_map = {s: i for i, s in enumerate(meta_m["site_no"])}
    meta_m = meta_m.iloc[[order_map[s] for s in site_no_r]].reset_index(drop=True)
    well_idx = meta_m["well_idx"].to_numpy(dtype=np.int64)

    ppt_dates, ppt_4km = load_prism_daily(cfg, well_idx, scale="4km")
    pet_dates, pet_mm = load_pet_daily(cfg, well_idx)

    df_wy = aggregate_water_years(
        meta_m, rpsy_dates, rpsy_mm, rpsyu_mm, ppt_dates, ppt_4km, pet_dates, pet_mm, cfg
    )
    flag_map = dict(zip(df_s1["site_no"], df_s1["flag_clear_artifact"]))
    conf_map = dict(zip(df_s1["site_no"], df_s1["flag_any_confounder"]))
    df_wy["flag_clear_artifact"] = df_wy["site_no"].map(flag_map).astype(bool)
    df_wy["flag_any_confounder"] = df_wy["site_no"].map(conf_map).astype(bool)
    df_wy.to_parquet(cfg.out_dir / "stage3_water_years.parquet", index=False)

    df_base = df_wy[~df_wy["flag_clear_artifact"]].copy().reset_index(drop=True)
    df_base["log_rel_rpsy_annual"] = np.log(np.maximum(df_base["rel_rpsy_annual"], 1e-3))

    collin = compute_collinearity_audit(df_base)
    with open(cfg.out_dir / "stage3_collinearity.json", "w", encoding="utf-8") as f:
        json.dump(collin, f, indent=2)

    # Comprehensive post-audit Stage 3 suite (13 specifications)
    # tuple: (name, df, ycol, ccol, scol, hi_cl, kwargs)
    specs: list[tuple[str, pd.DataFrame, str, str, str, bool, dict[str, Any]]] = [
        ("primary_gini_dry05", df_base, "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": True}),
        ("no_quads_gini_dry05", df_base, "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": False}),
        ("linear_logP_elasticity", df_base, "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": False, "include_quadratics": True}),
        ("gini_x_burst05_wrapped", df_base, "rel_rpsy_annual", "ppt_gini", "dry_burstiness_05mm_wrapped", True, {"use_ppt_spline": True, "include_quadratics": True}),
        ("gini_wet_x_clust7d", df_base, "rel_rpsy_annual", "ppt_gini_wet", "clust_rain_7d", True, {"use_ppt_spline": True, "include_quadratics": True}),
        ("sdii_x_clust7d", df_base, "rel_rpsy_annual", "sdii_mm", "clust_rain_7d", True, {"use_ppt_spline": True, "include_quadratics": True}),
        ("gini_wet_x_dry5mm", df_base, "rel_rpsy_annual", "ppt_gini_wet", "mean_dry_interval_5mm", False, {"use_ppt_spline": True, "include_quadratics": True}),
        ("log_rel_rpsy", df_base, "log_rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": True}),
        ("rpsyu_05mm", df_base, "rel_rpsyu_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": True}),
        ("spacing_10mm", df_base, "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_10mm", False, {"use_ppt_spline": True, "include_quadratics": True}),
        ("year_fe_gini_dry05", df_base, "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": True, "include_year_fe": True}),
        ("long_T8_lag_rpsy", df_base, "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": True, "memory_mode": "lag1_rel_rpsy", "min_wy_per_well": 8}),
        ("clean_wells_only", df_base[~df_base["flag_any_confounder"]].reset_index(drop=True), "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, {"use_ppt_spline": True, "include_quadratics": True}),
    ]
    eff_frames = []
    prim_ols: FEOLSResult | None = None
    for sname, df_s, ycol, ccol, scol, hi_cl, kw in specs:
        ef, res = fit_stage3_spec(df_s, sname, ycol, ccol, scol, hi_cl, cfg, **kw)
        if not ef.empty:
            eff_frames.append(ef)
        if sname == "primary_gini_dry05":
            prim_ols = res

    eff_df = pd.concat(eff_frames, ignore_index=True)
    eff_df.to_parquet(cfg.out_dir / "stage3_effects.parquet", index=False)
    eff_df.to_csv(cfg.out_dir / "stage3_effects.csv", index=False)
    if prim_ols is not None:
        pd.DataFrame(
            {
                "feature": prim_ols.feature_names,
                "beta": prim_ols.beta,
                "se_well": prim_ols.se_well,
            }
        ).to_csv(cfg.out_dir / "stage3_primary_coefficients.csv", index=False)

    # Model-free 2x2 within-well DiD validation across primary metric pairs
    did_rows = [
        compute_nonparametric_did(df_base, "malakar485__gini_x_dry05", "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, cfg),
        compute_nonparametric_did(df_base, "malakar485__gini_x_burst05_wrap", "rel_rpsy_annual", "ppt_gini", "dry_burstiness_05mm_wrapped", True, cfg),
        compute_nonparametric_did(df_base, "malakar485__gini_wet_x_clust7d", "rel_rpsy_annual", "ppt_gini_wet", "clust_rain_7d", True, cfg),
        compute_nonparametric_did(df_base, "malakar485__sdii_x_clust7d", "rel_rpsy_annual", "sdii_mm", "clust_rain_7d", True, cfg),
    ]
    pd.DataFrame(did_rows).to_csv(cfg.out_dir / "stage3_nonparametric_did.csv", index=False)

    _plot_stage3_figures(cfg, df_base, collin, eff_df)
    status = {
        "status": "completed",
        "forced": bool(force and not stage2_gate.get("passed", False)),
        "n_water_years_primary": int(len(df_base)),
        "median_rain_free_rpsy_share_humid": float(df_base.loc[df_base["aridity_class"] == 5, "rain_free_rpsy_share"].median()),
        "median_rain_free_rpsy_share_nonhumid": float(df_base.loc[df_base["aridity_class"] < 5, "rain_free_rpsy_share"].median()),
        "collinearity": collin,
        "peak_rss_mb": float(get_peak_rss_mb()),
    }
    with open(cfg.out_dir / "stage3_status.json", "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2)
    print(
        f"[Stage 3] Complete: {len(df_base):,} water-years across {len(specs)} specs; "
        f"within-well Gini/spacing r={collin['overall']['within_r']:.3f} (VIF={collin['overall']['within_vif']:.2f})."
    )
    return {"status": status, "effects": eff_df.to_dict(orient="records")}
