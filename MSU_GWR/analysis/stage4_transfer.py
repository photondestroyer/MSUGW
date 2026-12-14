"""Stage 4: Spatial cross-region transfer (485 wells) and CONUS USGS extension (6,427 wells).

Implements:
- Part 4A: Leave-one-HUC2-out spatial CV on the 485 Malakar wells (zero leakage:
  spline knots, PET centering, and two-part FE regressions fitted strictly on training HUC-2s).
- Part 4B: Streaming (256-well batch) extension to all 6,427 non-Malakar USGS daily wells:
  Malakar Python MRC/WTF RpSy estimation, Stage 1 QC/noise checks, Stage 2 Models 2A & 2B
  across all 5 UNEP aridity classes, and annual water-table change (dGWL) fallback analysis.
- Part 4C: Annual-scale Expectation 3 (Gini x spacing / burstiness) extension across
  all valid-MRC non-Malakar USGS wells, stratified across humid and dry CONUS climates.
"""

from __future__ import annotations

import json
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from analysis.anti_leakage import (
    assert_disjoint_spatial_split,
    assert_in_support_contrast,
    assert_no_silent_well_drop,
    assert_no_soil_moisture_in_stage3,
)
from analysis.config import AnalysisConfig, get_peak_rss_mb
from analysis.io_utils import (
    load_gwl_daily,
    load_pet_daily,
    load_prism_daily,
    load_smap_l3e,
    load_well_metadata,
)
from analysis.malakar_wtf import fit_mrc_and_estimate_rpsy_single, validate_against_malakar_485
from analysis.modeling_utils import fit_fe_ols, fit_rcs_spec, transform_rcs
from analysis.stage1_qc import analyze_well_lag_and_qc
from analysis.stage2_storms import (
    _build_stage2_design,
    _prepare_complete_stage2,
    bootstrap_stage2_contrasts,
    extract_storms_for_wells,
    fit_two_part_stage2_model,
)
from analysis.stage3_annual import (
    aggregate_water_years,
    compute_gini,
    compute_mean_dry_interval,
    compute_nonparametric_did,
    fit_stage3_spec,
)


def _within_well_test_metrics(
    df_test: pd.DataFrame,
    eta_logit: np.ndarray,
    pred_logmag: np.ndarray,
) -> dict[str, float]:
    """Compute leak-free within-well out-of-region occurrence AUC & magnitude within-R2."""
    w_arr = df_test["well_idx"].to_numpy(dtype=np.int64)
    y_resp = df_test["responded"].to_numpy(dtype=np.float64)
    rel_y = df_test["rel_rpsy"].to_numpy(dtype=np.float64)

    aucs = []
    weights = []
    for wi in np.unique(w_arr):
        m = w_arr == wi
        yg = y_resp[m]
        if len(yg) >= 4 and np.sum(yg == 1) >= 1 and np.sum(yg == 0) >= 1:
            try:
                aucs.append(float(roc_auc_score(yg, eta_logit[m])))
                weights.append(float(len(yg)))
            except Exception:
                pass
    w_auc = float(np.average(aucs, weights=weights)) if aucs else float("nan")

    pos = (y_resp == 1) & (rel_y > 0)
    if np.sum(pos) >= 10:
        wp = w_arr[pos]
        yp = np.log(rel_y[pos])
        pp = pred_logmag[pos]
        uniq_w, inv = np.unique(wp, return_inverse=True)
        cnt = np.bincount(inv, minlength=len(uniq_w)).astype(np.float64)
        keep = cnt >= 2
        if np.any(keep):
            km = keep[inv]
            y_dm = yp - (np.bincount(inv, weights=yp, minlength=len(uniq_w)) / cnt)[inv]
            p_dm = pp - (np.bincount(inv, weights=pp, minlength=len(uniq_w)) / cnt)[inv]
            y_k = y_dm[km]
            p_k = p_dm[km]
            tss = float(np.sum(y_k * y_k))
            rss = float(np.sum((y_k - p_k) ** 2))
            w_r2 = 1.0 - (rss / tss) if tss > 1e-12 else float("nan")
            w_rmse = float(np.sqrt(rss / len(y_k)))
        else:
            w_r2, w_rmse = float("nan"), float("nan")
    else:
        w_r2, w_rmse = float("nan"), float("nan")

    return {"within_well_auc": w_auc, "within_well_r2": w_r2, "within_well_rmse": w_rmse}


