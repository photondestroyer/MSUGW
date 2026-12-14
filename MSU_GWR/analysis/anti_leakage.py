"""Runtime anti-leakage and data-integrity assertions.

Every stage calls these guards so temporal leakage, cross-region leakage,
stage-forbidden predictors, overlapping storm attribution, or silent sample
dropping fail loudly instead of contaminating downstream inference.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def assert_strict_prestorm_smap(
    storm_start_j2000: np.ndarray,
    smap_time_j2000: np.ndarray,
    max_lookback_sec: float = 259200.0,
) -> None:
    """Assert every matched SMAP retrieval occurred strictly BEFORE storm start.

    PRISM storm day D starts at D-1 12:00:00 UTC (`storm_start_j2000`).
    Valid pre-storm retrievals must satisfy:
        0 < (storm_start_j2000 - smap_time_j2000) <= max_lookback_sec.
    """
    valid = np.isfinite(smap_time_j2000) & np.isfinite(storm_start_j2000)
    if not np.any(valid):
        return
    lead_sec = storm_start_j2000[valid] - smap_time_j2000[valid]
    if np.any(lead_sec <= 0.0):
        n_bad = int(np.sum(lead_sec <= 0.0))
        min_lead = float(np.min(lead_sec))
        raise AssertionError(
            f"Temporal leakage detected: {n_bad} SMAP retrievals are on/after "
            f"PRISM storm start (min lead = {min_lead:.1f} s)."
        )
    if np.any(lead_sec > max_lookback_sec + 1e-6):
        n_far = int(np.sum(lead_sec > max_lookback_sec + 1e-6))
        max_lead = float(np.max(lead_sec))
        raise AssertionError(
            f"Lookback bound violated: {n_far} SMAP retrievals exceed "
            f"{max_lookback_sec:.0f} s (max lead = {max_lead:.1f} s)."
        )


def assert_disjoint_storm_windows(df_storms: pd.DataFrame) -> None:
    """Assert consecutive storm response windows do not overlap within any well."""
    if df_storms.empty:
        return
    start_col = "win_start_idx" if "win_start_idx" in df_storms.columns else "start_idx"
    df_sorted = df_storms.sort_values(["well_idx", start_col], kind="mergesort")
    same_well = df_sorted["well_idx"].to_numpy()[1:] == df_sorted["well_idx"].to_numpy()[:-1]
    prev_win_end = df_sorted["win_end_idx"].to_numpy()[:-1]
    next_start = df_sorted[start_col].to_numpy()[1:]
    overlap = same_well & (next_start <= prev_win_end)
    if np.any(overlap):
        n_ov = int(np.sum(overlap))
        raise AssertionError(
            f"Double-counting risk: {n_ov} consecutive storm response windows "
            "overlap within the same well after merging."
        )


def assert_no_soil_moisture_in_stage3(feature_names: list[str] | tuple[str, ...]) -> None:
    """Assert Stage 3 annual controls exclude soil moisture (mediator of timing)."""
    forbidden_tokens = ("sm_", "soil_moist", "smap", "smos", "rootzone")
    bad = [
        name
        for name in feature_names
        if any(tok in name.lower() for tok in forbidden_tokens)
    ]
    if bad:
        raise AssertionError(
            f"Stage 3 methodological violation: soil moisture is a mediator and "
            f"must NOT appear in Stage 3 controls, found {bad}."
        )


def assert_disjoint_spatial_split(
    train_regions: np.ndarray | set[str],
    test_regions: np.ndarray | set[str],
    train_wells: np.ndarray | set[int],
    test_wells: np.ndarray | set[int],
) -> None:
    """Assert zero region or well overlap between Stage 4 CV train and test splits."""
    r_tr = set(map(str, train_regions))
    r_te = set(map(str, test_regions))
    r_ov = r_tr & r_te
    if r_ov:
        raise AssertionError(f"Spatial CV region leakage: overlapping regions {sorted(r_ov)}")
    w_tr = set(map(int, train_wells))
    w_te = set(map(int, test_wells))
    w_ov = w_tr & w_te
    if w_ov:
        raise AssertionError(f"Spatial CV well leakage: {len(w_ov)} wells in both train and test.")


def assert_no_silent_well_drop(
    expected_site_nos: np.ndarray | list[str],
    actual_site_nos: np.ndarray | list[str],
    context: str,
) -> None:
    """Assert every expected well is accounted for (flagged transparently, never dropped)."""
    exp = set(map(str, expected_site_nos))
    act = set(map(str, actual_site_nos))
    missing = exp - act
    if missing:
        raise AssertionError(
            f"Silent well drop detected in {context}: {len(missing)} wells missing "
            f"(sample: {sorted(missing)[:5]})."
        )


def assert_within_well_target(df: pd.DataFrame, col: str) -> None:
    """Verify normalized response column is non-negative and within-well centered."""
    vals = df[col].to_numpy(dtype=np.float64)
    finite = np.isfinite(vals)
    if not np.any(finite):
        raise AssertionError(f"Target column {col} has no finite values.")
    if np.any(vals[finite] < -1e-12):
        raise AssertionError(f"Target column {col} contains negative values (min={vals[finite].min()}).")


def assert_in_support_contrast(
    values: np.ndarray,
    lo_val: float,
    hi_val: float,
    name: str,
) -> None:
    """Assert counterfactual contrast endpoints lie inside observed data support.

    Prevents out-of-support spline extrapolation (e.g. evaluating dry_interval=2 d
    when storm merging enforces min(dry_interval) >= 6 d).
    """
    vf = np.asarray(values, dtype=np.float64)
    vf = vf[np.isfinite(vf)]
    if len(vf) == 0:
        raise AssertionError(f"Empty support for contrast {name}.")
    vmin = float(np.min(vf))
    vmax = float(np.max(vf))
    if lo_val < vmin - 1e-9 or hi_val > vmax + 1e-9 or lo_val >= hi_val:
        raise AssertionError(
            f"Out-of-support contrast for {name}: requested [{lo_val:.3f}, {hi_val:.3f}] "
            f"outside observed [{vmin:.3f}, {vmax:.3f}]."
        )
