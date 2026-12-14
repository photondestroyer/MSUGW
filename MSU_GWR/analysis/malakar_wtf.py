"""Faithful Python port of Malakar et al. (2025) MRC fitting & daily RpSy estimation.

Mirrors the published R workflow:
- MRC_Data_Preparation.R
- MRC_FIT.R (poly_degree=1, through_origin=FALSE, mindrytime=3d, maxdelprec=0.5mm,
  tseg_given=6d, maxslope=0, bin_size=0)
- Daily RpSy_Calculation.R (DH = a + b*H; PRED[t] = H[t-1] - |DH[t-1]|;
  RpSy[t] = max(0, H[t] - PRED[t]))

Includes strict gap safety (returns NaN when consecutive daily observations are
missing) and validation against the published 485-well Malakar NetCDF record.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from analysis.config import AnalysisConfig
from analysis.io_utils import (
    load_gwl_daily,
    load_malakar_recharge,
    load_prism_daily,
    load_well_metadata,
)


_SEG_WEIGHTS = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5], dtype=np.float64) / 17.5


@dataclass
class MRCFitResult:
    """Parameters & diagnostics from fitting a single well's Master Recession Curve."""

    intercept_a: float
    slope_b: float
    adj_r2: float
    n_candidate_segments: int
    n_recession_segments: int
    mrc_valid: bool