def run_spatial_cv_485(cfg: AnalysisConfig) -> pd.DataFrame:
    """Part 4A: Leave-one-HUC2-out spatial transfer CV on the 485 Malakar storms."""
    print("[Stage 4A] Running leave-one-HUC2-out spatial CV on Malakar 485 storms...")
    df_raw = pd.read_parquet(cfg.out_dir / "stage2_storms_primary.parquet")
    df = _prepare_complete_stage2(df_raw[~df_raw["flag_clear_artifact"]], sm_col="sm_pct")

    well_huc = df.groupby("huc2")["well_idx"].nunique()
    small_hucs = set(well_huc[well_huc < cfg.cv_min_test_wells_per_huc2].index)
    df["cv_fold"] = np.where(df["huc2"].isin(small_hucs), "SMALL_HUC2_POOL", df["huc2"])
    folds = sorted(df["cv_fold"].unique())

    cv_rows = []
    for fold in folds:
        te_mask = df["cv_fold"].to_numpy() == fold
        tr_df = df.loc[~te_mask].copy().reset_index(drop=True)
        te_df = df.loc[te_mask].copy().reset_index(drop=True)
        if len(te_df) < 30 or len(tr_df) < 100:
            continue

        assert_disjoint_spatial_split(
            set(tr_df["huc2"]),
            set(te_df["huc2"]),
            set(tr_df["well_idx"]),
            set(te_df["well_idx"]),
        )

        mod_sm = fit_two_part_stage2_model(tr_df, cfg, include_smap=True, include_p14=False, sm_col="sm_pct")
        mod_no = fit_two_part_stage2_model(tr_df, cfg, include_smap=False, include_p14=False, sm_col="sm_pct")

        X_te_sm, _ = _build_stage2_design(
            te_df, mod_sm.knots, mod_sm.pet_center, mod_sm.pet_scale, True, "sm_pct", include_p14=False
        )
        X_te_no, _ = _build_stage2_design(
            te_df, mod_no.knots, mod_no.pet_center, mod_no.pet_scale, False, "sm_pct", include_p14=False
        )

        m_sm = _within_well_test_metrics(
            te_df, X_te_sm @ mod_sm.logit_res.beta, X_te_sm @ mod_sm.ols_res.beta
        )
        m_no = _within_well_test_metrics(
            te_df, X_te_no @ mod_no.logit_res.beta, X_te_no @ mod_no.ols_res.beta
        )
        cv_rows.append(
            {
                "held_out_fold": str(fold),
                "n_test_wells": int(te_df["well_idx"].nunique()),
                "n_test_storms": int(len(te_df)),
                "auc_with_smap": m_sm["within_well_auc"],
                "auc_no_smap": m_no["within_well_auc"],
                "delta_auc_smap": m_sm["within_well_auc"] - m_no["within_well_auc"],
                "within_r2_with_smap": m_sm["within_well_r2"],
                "within_r2_no_smap": m_no["within_well_r2"],
                "delta_r2_smap": m_sm["within_well_r2"] - m_no["within_well_r2"],
                "within_rmse_with_smap": m_sm["within_well_rmse"],
                "within_rmse_no_smap": m_no["within_well_rmse"],
                "train_sm_wet_vs_dry_pct_ey": float(mod_sm.contrasts.get("sm_wet80_vs_dry20_pct_ey", np.nan)),
            }
        )

    cv_df = pd.DataFrame(cv_rows)
    cv_df.to_csv(cfg.out_dir / "stage4_spatial_cv_results.csv", index=False)
    print(
        f"[Stage 4A] Completed {len(cv_df)} held-out HUC-2 folds; "
        f"median OOS AUC (+SMAP)={cv_df['auc_with_smap'].median():.3f} vs "
        f"(No-SMAP)={cv_df['auc_no_smap'].median():.3f}."
    )
    return cv_df


def _compute_annual_gwl_fallback_batch(
    meta_sub: pd.DataFrame,
    gwl_dates: np.ndarray,
    depth_clean_ft: np.ndarray,
    ppt_dates: np.ndarray,
    ppt_4km: np.ndarray,
    pet_dates: np.ndarray,
    pet_mm: np.ndarray,
    has_valid_rpsy: np.ndarray,
    cfg: AnalysisConfig,
) -> list[dict[str, Any]]:
    """Compute Oct-Sep water-year dGWL_wy_m and rainfall timing metrics for fallback analysis."""
    start_d = max(gwl_dates[0], ppt_dates[0], np.datetime64("1981-10-01"))
    end_d = min(gwl_dates[-1], ppt_dates[-1], pet_dates[-1])
    common_dates = ppt_dates[(ppt_dates >= start_d) & (ppt_dates <= end_d)]
    if len(common_dates) < 365:
        return []

    ppt_map = {d: i for i, d in enumerate(ppt_dates)}
    gwl_map = {d: i for i, d in enumerate(gwl_dates)}
    pet_map = {d: i for i, d in enumerate(pet_dates)}
    p_cols = np.array([ppt_map[d] for d in common_dates], dtype=np.int64)
    g_cols = np.array([gwl_map[d] for d in common_dates], dtype=np.int64)
    e_cols = np.array([pet_map[d] for d in common_dates], dtype=np.int64)

    dt_idx = pd.to_datetime(common_dates.astype(str))
    months = dt_idx.month.to_numpy(dtype=np.int32)
    days = dt_idx.day.to_numpy(dtype=np.int32)
    years = dt_idx.year.to_numpy(dtype=np.int32)
    wys = np.where(months >= 10, years + 1, years)
    cool_grid = np.isin(months, [10, 11, 12, 1, 2, 3])
    oct_start = (months == 10) & (days <= 20)
    sep_end = (months == 9) & (days >= 10)

    wy_idx_map = {int(wy): np.where(wys == wy)[0] for wy in sorted(np.unique(wys))}
    out_rows: list[dict[str, Any]] = []

    for i in range(len(meta_sub)):
        mi = meta_sub.iloc[i]
        p_row = ppt_4km[i, p_cols].astype(np.float64)
        e_row = pet_mm[i, e_cols].astype(np.float64)
        alt = float(mi["alt_va_ft"]) if np.isfinite(mi["alt_va_ft"]) else 0.0
        h_row = (alt - depth_clean_ft[i, g_cols].astype(np.float64)) * 0.3048
        log_arid = float(np.log(np.clip(float(mi["aridity_index"]), 0.05, 5.0))) if np.isfinite(mi["aridity_index"]) else 0.0

        for wy, idx in wy_idx_map.items():
            if len(idx) < 360:
                continue
            p_wy = p_row[idx]
            ok_p = np.isfinite(p_wy)
            if int(np.sum(ok_p)) < cfg.wy_min_valid_ppt_days:
                continue
            h_wy = h_row[idx]
            h_start = h_wy[oct_start[idx]]
            h_end = h_wy[sep_end[idx]]
            if np.sum(np.isfinite(h_start)) < 5 or np.sum(np.isfinite(h_end)) < 5:
                continue
            dgwl_m = float(np.nanmedian(h_end) - np.nanmedian(h_start))
            ppt_ann = float(np.sum(p_wy[ok_p])) * (float(len(idx)) / float(np.sum(ok_p)))
            if ppt_ann <= 1.0:
                continue
            e_wy = e_row[idx]
            if np.sum(np.isfinite(e_wy)) < 300:
                continue
            pet_ann = float(np.nanmean(e_wy)) * float(len(idx))
            cool_share = float(np.nansum(p_wy[cool_grid[idx]]) / float(np.sum(p_wy[ok_p])))
            gini = compute_gini(p_wy[ok_p])
            sp = compute_mean_dry_interval(p_wy, cfg.storm_thresh_primary_mm)
            if not (np.isfinite(gini) and np.isfinite(sp)):
                continue

            out_rows.append(
                {
                    "well_idx": int(mi["well_idx"]),
                    "site_no": str(mi["site_no"]),
                    "huc2": str(mi["huc2"]),
                    "aridity_class": int(mi["aridity_class"]),
                    "log_aridity": log_arid,
                    "has_valid_rpsy": bool(has_valid_rpsy[i]),
                    "water_year": int(wy),
                    "dgwl_wy_m": dgwl_m,
                    "ppt_annual_mm": ppt_ann,
                    "ppt_gini": gini,
                    "mean_dry_interval_05mm": sp,
                    "cool_season_share": cool_share,
                    "pet_annual_mm": pet_ann,
                }
            )
    return out_rows


