"""Central configuration, physical constants, bitmasks, and memory utilities."""

from __future__ import annotations

import ctypes
import os
import sys
from ctypes import wintypes
from dataclasses import dataclass, field
from pathlib import Path

VENV_SITE_PACKAGES = r"H:\MSU_GWR\scope_pull\.venv\Lib\site-packages"
if os.path.isdir(VENV_SITE_PACKAGES) and VENV_SITE_PACKAGES not in sys.path:
    sys.path.insert(0, VENV_SITE_PACKAGES)


class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def _query_memory_counters() -> _PROCESS_MEMORY_COUNTERS | None:
    try:
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        fn = getattr(k32, "K32GetProcessMemoryInfo", None)
        if fn is None:
            psapi = ctypes.WinDLL("psapi", use_last_error=True)
            fn = psapi.GetProcessMemoryInfo
        fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(_PROCESS_MEMORY_COUNTERS), wintypes.DWORD]
        fn.restype = wintypes.BOOL
        counters = _PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(counters)
        if fn(k32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            return counters
    except Exception:
        pass
    return None


def get_rss_mb() -> float:
    """Return current process working set (RSS) in MiB on Windows."""
    c = _query_memory_counters()
    return float(c.WorkingSetSize) / (1024.0 * 1024.0) if c is not None else float("nan")


def get_peak_rss_mb() -> float:
    """Return peak process working set (RSS) in MiB on Windows."""
    c = _query_memory_counters()
    return float(c.PeakWorkingSetSize) / (1024.0 * 1024.0) if c is not None else float("nan")


@dataclass
class AnalysisConfig:
    """Configuration for the four-stage rainfall-recharge analysis pipeline."""

    root_dir: Path = field(default_factory=lambda: Path(r"H:\MSU_GWR"))
    data_dir: Path = field(default_factory=lambda: Path(r"H:\MSU_GWR\data\plan_scope_nc"))
    analysis_dir: Path = field(default_factory=lambda: Path(r"H:\MSU_GWR\analysis"))
    cache_dir: Path = field(default_factory=lambda: Path(r"H:\MSU_GWR\analysis\cache"))
    out_dir: Path = field(default_factory=lambda: Path(r"H:\MSU_GWR\analysis\outputs"))
    fig_dir: Path = field(default_factory=lambda: Path(r"H:\MSU_GWR\analysis\figures"))

    seed: int = 42
    bootstrap_reps: int = 200

    # Chunk-aligned batching for streaming NetCDF access
    prism_batch_wells: int = 64
    smap_batch_wells: int = 256

    # SMAP bitmasks & valid bounds
    # surf_am/pm bits: snow_or_ice(32), perm_snow(64), model_frozen(256)
    # Exclude out-of-swath fill 2047 (0x07FF) and bit 128 (false positive in summer coastal/urban pixels)
    smap_frozen_snow_mask: int = 32 | 64 | 256  # 352
    smap_fill_uint16: int = 65534
    smap_out_of_swath_uint16: int = 2047
    smap_qual_rec_bit: int = 1
    sm_min_valid: float = 0.015
    sm_max_valid: float = 0.65
    smap_l4_max_valid: float = 0.90

    # Time constants
    j2000_noon_np: str = "2000-01-01T12:00:00"
    prestorm_lookback_hours: float = 72.0
    prestorm_lookback_sec: float = 72.0 * 3600.0

    # USGS GWL sentinel bounds (feet below land surface)
    gwl_min_ft: float = -50.0
    gwl_max_ft: float = 5000.0

    # Stage 1 parameters
    isolated_rain_min_mm: float = 5.0
    isolated_pre_dry_days: int = 3
    dry_day_thresh_mm: float = 0.5
    max_lag_days: int = 14
    default_response_window_days: int = 4
    # PRISM day D spans 12:00 UTC D-1 to 12:00 UTC D, so part of the rise lands on calendar day D-1
    response_lead_days: int = 1
    min_response_window_days: int = 2
    max_response_window_days: int = 7
    rain_free_noise_quantile: float = 0.95
    min_usable_days: int = 365

    # Stage 2 parameters
    storm_thresh_primary_mm: float = 0.5
    storm_thresh_sens_mm: float = 1.0
    precip_pre_window_days: int = 14
    pet_pre_window_days: int = 7
    causal_sm_min_history: int = 30
    spline_df: int = 3
    logit_l2_slope_penalty: float = 1e-4

    # Stage 2 -> Stage 3 diagnostic gate thresholds
    gate_max_rain_free_spearman_abs: float = 0.15
    gate_min_smap_overlap_wells: int = 200
    gate_min_storms: int = 5000

    # Stage 3 annual parameters
    wy_min_valid_rpsy_days: int = 329  # >= 90% of 365 days
    wy_min_valid_ppt_days: int = 347   # >= 95% of 365 days

    # Stage 4 parameters
    cv_min_test_wells_per_huc2: int = 5
    mrc_mindrytime: int = 3
    mrc_maxdelprec: float = 0.5
    mrc_tseg_given: int = 6
    mrc_maxslope: float = 0.0
    mrc_min_segments: int = 10

    def ensure_dirs(self) -> None:
        """Create output, cache, and figure directories if missing."""
        for p in (self.analysis_dir, self.cache_dir, self.out_dir, self.fig_dir):
            p.mkdir(parents=True, exist_ok=True)