def fit_mrc_and_estimate_rpsy_single(
    dates_d: np.ndarray,
    depth_ft: np.ndarray,
    ppt_mm: np.ndarray,
    alt_va_ft: float = 0.0,
    mindrytime: int = 3,
    maxdelprec: float = 0.5,
    tseg_given: int = 6,
    maxslope: float = 0.0,
    min_segments: int = 10,
) -> tuple[MRCFitResult, np.ndarray]:
    """Fit parametric linear MRC (dH/dt = a + b*H) and estimate daily RpSy (mm/day).

    `dates_d`, `depth_ft`, and `ppt_mm` must share the same daily alignment.
    `depth_ft` is depth below land surface in feet (larger = deeper).
    """
    n_grid = len(dates_d)
    rpsy_out = np.full(n_grid, np.nan, dtype=np.float32)

    alt = float(alt_va_ft) if np.isfinite(alt_va_ft) else 0.0
    # Convert USGS depth-below-surface (ft) to water-table elevation H (m)
    h_grid = (alt - depth_ft.astype(np.float64)) * 0.3048
    valid_both = np.isfinite(h_grid) & np.isfinite(ppt_mm)
    idx_v = np.where(valid_both)[0]

    if len(idx_v) < mindrytime + tseg_given + 20:
        return (
            MRCFitResult(
                intercept_a=float("nan"),
                slope_b=float("nan"),
                adj_r2=float("nan"),
                n_candidate_segments=0,
                n_recession_segments=0,
                mrc_valid=False,
            ),
            rpsy_out,
        )

    # MRC_Data_Preparation.R equivalents on the valid observation sequence
    t_days = (dates_d[idx_v] - dates_d[idx_v[0]]).astype(np.int64)
    elev = h_grid[idx_v]
    precip_cum = np.cumsum(np.maximum(ppt_mm[idx_v].astype(np.float64), 0.0))

    # Points preceded by >= mindrytime days with negligible cumulative precip increase
    ipc = np.where((precip_cum[mindrytime:] - precip_cum[:-mindrytime]) < maxdelprec)[0] + mindrytime
    npc = len(ipc)
    if npc <= tseg_given:
        return (
            MRCFitResult(float("nan"), float("nan"), float("nan"), 0, 0, False),
            rpsy_out,
        )

    iseg = ipc[np.arange(0, npc - tseg_given, tseg_given)]
    lsegm1 = tseg_given - 1
    tdeltarget = float(lsegm1)
    tnegl = 1.0 / 3.0

    gapless = (t_days[iseg + lsegm1] - t_days[iseg] - tdeltarget) < tnegl
    dry_seg = (precip_cum[iseg + lsegm1] - precip_cum[iseg]) < maxdelprec
    isegc = iseg[gapless & dry_seg]
    nsegc = len(isegc)

    if nsegc < min_segments:
        return (
            MRCFitResult(float("nan"), float("nan"), float("nan"), int(nsegc), 0, False),
            rpsy_out,
        )

    # Vectorized OLS slope and mean elevation on 6-day gapless recession segments
    offsets = np.arange(tseg_given, dtype=np.int64)[None, :]
    seg_mat = elev[isegc[:, None] + offsets]  # (nsegc, 6)
    if tseg_given == 6:
        seg_slo = seg_mat @ _SEG_WEIGHTS
    else:
        ti = np.arange(tseg_given, dtype=np.float64) - 0.5 * (tseg_given - 1)
        seg_slo = (seg_mat @ ti) / float(np.sum(ti * ti))
    seg_ele = np.mean(seg_mat, axis=1)

    keep_rec = seg_slo <= maxslope
    nsegcf = int(np.sum(keep_rec))
    if nsegcf < min_segments:
        return (
            MRCFitResult(float("nan"), float("nan"), float("nan"), int(nsegc), nsegcf, False),
            rpsy_out,
        )

    H_rec = seg_ele[keep_rec]
    S_rec = seg_slo[keep_rec]
    if float(np.std(H_rec)) <= 1e-10:
        # Flat water level has no identifiable H vs dH/dt slope; fit constant recession
        a = float(np.mean(S_rec))
        b = 0.0
        adj_r2 = 0.0
    else:
        # OLS: S_rec = a + b * H_rec
        h_bar = float(np.mean(H_rec))
        s_bar = float(np.mean(S_rec))
        dh = H_rec - h_bar
        ds = S_rec - s_bar
        b = float(np.sum(dh * ds) / np.sum(dh * dh))
        a = float(s_bar - b * h_bar)
        resid = S_rec - (a + b * H_rec)
        tss = float(np.sum(ds * ds))
        rss = float(np.sum(resid * resid))
        r2 = 1.0 - (rss / tss) if tss > 1e-16 else 0.0
        adj_r2 = 1.0 - (1.0 - r2) * (nsegcf - 1) / max(nsegcf - 2, 1)

    # Valid exponential recession typically exhibits b <= 0 (steeper decline at shallower/higher H),
    # or at least finite parameters producing sensible non-negative recession
    mrc_ok = bool(np.isfinite(a) and np.isfinite(b) and (b < 0.0))

    # Daily RpSy calculation on consecutive calendar days (strict gap safety)
    dh_grid = a + b * h_grid
    consec = np.zeros(n_grid, dtype=bool)
    consec[1:] = (
        (dates_d[1:] - dates_d[:-1]).astype(np.int64) == 1
    ) & np.isfinite(h_grid[1:]) & np.isfinite(h_grid[:-1])

    pred = np.full(n_grid, np.nan, dtype=np.float64)
    pred[1:] = h_grid[:-1] - np.abs(dh_grid[:-1])
    dif_m = np.where(consec, np.maximum(0.0, h_grid - pred), np.nan)
    rpsy_out = (dif_m * 1000.0).astype(np.float32)  # convert m -> mm

    return (
        MRCFitResult(
            intercept_a=a,
            slope_b=b,
            adj_r2=float(adj_r2),
            n_candidate_segments=int(nsegc),
            n_recession_segments=nsegcf,
            mrc_valid=mrc_ok,
        ),
        rpsy_out,
    )


def validate_against_malakar_485(cfg: AnalysisConfig) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Validate Python Malakar MRC/WTF port against the 485 published Malakar records."""
    cfg.ensure_dirs()
    df_meta = load_well_metadata(cfg)
    rpsy_dates, site_no_r, rpsy_pub_mm, _ = load_malakar_recharge(cfg)

    meta_m = df_meta[df_meta["in_malakar"] == 1].copy().reset_index(drop=True)
    order_map = {s: i for i, s in enumerate(meta_m["site_no"])}
    meta_m = meta_m.iloc[[order_map[s] for s in site_no_r]].reset_index(drop=True)
    well_idx = meta_m["well_idx"].to_numpy(dtype=np.int64)

    ppt_dates, ppt_4km = load_prism_daily(cfg, well_idx, scale="4km")
    gwl_dates, depth_clean_ft, _flags, _sent = load_gwl_daily(cfg, well_idx)

    # Align PRISM and USGS GWL onto rpsy_dates (1982-10-02 to 2022-09-30)
    ppt_map = {d: i for i, d in enumerate(ppt_dates)}
    gwl_map = {d: i for i, d in enumerate(gwl_dates)}
    p_cols = np.array([ppt_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    g_cols = np.array([gwl_map.get(d, -1) for d in rpsy_dates], dtype=np.int64)
    vp = p_cols >= 0
    vg = g_cols >= 0

    rows: list[dict[str, Any]] = []
    for i in range(len(meta_m)):
        mi = meta_m.iloc[i]
        p_row = np.full(len(rpsy_dates), np.nan, dtype=np.float32)
        p_row[vp] = ppt_4km[i, p_cols[vp]]
        d_row = np.full(len(rpsy_dates), np.nan, dtype=np.float32)
        d_row[vg] = depth_clean_ft[i, g_cols[vg]]

        mrc, py_rpsy = fit_mrc_and_estimate_rpsy_single(
            rpsy_dates,
            d_row,
            p_row,
            alt_va_ft=float(mi["alt_va_ft"]),
            mindrytime=cfg.mrc_mindrytime,
            maxdelprec=cfg.mrc_maxdelprec,
            tseg_given=cfg.mrc_tseg_given,
            maxslope=cfg.mrc_maxslope,
            min_segments=cfg.mrc_min_segments,
        )
        pub = rpsy_pub_mm[i].astype(np.float64)
        est = py_rpsy.astype(np.float64)
        both = np.isfinite(pub) & np.isfinite(est)
        if int(np.sum(both)) >= 30 and np.std(pub[both]) > 0 and np.std(est[both]) > 0:
            r_daily = float(np.corrcoef(pub[both], est[both])[0, 1])
            mae_mm = float(np.mean(np.abs(pub[both] - est[both])))
        else:
            r_daily = float("nan")
            mae_mm = float("nan")

        # Also check 4-day window sum correlation (Stage 2 scale)
        if int(np.sum(both)) >= 60:
            pub_4d = pd.Series(np.where(both, pub, np.nan)).rolling(4).sum().to_numpy()
            est_4d = pd.Series(np.where(both, est, np.nan)).rolling(4).sum().to_numpy()
            b4 = np.isfinite(pub_4d) & np.isfinite(est_4d)
            r_4d = (
                float(np.corrcoef(pub_4d[b4], est_4d[b4])[0, 1])
                if int(np.sum(b4)) >= 30 and np.std(pub_4d[b4]) > 0 and np.std(est_4d[b4]) > 0
                else float("nan")
            )
        else:
            r_4d = float("nan")

        rows.append(
            {
                "site_no": str(mi["site_no"]),
                "huc2": str(mi["huc2"]),
                "mrc_valid": mrc.mrc_valid,
                "n_recession_segments": mrc.n_recession_segments,
                "slope_b": mrc.slope_b,
                "n_overlap_days": int(np.sum(both)),
                "daily_pearson_r": r_daily,
                "win4d_pearson_r": r_4d,
                "daily_mae_mm": mae_mm,
            }
        )

    df_val = pd.DataFrame(rows)
    df_val.to_csv(cfg.out_dir / "stage4_malakar_port_validation.csv", index=False)
    r_med = float(df_val["daily_pearson_r"].median())
    r4_med = float(df_val["win4d_pearson_r"].median())
    summary = {
        "n_wells_validated": int(len(df_val)),
        "n_mrc_valid": int(df_val["mrc_valid"].sum()),
        "median_daily_pearson_r": r_med,
        "p25_daily_pearson_r": float(df_val["daily_pearson_r"].quantile(0.25)),
        "median_4day_pearson_r": r4_med,
        "median_daily_mae_mm": float(df_val["daily_mae_mm"].median()),
    }
    print(
        f"[malakar_wtf] Validation on 485 wells: median daily r={r_med:.4f}, "
        f"median 4-day r={r4_med:.4f}, median MAE={summary['median_daily_mae_mm']:.3f} mm/d"
    )
    return df_val, summary