def _fit_gwl_fallback_models(df_wy: pd.DataFrame, cfg: AnalysisConfig) -> pd.DataFrame:
    """Fit pure within-well FE OLS on annual dGWL_wy_m (without soil moisture)."""
    subsets = [
        ("non_rpsy_fallback_wells", df_wy[~df_wy["has_valid_rpsy"]].copy().reset_index(drop=True)),
        (
            "non_rpsy_fallback_no_extreme_pumping",
            df_wy[(~df_wy["has_valid_rpsy"]) & (df_wy["dgwl_wy_m"].abs() <= 15.0)].copy().reset_index(drop=True),
        ),
        ("all_non_malakar_wells", df_wy.copy().reset_index(drop=True)),
    ]
    rows = []
    b_reps = min(cfg.bootstrap_reps, 100)
    for sname, raw_sub in subsets:
        vc = raw_sub.groupby("well_idx")["well_idx"].transform("count")
        sub = raw_sub[vc >= 2].copy().reset_index(drop=True)
        if len(sub) < 50:
            continue
        g_bar = sub.groupby("well_idx")["ppt_gini"].transform("mean")
        s_bar = sub.groupby("well_idx")["mean_dry_interval_05mm"].transform("mean")
        dg_all = (sub["ppt_gini"] - g_bar).to_numpy(dtype=np.float64)
        ds_all = (sub["mean_dry_interval_05mm"] - s_bar).to_numpy(dtype=np.float64)
        g_wsd = float(np.std(dg_all)) or 1.0
        s_wsd = float(np.std(ds_all)) or 1.0
        gini_m, gini_sd = float(np.mean(sub["ppt_gini"])), float(np.std(sub["ppt_gini"])) or 1.0
        sp_m, sp_sd = float(np.mean(sub["mean_dry_interval_05mm"])), float(np.std(sub["mean_dry_interval_05mm"])) or 1.0
        dzs_all = ds_all / s_wsd
        dzs_p20, dzs_p80 = np.percentile(dzs_all, [20.0, 80.0])
        assert_in_support_contrast(dzs_all, float(dzs_p20), float(dzs_p80), "within_dGWL_spacing")
        pet_m, pet_sd = float(np.mean(sub["pet_annual_mm"])), float(np.std(sub["pet_annual_mm"])) or 1.0
        ppt_spec = fit_rcs_spec(np.log(sub["ppt_annual_mm"].to_numpy()), "log_ppt", 3)

        def _fit_once(d_in: pd.DataFrame, gcol: str = "well_idx") -> dict[str, float]:
            gb = d_in.groupby(gcol)["ppt_gini"].transform("mean").to_numpy(dtype=np.float64)
            sb = d_in.groupby(gcol)["mean_dry_interval_05mm"].transform("mean").to_numpy(dtype=np.float64)
            dzg = (d_in["ppt_gini"].to_numpy(dtype=np.float64) - gb) / g_wsd
            dzs = (d_in["mean_dry_interval_05mm"].to_numpy(dtype=np.float64) - sb) / s_wsd
            bg = (gb - gini_m) / gini_sd
            bs = (sb - sp_m) / sp_sd
            bp, pnames = transform_rcs(np.log(d_in["ppt_annual_mm"].to_numpy(dtype=np.float64)), ppt_spec)
            feat = pnames + [
                "dz_gini",
                "dz_spacing",
                "dz_gini_x_dz_spacing",
                "b_gini_x_dz_spacing",
                "b_spacing_x_dz_gini",
                "dz_gini_sq",
                "dz_spacing_sq",
                "cool_season_share",
                "z_pet_annual",
            ]
            assert_no_soil_moisture_in_stage3(feat)
            X = np.hstack(
                [
                    bp,
                    np.column_stack(
                        [
                            dzg,
                            dzs,
                            dzg * dzs,
                            bg * dzs,
                            bs * dzg,
                            dzg * dzg,
                            dzs * dzs,
                            d_in["cool_season_share"].to_numpy(dtype=np.float64),
                            (d_in["pet_annual_mm"].to_numpy(dtype=np.float64) - pet_m) / pet_sd,
                        ]
                    ),
                ]
            )
            res = fit_fe_ols(
                X,
                d_in["dgwl_wy_m"].to_numpy(dtype=np.float64),
                d_in[gcol].to_numpy(dtype=np.int64),
                feat,
            )
            k0 = len(pnames)
            b = res.beta
            eff_cl = float(b[k0] + b[k0 + 2] * dzs_p20)
            eff_is = float(b[k0] + b[k0 + 2] * dzs_p80)
            return {
                "dgwl_gini_at_clustered_p20_m": eff_cl,
                "dgwl_gini_at_isolated_p80_m": eff_is,
                "dgwl_gini_diff_clust_minus_isol_m": eff_cl - eff_is,
                "dgwl_spacing_1sd_m": float(b[k0 + 1]),
                "n_obs": float(res.n_obs),
                "n_wells": float(res.n_wells),
                "within_r2": float(res.within_r2),
            }

        pt = _fit_once(sub)
        rng = np.random.default_rng(cfg.seed)
        regions = sorted(sub["huc2"].astype(str).unique())
        reg_idx = {r: np.where(sub["huc2"].astype(str).to_numpy() == r)[0] for r in regions}
        max_w = int(sub["well_idx"].max()) + 1
        w_arr = sub["well_idx"].to_numpy(dtype=np.int64)
        keys = [k for k in pt if k.startswith("dgwl_")]
        bdict = {k: [] for k in keys}
        for _ in range(b_reps):
            drawn = rng.choice(regions, size=len(regions), replace=True)
            il, wl = [], []
            for slot, r in enumerate(drawn):
                ri = reg_idx[r]
                il.append(ri)
                wl.append(w_arr[ri] + slot * max_w)
            db = sub.iloc[np.concatenate(il)].copy()
            db["boot_well"] = np.concatenate(wl)
            bc = _fit_once(db, gcol="boot_well")
            for k in keys:
                bdict[k].append(bc[k])

        for k in keys:
            arr = np.asarray(bdict[k], dtype=np.float64)
            arr = arr[np.isfinite(arr)]
            lo, hi = np.percentile(arr, [2.5, 97.5]) if len(arr) >= 20 else (float("nan"), float("nan"))
            rows.append(
                {
                    "subset": sname,
                    "effect_name": k,
                    "estimate_m": pt[k],
                    "ci95_low_m": float(lo),
                    "ci95_high_m": float(hi),
                    "inconclusive": bool(lo <= 0.0 <= hi) if np.isfinite(lo) else True,
                    "n_water_years": int(pt["n_obs"]),
                    "n_wells": int(pt["n_wells"]),
                    "within_r2": float(pt["within_r2"]),
                }
            )
    return pd.DataFrame(rows)


def _compact_storm_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Downcast Stage 4B storm table columns to compact dtypes to keep peak RAM low."""
    keep_cols = [
        "well_idx",
        "huc2",
        "aridity_class",
        "log_aridity",
        "season",
        "storm_depth_mm",
        "duration_days",
        "dry_interval_days",
        "precip_14d_mm",
        "pet_pre7d_mm",
        "rel_rpsy",
        "responded",
        "sm_pct",
        "sm_lead_days",
    ]
    sub = df[keep_cols].copy()
    for c in (
        "log_aridity",
        "storm_depth_mm",
        "dry_interval_days",
        "precip_14d_mm",
        "pet_pre7d_mm",
        "rel_rpsy",
        "sm_pct",
        "sm_lead_days",
    ):
        sub[c] = sub[c].astype(np.float32)
    sub["well_idx"] = sub["well_idx"].astype(np.int32)
    sub["aridity_class"] = sub["aridity_class"].astype(np.int8)
    sub["duration_days"] = sub["duration_days"].astype(np.int16)
    sub["responded"] = sub["responded"].astype(np.int8)
    return sub


def run_extension_non485(cfg: AnalysisConfig, stage1_summary: dict[str, Any]) -> dict[str, Any]:
    """Parts 4B & 4C: Extend storm-scale & annual analyses across 6,427 non-Malakar USGS wells."""
    cfg.ensure_dirs()
    print("[Stage 4B/C] Streaming 6,427 non-Malakar USGS daily wells in 256-well batches...")
    df_meta = load_well_metadata(cfg)
    meta_non = df_meta[df_meta["in_malakar"] == 0].copy().reset_index(drop=True)

    w_rec = int(stage1_summary["recommended_response_window_days"])
    nf_dict = stage1_summary["noise_floor_rpsy_rel"]
    noise_rpsy = float(nf_dict["noise_threshold_rel"])
    noise_alpha = float(nf_dict.get("noise_span_alpha", 0.80))

    batch_sz = cfg.smap_batch_wells
    n_tot = len(meta_non)

    qc_frames: list[pd.DataFrame] = []
    storm_frames: list[pd.DataFrame] = []
    annual_rpsy_frames: list[pd.DataFrame] = []
    gwl_wy_rows: list[dict[str, Any]] = []

    for b0 in range(0, n_tot, batch_sz):
        b1 = min(b0 + batch_sz, n_tot)
        sub_m = meta_non.iloc[b0:b1].reset_index(drop=True)
        w_idx = sub_m["well_idx"].to_numpy(dtype=np.int64)

        ppt_dates, ppt_4km = load_prism_daily(cfg, w_idx, scale="4km")
        pet_dates, pet_mm = load_pet_daily(cfg, w_idx)
        gwl_dates, depth_clean_ft, _fl, sentinel_mask = load_gwl_daily(cfg, w_idx)
        smap_l3e = load_smap_l3e(cfg, w_idx)

        c_start = max(ppt_dates[0], gwl_dates[0], np.datetime64("1981-01-01"))
        c_end = min(ppt_dates[-1], gwl_dates[-1], pet_dates[-1])
        c_dates = ppt_dates[(ppt_dates >= c_start) & (ppt_dates <= c_end)]

        ppt_map = {d: i for i, d in enumerate(ppt_dates)}
        gwl_map = {d: i for i, d in enumerate(gwl_dates)}
        pc = np.array([ppt_map[d] for d in c_dates], dtype=np.int64)
        gc = np.array([gwl_map[d] for d in c_dates], dtype=np.int64)

        n_b = len(sub_m)
        rpsy_batch = np.full((n_b, len(c_dates)), np.nan, dtype=np.float32)
        mrc_valid_arr = np.zeros(n_b, dtype=bool)
        mrc_nseg_arr = np.zeros(n_b, dtype=np.int32)
        mrc_slope_arr = np.full(n_b, np.nan, dtype=np.float64)

        for i in range(n_b):
            mrc, est_mm = fit_mrc_and_estimate_rpsy_single(
                c_dates,
                depth_clean_ft[i, gc],
                ppt_4km[i, pc],
                alt_va_ft=float(sub_m.iloc[i]["alt_va_ft"]),
                mindrytime=cfg.mrc_mindrytime,
                maxdelprec=cfg.mrc_maxdelprec,
                tseg_given=cfg.mrc_tseg_given,
                maxslope=cfg.mrc_maxslope,
                min_segments=cfg.mrc_min_segments,
            )
            mrc_valid_arr[i] = mrc.mrc_valid
            mrc_nseg_arr[i] = mrc.n_recession_segments
            mrc_slope_arr[i] = mrc.slope_b
            if mrc.mrc_valid:
                rpsy_batch[i] = est_mm

        df_qc_b, _, _ = analyze_well_lag_and_qc(
            sub_m,
            rpsy_batch,
            ppt_4km,
            depth_clean_ft,
            sentinel_mask,
            smap_l3e,
            c_dates,
            ppt_dates,
            gwl_dates,
            cfg,
            max_wells_for_rain_free=5,
        )
        df_qc_b["mrc_valid"] = mrc_valid_arr
        df_qc_b["mrc_n_segments"] = mrc_nseg_arr
        df_qc_b["mrc_slope_b"] = mrc_slope_arr
        qc_frames.append(df_qc_b)

        valid_rpsy_w = mrc_valid_arr & (~df_qc_b["flag_clear_artifact"].to_numpy(dtype=bool))
        # Stage 4C: Aggregate annual RpSy water-years for valid MRC non-Malakar wells
        if np.any(valid_rpsy_w):
            v_idx = np.where(valid_rpsy_w)[0]
            df_wy_b = aggregate_water_years(
                sub_m.iloc[v_idx].reset_index(drop=True),
                c_dates,
                rpsy_batch[v_idx],
                None,
                ppt_dates,
                ppt_4km[v_idx],
                pet_dates,
                pet_mm[v_idx],
                cfg,
            )
            if not df_wy_b.empty:
                annual_rpsy_frames.append(df_wy_b)

        # Stage 4B: Extract SMAP-period storms for eligible wells
        elig = valid_rpsy_w & (df_qc_b["smap_l3e_valid_days"].to_numpy() >= 30)
        if np.any(elig):
            el_idx = np.where(elig)[0]
            smap_sub = {k: (v[el_idx] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in smap_l3e.items()}
            df_st_b, _ = extract_storms_for_wells(
                sub_m.iloc[el_idx].reset_index(drop=True),
                c_dates,
                rpsy_batch[el_idx],
                ppt_dates,
                ppt_4km[el_idx],
                pet_dates,
                pet_mm[el_idx],
                "l3e",
                smap_sub,
                df_qc_b["mean_daily_rpsy_mm"].to_numpy()[el_idx],
                noise_rpsy,
                win_days=w_rec,
                storm_thresh_mm=cfg.storm_thresh_primary_mm,
                cfg=cfg,
                overlap_start=np.datetime64("2015-03-31"),
                overlap_end=c_dates[-1],
                compute_causal=False,
                noise_span_alpha=noise_alpha,
                noise_ref_span=w_rec + 1,
            )
            if not df_st_b.empty:
                storm_frames.append(_compact_storm_frame(df_st_b))

        gwl_wy_rows.extend(
            _compute_annual_gwl_fallback_batch(
                sub_m,
                gwl_dates,
                depth_clean_ft,
                ppt_dates,
                ppt_4km,
                pet_dates,
                pet_mm,
                valid_rpsy_w,
                cfg,
            )
        )

        if (b1 % (batch_sz * 5) == 0) or (b1 == n_tot):
            print(f"  Stage 4B/C batch progress: {b1}/{n_tot} wells (RSS={get_peak_rss_mb():.0f} MB)")

    df_qc_all = pd.concat(qc_frames, ignore_index=True)
    assert_no_silent_well_drop(meta_non["site_no"].tolist(), df_qc_all["site_no"].tolist(), "Stage 4B well table")
    df_qc_all.to_parquet(cfg.out_dir / "stage4_non485_well_summary.parquet", index=False)

    # Fit Stage 4B storm models (BOTH Model 2A Total Dry & Model 2B +SMAP across UNEP classes)
    df_storms_all = pd.concat(storm_frames, ignore_index=True) if storm_frames else pd.DataFrame()
    eff_frames: list[pd.DataFrame] = []
    ext_boot = min(cfg.bootstrap_reps, 100)
    if not df_storms_all.empty:
        df_c = _prepare_complete_stage2(df_storms_all, sm_col="sm_pct")
        print(
            f"[Stage 4B] Non-Malakar complete SMAP storms (W={w_rec}d): {len(df_c):,} "
            f"across {df_c['well_idx'].nunique()} wells (RSS={get_peak_rss_mb():.0f} MB)."
        )
        strata = [
            ("all_non485", np.ones(len(df_c), dtype=bool)),
            ("arid_and_hyper", df_c["aridity_class"].isin([1, 2]).to_numpy()),
            ("semi_arid", (df_c["aridity_class"] == 3).to_numpy()),
            ("dry_subhumid", (df_c["aridity_class"] == 4).to_numpy()),
            ("humid", (df_c["aridity_class"] == 5).to_numpy()),
        ]
        for s_lbl, mask in strata:
            sub_s = df_c.loc[mask].copy().reset_index(drop=True)
            if len(sub_s) < 300 or sub_s["well_idx"].nunique() < 15:
                continue
            print(f"  [Stage 4B] Fitting {s_lbl} ({sub_s['well_idx'].nunique()} wells, {len(sub_s):,} storms)...")
            m2a = fit_two_part_stage2_model(sub_s, cfg, include_smap=False, include_p14=False, sm_col="sm_pct")
            c2a = bootstrap_stage2_contrasts(sub_s, cfg, m2a, sm_col="sm_pct", reps=ext_boot)
            c2a["aridity_stratum"] = s_lbl
            c2a["model_type"] = "model_2a_total_dry"
            c2a["n_storms"] = int(len(sub_s))
            c2a["n_wells"] = int(sub_s["well_idx"].nunique())
            eff_frames.append(c2a)

            m2b = fit_two_part_stage2_model(sub_s, cfg, include_smap=True, include_p14=False, sm_col="sm_pct")
            c2b = bootstrap_stage2_contrasts(sub_s, cfg, m2b, sm_col="sm_pct", reps=ext_boot)
            c2b["aridity_stratum"] = s_lbl
            c2b["model_type"] = "model_2b_smap"
            c2b["n_storms"] = int(len(sub_s))
            c2b["n_wells"] = int(sub_s["well_idx"].nunique())
            eff_frames.append(c2b)

    df_eff_non485 = pd.concat(eff_frames, ignore_index=True) if eff_frames else pd.DataFrame()
    df_eff_non485.to_csv(cfg.out_dir / "stage4_non485_stage2_effects.csv", index=False)

    # Fit Stage 4C annual Expectation 3 extension (post-audit pure within-well + credibility audit)
    df_ann_all = pd.concat(annual_rpsy_frames, ignore_index=True) if annual_rpsy_frames else pd.DataFrame()
    if not df_ann_all.empty:
        _fit_stage4c_annual_suite(df_ann_all, df_qc_all, cfg, ext_boot=ext_boot)

    df_gwl_wy = pd.DataFrame(gwl_wy_rows)
    df_gwl_fallback = (
        _fit_gwl_fallback_models(df_gwl_wy, cfg) if not df_gwl_wy.empty else pd.DataFrame()
    )
    df_gwl_fallback.to_csv(cfg.out_dir / "stage4_gwl_fallback_effects.csv", index=False)

    return {
        "n_non485_wells": int(len(df_qc_all)),
        "n_mrc_valid": int(df_qc_all["mrc_valid"].sum()),
        "n_smap_extension_storms": int(len(df_storms_all)),
        "n_annual_rpsy_wy_non485": int(len(df_ann_all)),
        "n_gwl_fallback_wy": int(len(df_gwl_wy)),
        "peak_rss_mb": float(get_peak_rss_mb()),
    }


def _fit_stage4c_annual_suite(
    df_ann_all: pd.DataFrame,
    df_qc_all: pd.DataFrame,
    cfg: AnalysisConfig,
    ext_boot: int = 100,
) -> dict[str, Any]:
    """Run post-audit Stage 4C annual Expectation 3 suite, signal audit, and 2x2 DiD."""
    qc_cols = [
        c
        for c in (
            "site_no",
            "flag_any_confounder",
            "flag_pumping_irrigation",
            "flag_stream_near",
            "flag_confined",
            "flag_snowmelt",
            "flag_trapped_air",
        )
        if c in df_qc_all.columns
    ]
    df_ann = df_ann_all.drop(columns=[c for c in qc_cols if c != "site_no" and c in df_ann_all.columns], errors="ignore")
    df_ann = df_ann.merge(df_qc_all[qc_cols].drop_duplicates("site_no"), on="site_no", how="left")
    for fc in qc_cols:
        if fc != "site_no":
            df_ann[fc] = df_ann[fc].fillna(False).astype(bool)
    df_ann["log_rel_rpsy_annual"] = np.log(np.maximum(df_ann["rel_rpsy_annual"], 1e-3))
    df_ann.to_parquet(cfg.out_dir / "stage4_non485_water_years.parquet", index=False)

    print(
        f"[Stage 4C] Running post-audit CONUS annual Expectation 3 across {len(df_ann):,} water-years "
        f"({df_ann['well_idx'].nunique()} non-Malakar valid-MRC wells)..."
    )

    ann_strata: list[tuple[str, pd.DataFrame, bool]] = [
        ("all_non485", df_ann, True),
        ("humid_non485", df_ann[df_ann["aridity_class"] == 5], False),
        ("nonhumid_non485", df_ann[df_ann["aridity_class"] < 5], False),
        ("semi_arid_non485", df_ann[df_ann["aridity_class"] == 3], False),
        ("arid_hyper_non485", df_ann[df_ann["aridity_class"].isin([1, 2])], False),
        (
            "nonhumid_no_pump_conf",
            df_ann[(df_ann["aridity_class"] < 5) & (~df_ann["flag_pumping_irrigation"]) & (~df_ann["flag_confined"])],
            False,
        ),
        ("all_clean_non485", df_ann[~df_ann["flag_any_confounder"]], True),
    ]

    # 1. Per-stratum signal credibility audit (T >= 4 wells, exogenous lag1_log_ppt, NO Nickell lag1_rpsy)
    audit_rows: list[dict[str, Any]] = []
    for st_lbl, sub_raw, _ in ann_strata:
        s = sub_raw.dropna(subset=["rel_rpsy_annual", "ppt_annual_mm", "cool_season_share", "pet_annual_mm", "lag1_log_ppt_annual"]).copy()
        vc = s.groupby("well_idx")["well_idx"].transform("count")
        s = s[vc >= 4].copy().reset_index(drop=True)
        if len(s) < 30 or s["well_idx"].nunique() < 5:
            continue
        huc_wc = s.groupby(s["huc2"].astype(str))["well_idx"].nunique()
        n_huc2 = int(len(huc_wc))
        max_share = float(huc_wc.max() / max(huc_wc.sum(), 1))
        top_huc = str(huc_wc.idxmax())
        X_aud = np.column_stack(
            [
                np.log(s["ppt_annual_mm"].to_numpy(dtype=np.float64)),
                s["cool_season_share"].to_numpy(dtype=np.float64),
                (s["pet_annual_mm"].to_numpy(dtype=np.float64) - float(np.mean(s["pet_annual_mm"]))) / (float(np.std(s["pet_annual_mm"])) or 1.0),
                s["lag1_log_ppt_annual"].to_numpy(dtype=np.float64),
            ]
        )
        r_aud = fit_fe_ols(
            X_aud,
            s["rel_rpsy_annual"].to_numpy(dtype=np.float64),
            s["well_idx"].to_numpy(dtype=np.int64),
            ["log_ppt", "cool", "zpet", "lag1_logP"],
        )
        audit_rows.append(
            {
                "aridity_stratum": st_lbl,
                "n_water_years_t4": int(r_aud.n_obs),
                "n_wells_t4": int(r_aud.n_wells),
                "n_huc2": n_huc2,
                "top_huc2": top_huc,
                "max_huc2_share": max_share,
                "huc2_ci_reliable": bool((n_huc2 >= 8) and (max_share <= 0.50)),
                "pct_pumping_flagged": 100.0 * float(s["flag_pumping_irrigation"].mean()),
                "pct_stream_near": 100.0 * float(s["flag_stream_near"].mean()),
                "pct_confined": 100.0 * float(s["flag_confined"].mean()),
                "pct_clean": 100.0 * float((~s["flag_any_confounder"]).mean()),
                "median_rpsy_annual_mm": float(s["rpsy_annual_mm"].median()),
                "median_ppt_annual_mm": float(s["ppt_annual_mm"].median()),
                "median_rain_free_rpsy_share": float(s["rain_free_rpsy_share"].median()),
                "beta_logP_elasticity": float(r_aud.beta[0]),
                "t_logP": float(r_aud.beta[0] / r_aud.se_well[0]) if r_aud.se_well[0] > 0 else float("nan"),
                "base_within_r2": float(r_aud.within_r2),
            }
        )
    df_audit = pd.DataFrame(audit_rows)
    df_audit.to_csv(cfg.out_dir / "stage4c_signal_audit.csv", index=False)

    # 2. Pure within-well FE regressions (+ quadratics + exogenous lag1_log_ppt + T >= 4) & model-free DiD
    ann_eff_frames: list[pd.DataFrame] = []
    did_rows: list[dict[str, Any]] = []
    metric_specs = [
        ("gini_x_dry05", "rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, True),
        ("gini_x_burst05_wrap", "rel_rpsy_annual", "ppt_gini", "dry_burstiness_05mm_wrapped", True, True),
        ("gini_wet_x_clust7d", "rel_rpsy_annual", "ppt_gini_wet", "clust_rain_7d", True, True),
        ("sdii_x_clust7d", "rel_rpsy_annual", "sdii_mm", "clust_rain_7d", True, True),
        ("log_gini_x_dry05", "log_rel_rpsy_annual", "ppt_gini", "mean_dry_interval_05mm", False, True),
        ("log_gini_wet_x_clust7d", "log_rel_rpsy_annual", "ppt_gini_wet", "clust_rain_7d", True, True),
    ]
    for st_lbl, sub_a, use_arid_int in ann_strata:
        if len(sub_a) < 120 or sub_a["well_idx"].nunique() < 15:
            continue
        sub_reset = sub_a.reset_index(drop=True)
        for m_tag, y_col, c_col, s_col, hi_cl, use_quads in metric_specs:
            ef_a, _ = fit_stage3_spec(
                sub_reset,
                f"{st_lbl}__{m_tag}",
                y_col,
                c_col,
                s_col,
                hi_cl,
                cfg,
                use_ppt_spline=True,
                memory_mode="lag1_log_ppt",
                pure_within_interaction=True,
                include_quadratics=use_quads,
                include_aridity_interactions=use_arid_int,
                min_wy_per_well=4,
                reps=ext_boot,
            )
            if not ef_a.empty:
                ef_a["aridity_stratum"] = st_lbl
                ann_eff_frames.append(ef_a)
            if y_col == "rel_rpsy_annual":
                d_row = compute_nonparametric_did(
                    sub_reset,
                    f"{st_lbl}__{m_tag}",
                    y_col,
                    c_col,
                    s_col,
                    hi_cl,
                    cfg,
                    min_wy_per_well=4,
                    reps=ext_boot,
                )
                d_row["aridity_stratum"] = st_lbl
                did_rows.append(d_row)

    df_ann_eff = pd.concat(ann_eff_frames, ignore_index=True) if ann_eff_frames else pd.DataFrame()
    df_ann_eff.to_csv(cfg.out_dir / "stage4_non485_stage3_annual_effects.csv", index=False)
    df_did = pd.DataFrame(did_rows)
    df_did.to_csv(cfg.out_dir / "stage4c_nonparametric_did.csv", index=False)
    print(f"[Stage 4C] Saved signal audit ({len(df_audit)} strata), effects ({len(df_ann_eff)} rows), and 2x2 DiD ({len(df_did)} rows).")
    return {"n_wy": int(len(df_ann)), "n_audit_strata": int(len(df_audit))}


def run_stage4c_annual_only(cfg: AnalysisConfig) -> dict[str, Any]:
    """Fast standalone refresh of Stage 4C annual Expectation 3 using existing Stage 4B well QC."""
    cfg.ensure_dirs()
    df_qc_all = pd.read_parquet(cfg.out_dir / "stage4_non485_well_summary.parquet")
    df_meta = load_well_metadata(cfg)
    meta_non = df_meta[df_meta["in_malakar"] == 0].copy().reset_index(drop=True)

    valid_sites = set(df_qc_all.loc[df_qc_all["mrc_valid"] & (~df_qc_all["flag_clear_artifact"]), "site_no"])
    meta_v = meta_non[meta_non["site_no"].isin(valid_sites)].copy().reset_index(drop=True)
    print(f"[Stage 4C Fast] Streaming {len(meta_v):,} valid-MRC non-Malakar wells for post-audit annual RpSy...")

    batch_sz = cfg.smap_batch_wells
    annual_rpsy_frames: list[pd.DataFrame] = []
    for b0 in range(0, len(meta_v), batch_sz):
        b1 = min(b0 + batch_sz, len(meta_v))
        sub_m = meta_v.iloc[b0:b1].reset_index(drop=True)
        w_idx = sub_m["well_idx"].to_numpy(dtype=np.int64)

        ppt_dates, ppt_4km = load_prism_daily(cfg, w_idx, scale="4km")
        pet_dates, pet_mm = load_pet_daily(cfg, w_idx)
        gwl_dates, depth_clean_ft, _fl, _sent = load_gwl_daily(cfg, w_idx)

        c_start = max(ppt_dates[0], gwl_dates[0], np.datetime64("1981-01-01"))
        c_end = min(ppt_dates[-1], gwl_dates[-1], pet_dates[-1])
        c_dates = ppt_dates[(ppt_dates >= c_start) & (ppt_dates <= c_end)]

        ppt_map = {d: i for i, d in enumerate(ppt_dates)}
        gwl_map = {d: i for i, d in enumerate(gwl_dates)}
        pc = np.array([ppt_map[d] for d in c_dates], dtype=np.int64)
        gc = np.array([gwl_map[d] for d in c_dates], dtype=np.int64)

        rpsy_batch = np.full((len(sub_m), len(c_dates)), np.nan, dtype=np.float32)
        keep_mask = np.zeros(len(sub_m), dtype=bool)
        for i in range(len(sub_m)):
            mrc, est_mm = fit_mrc_and_estimate_rpsy_single(
                c_dates,
                depth_clean_ft[i, gc],
                ppt_4km[i, pc],
                alt_va_ft=float(sub_m.iloc[i]["alt_va_ft"]),
                mindrytime=cfg.mrc_mindrytime,
                maxdelprec=cfg.mrc_maxdelprec,
                tseg_given=cfg.mrc_tseg_given,
                maxslope=cfg.mrc_maxslope,
                min_segments=cfg.mrc_min_segments,
            )
            if mrc.mrc_valid:
                rpsy_batch[i] = est_mm
                keep_mask[i] = True

        if np.any(keep_mask):
            vi = np.where(keep_mask)[0]
            df_wy_b = aggregate_water_years(
                sub_m.iloc[vi].reset_index(drop=True),
                c_dates,
                rpsy_batch[vi],
                None,
                ppt_dates,
                ppt_4km[vi],
                pet_dates,
                pet_mm[vi],
                cfg,
            )
            if not df_wy_b.empty:
                annual_rpsy_frames.append(df_wy_b)

    df_ann_all = pd.concat(annual_rpsy_frames, ignore_index=True) if annual_rpsy_frames else pd.DataFrame()
    ext_boot = min(cfg.bootstrap_reps, 100)
    return _fit_stage4c_annual_suite(df_ann_all, df_qc_all, cfg, ext_boot=ext_boot)


def _plot_stage4_figures(
    cfg: AnalysisConfig, cv_df: pd.DataFrame, eff_non485: pd.DataFrame
) -> None:
    """Create Stage 4 spatial CV and CONUS aridity-extension figures."""
    if not cv_df.empty:
        fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.5))
        s = cv_df.sort_values("auc_with_smap")
        y = np.arange(len(s))
        axes[0].plot(s["auc_no_smap"], y, "o", color="#888888", label="Model 2A (No SMAP)")
        axes[0].plot(s["auc_with_smap"], y, "s", color="#1b9e77", label="Model 2B (+ SMAP)")
        axes[0].axvline(0.5, color="black", ls="--", lw=0.8)
        axes[0].set_yticks(y)
        axes[0].set_yticklabels(s["held_out_fold"], fontsize=8)
        axes[0].set_xlabel("Out-of-region within-well AUC")
        axes[0].set_title("Leave-One-HUC2-Out Storm Occurrence Transfer")
        axes[0].legend(frameon=False, fontsize=8)
        axes[0].grid(alpha=0.25)

        axes[1].axvline(0.0, color="black", ls="--", lw=0.8)
        axes[1].plot(s["delta_r2_smap"], y, "d", color="#2b8cbe")
        axes[1].set_yticks(y)
        axes[1].set_yticklabels(s["held_out_fold"], fontsize=8)
        axes[1].set_xlabel("Δ Out-of-region within-R2 (+SMAP minus No-SMAP)")
        axes[1].set_title("Magnitude Transfer Improvement from SMAP")
        axes[1].grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(cfg.fig_dir / "fig_stage4_spatial_transfer.png", dpi=200)
        plt.close(fig)

    if not eff_non485.empty:
        fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.6), sharey=True)
        for ax, m_tag, c_name, ttl, col in [
            (axes[0], "model_2b_smap", "sm_wet80_vs_dry20_pct_ey", "Expectation 1 (Model 2B): Wet P80 vs Dry P20 SM (% ΔE[Y])", "#1b9e77"),
            (axes[1], "model_2a_total_dry", "dry_p90_vs_p10_pct_ey", "Expectation 2 (Model 2A Total): Long P90 vs Short P10 Dry (% ΔE[Y])", "#7570b3"),
        ]:
            sc = eff_non485[(eff_non485["model_type"] == m_tag) & (eff_non485["contrast"] == c_name)].reset_index(drop=True)
            y = np.arange(len(sc))
            ax.axvline(0.0, color="black", ls="--", lw=0.9)
            ax.errorbar(
                sc["estimate"],
                y,
                xerr=[sc["estimate"] - sc["ci95_low"], sc["ci95_high"] - sc["estimate"]],
                fmt="o",
                color=col,
                ecolor=col,
                capsize=3,
            )
            ax.set_yticks(y)
            ax.set_yticklabels(
                [f"{r['aridity_stratum']} (w={int(r['n_wells'])})" for _, r in sc.iterrows()],
                fontsize=8.5,
            )
            ax.set_xlabel("% change in expected relative RpSy")
            ax.set_title(ttl, fontsize=9.2)
            ax.grid(alpha=0.25)
        fig.suptitle("Stage 4B CONUS Non-Malakar USGS Extension Across UNEP Aridity Classes", fontsize=11)
        fig.tight_layout()
        fig.savefig(cfg.fig_dir / "fig_stage4_conus_aridity_extension.png", dpi=200)
        plt.close(fig)


def run_stage4(
    cfg: AnalysisConfig,
    stage1_summary: dict[str, Any],
    run_extension: bool = True,
) -> dict[str, Any]:
    """Run Stage 4: Malakar Python port validation, HUC-2 spatial CV, and CONUS extension."""
    cfg.ensure_dirs()
    _, val_summary = validate_against_malakar_485(cfg)
    cv_df = run_spatial_cv_485(cfg)

    ext_summary: dict[str, Any] = {"skipped": not run_extension}
    eff_non485 = pd.DataFrame()
    if run_extension:
        ext_summary = run_extension_non485(cfg, stage1_summary)
        eff_path = cfg.out_dir / "stage4_non485_stage2_effects.csv"
        if eff_path.exists() and eff_path.stat().st_size > 10:
            eff_non485 = pd.read_csv(eff_path)

    _plot_stage4_figures(cfg, cv_df, eff_non485)
    summary = {
        "malakar_port_validation": val_summary,
        "spatial_cv_folds": int(len(cv_df)),
        "spatial_cv_median_auc_smap": float(cv_df["auc_with_smap"].median()) if not cv_df.empty else float("nan"),
        "spatial_cv_median_auc_nosmap": float(cv_df["auc_no_smap"].median()) if not cv_df.empty else float("nan"),
        "extension_summary": ext_summary,
        "peak_rss_mb": float(get_peak_rss_mb()),
    }
    with open(cfg.out_dir / "stage4_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary
