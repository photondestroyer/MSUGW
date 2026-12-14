"""Chunk-aligned streaming NetCDF readers and compact cache management."""

from __future__ import annotations

import datetime as dt
import os
from pathlib import Path
from typing import Literal

import netCDF4
import numpy as np
import pandas as pd

from analysis.config import AnalysisConfig, get_rss_mb


_EPOCH_J2000_NOON = np.datetime64("2000-01-01T12:00:00", "s")
_EPOCH_1900 = dt.date(1900, 1, 1)


def _decode_time_days(ds: netCDF4.Dataset, var_name: str = "time") -> np.ndarray:
    """Decode a NetCDF CF-days time coordinate into numpy datetime64[D]."""
    tvar = ds.variables[var_name]
    units = str(tvar.units)
    # Example: 'days since 1981-01-01 00:00:00'
    anchor_str = units.split("since", 1)[1].strip().split()[0]
    anchor = np.datetime64(anchor_str, "D")
    offsets = np.asarray(tvar[:], dtype=np.int64)
    return anchor + offsets.astype("timedelta64[D]")


def date_to_prism_start_j2000_sec(dates_d: np.ndarray) -> np.ndarray:
    """Convert PRISM date D to start of PRISM 24h day (D-1 12:00 UTC) in J2000-noon seconds.

    PRISM daily precipitation for date D covers the 24h ending at 12:00 UTC on D,
    so the rainfall accumulation window begins at 12:00 UTC on D - 1.
    """
    start_dt = dates_d.astype("datetime64[s]") - np.timedelta64(12, "h")
    return (start_dt - _EPOCH_J2000_NOON).astype("timedelta64[s]").astype(np.float64)


def build_or_load_prism_compact(cfg: AnalysisConfig) -> Path:
    """Stream prism_ppt_800m_daily_wells.nc in 64-well batches to build a compact cache.

    Extracts two 2D arrays (6912 x 16775) from the 4D (6912 x 16775 x 5 x 5) file:
    - ppt_4km: mean over the 5x5 800m grid (matching the PRISM 4 km cell used by Malakar)
    - ppt_800m: value at the well's own 800m pixel (well_row, well_col)
    Peak memory remains tiny (~45 MB per 64-well batch) instead of 11.6 GB.
    """
    cfg.ensure_dirs()
    out_path = cfg.cache_dir / "prism_ppt_compact.nc"
    src_path = cfg.data_dir / "prism_ppt_800m_daily_wells.nc"

    if out_path.exists():
        with netCDF4.Dataset(out_path, "r") as dst:
            if getattr(dst, "attrs_complete", 0) == 1:
                return out_path

    tmp_path = cfg.cache_dir / "prism_ppt_compact.nc.tmp"
    if tmp_path.exists():
        tmp_path.unlink()

    print(f"[io_utils] Building compact PRISM cache {out_path} (64-well streaming)...")
    with netCDF4.Dataset(src_path, "r") as src, netCDF4.Dataset(tmp_path, "w") as dst:
        n_wells = len(src.dimensions["well"])
        n_time = len(src.dimensions["time"])
        dst.createDimension("well", n_wells)
        dst.createDimension("time", n_time)

        t_dst = dst.createVariable("time", "i4", ("time",))
        t_src = src.variables["time"]
        t_dst[:] = t_src[:]
        t_dst.units = t_src.units
        t_dst.calendar = getattr(t_src, "calendar", "standard")
        t_dst.long_name = getattr(t_src, "long_name", "PRISM day ending 12:00 UTC")

        v_site = dst.createVariable("site_no", str, ("well",))
        v_site[:] = src.variables["site_no"][:]

        v_4k = dst.createVariable(
            "ppt_4km",
            "f4",
            ("well", "time"),
            zlib=True,
            complevel=3,
            chunksizes=(64, 3653),
            fill_value=np.float32(np.nan),
        )
        v_4k.units = "mm"
        v_4k.long_name = "PRISM daily precipitation (4 km cell = mean of 5x5 800m block)"

        v_800 = dst.createVariable(
            "ppt_800m",
            "f4",
            ("well", "time"),
            zlib=True,
            complevel=3,
            chunksizes=(64, 3653),
            fill_value=np.float32(np.nan),
        )
        v_800.units = "mm"
        v_800.long_name = "PRISM daily precipitation at well's 800 m cell"

        well_rows = np.asarray(src.variables["well_row"][:], dtype=np.int64)
        well_cols = np.asarray(src.variables["well_col"][:], dtype=np.int64)
        ppt_var = src.variables["ppt"]
        ppt_var.set_auto_mask(False)

        batch = cfg.prism_batch_wells
        for w0 in range(0, n_wells, batch):
            w1 = min(w0 + batch, n_wells)
            block = np.asarray(ppt_var[w0:w1, :, :, :], dtype=np.float32)
            valid = block > np.float32(-9000.0)
            block_nan = np.where(valid, block, np.float32(np.nan))

            # 4 km cell mean avoiding RuntimeWarning on all-NaN slices
            cnt = np.sum(valid, axis=(2, 3))
            s = np.sum(np.where(valid, block, np.float32(0.0)), axis=(2, 3))
            p4k = np.where(cnt > 0, s / np.maximum(cnt, 1), np.float32(np.nan))
            v_4k[w0:w1, :] = p4k

            # Exact 800m pixel at (well_row, well_col)
            idx_local = np.arange(w1 - w0)
            p800 = block_nan[idx_local, :, well_rows[w0:w1], well_cols[w0:w1]]
            v_800[w0:w1, :] = p800

            if w0 % (batch * 16) == 0 or w1 == n_wells:
                print(
                    f"  PRISM cache progress: {w1}/{n_wells} wells "
                    f"(RSS={get_rss_mb():.0f} MB)"
                )

        dst.attrs_complete = 1
        dst.sync()

    if out_path.exists():
        out_path.unlink()
    os.replace(tmp_path, out_path)
    print(f"[io_utils] Saved compact PRISM cache ({out_path.stat().st_size / 1e6:.1f} MB).")
    return out_path


def _decode_char_or_str(arr: np.ndarray) -> list[str]:
    out = []
    for x in arr:
        if isinstance(x, bytes):
            out.append(x.decode("utf-8", errors="ignore").strip())
        elif isinstance(x, np.ma.MaskedArray) or np.ma.is_masked(x):
            out.append("")
        else:
            s = str(x).strip()
            out.append("" if s in ("--", "nan", "None") else s)
    return out


def load_well_metadata(cfg: AnalysisConfig) -> pd.DataFrame:
    """Load merged per-well metadata and static/annual setting attributes for all 6,912 wells."""
    with netCDF4.Dataset(cfg.data_dir / "wells.nc", "r") as ds:
        n = len(ds.dimensions["well"])
        huc_raw = _decode_char_or_str(ds.variables["huc_cd"][:])
        huc2 = [h[:2] if len(h) >= 2 else "UNK" for h in huc_raw]
        df = pd.DataFrame(
            {
                "well_idx": np.arange(n, dtype=np.int32),
                "site_no": _decode_char_or_str(ds.variables["site_no"][:]),
                "in_malakar": np.asarray(ds.variables["in_malakar"][:], dtype=np.int8),
                "lat": np.asarray(ds.variables["lat"][:], dtype=np.float64),
                "lon": np.asarray(ds.variables["lon"][:], dtype=np.float64),
                "state_cd": _decode_char_or_str(ds.variables["state_cd"][:]),
                "huc_cd": huc_raw,
                "huc2": huc2,
                "alt_va_ft": np.asarray(ds.variables["alt_va"][:], dtype=np.float64),
                "well_depth_ft": np.asarray(ds.variables["well_depth_va"][:], dtype=np.float64),
                "nat_aqfr_cd": _decode_char_or_str(ds.variables["nat_aqfr_cd"][:]),
                "aqfr_type_cd": _decode_char_or_str(ds.variables["aqfr_type_cd"][:]),
                "malakar_depth_m": np.asarray(ds.variables["malakar_depth"][:], dtype=np.float64),
                "vg_n": np.asarray(ds.variables["vg_n"][:], dtype=np.float64),
                "vg_alpha": np.asarray(ds.variables["vg_alpha"][:], dtype=np.float64),
            }
        )

    with netCDF4.Dataset(cfg.data_dir / "setting_derived_wells.nc", "r") as ds:
        df["P_ann_mm"] = np.asarray(ds.variables["P"][:], dtype=np.float64)
        df["ET0_ann_mm"] = np.asarray(ds.variables["ET0"][:], dtype=np.float64)
        df["aridity_index"] = np.asarray(ds.variables["aridity_index"][:], dtype=np.float64)
        df["aridity_class"] = np.asarray(ds.variables["aridity_class"][:], dtype=np.int8)
        df["depth_to_water_median_ft"] = np.asarray(
            ds.variables["depth_to_water_median"][:], dtype=np.float64
        )
        df["depth_days"] = np.asarray(ds.variables["depth_days"][:], dtype=np.int32)

    aridity_labels = {
        0: "no_data",
        1: "hyper_arid",
        2: "arid",
        3: "semi_arid",
        4: "dry_subhumid",
        5: "humid",
    }
    df["aridity_label"] = df["aridity_class"].map(aridity_labels).fillna("no_data")

    with netCDF4.Dataset(cfg.data_dir / "stream_distance_wells.nc", "r") as ds:
        df["dist_to_flowline_m"] = np.asarray(
            ds.variables["dist_to_flowline"][:], dtype=np.float64
        )
        df["flowline_streamorder"] = np.asarray(
            ds.variables["flowline_streamorder"][:], dtype=np.float64
        )

    with netCDF4.Dataset(cfg.data_dir / "polaris_soil_texture_wells.nc", "r") as ds:
        # Depth-averaged 0-100 cm texture (indices 0..4 cover bottom depths 5,15,30,60,100)
        weights = np.array([5.0, 10.0, 15.0, 30.0, 40.0], dtype=np.float64) / 100.0
        for tex in ("sand", "silt", "clay"):
            arr = np.asarray(ds.variables[tex][:, :5], dtype=np.float64)
            df[f"{tex}_0_100cm_pct"] = np.nansum(arr * weights[None, :], axis=1)

    with netCDF4.Dataset(cfg.data_dir / "annual_nlcd_landcover_wells.nc", "r") as ds:
        lc_codes = np.asarray(ds.variables["lc_class"][:], dtype=np.int32)
        years = np.asarray(ds.variables["year"][:], dtype=np.int32)
        yr_mask = years >= 2010
        f1 = np.asarray(ds.variables["frac_1km"][:, yr_mask, :], dtype=np.float64)
        f5 = np.asarray(ds.variables["frac_5km"][:, yr_mask, :], dtype=np.float64)
        f1_mean = np.nanmean(f1, axis=1)
        f5_mean = np.nanmean(f5, axis=1)

        urban_idx = np.isin(lc_codes, [21, 22, 23, 24])
        crop_idx = lc_codes == 82
        water_idx = lc_codes == 11
        df["nlcd_urban_1km"] = np.nansum(f1_mean[:, urban_idx], axis=1)
        df["nlcd_urban_5km"] = np.nansum(f5_mean[:, urban_idx], axis=1)
        df["nlcd_crop_1km"] = np.nansum(f1_mean[:, crop_idx], axis=1)
        df["nlcd_water_1km"] = np.nansum(f1_mean[:, water_idx], axis=1)

    with netCDF4.Dataset(cfg.data_dir / "lanid_irrigation_wells.nc", "r") as ds:
        f1_irr = np.asarray(ds.variables["irr_frac_1km"][:], dtype=np.float64)
        f5_irr = np.asarray(ds.variables["irr_frac_5km"][:], dtype=np.float64)
        df["lanid_irr_1km_max"] = np.nanmax(f1_irr, axis=1)
        df["lanid_irr_1km_mean"] = np.nanmean(f1_irr, axis=1)
        df["lanid_irr_5km_max"] = np.nanmax(f5_irr, axis=1)
        df["lanid_irrFreq"] = np.asarray(ds.variables["irrFreq"][:], dtype=np.float64)

    return df


def load_malakar_recharge(cfg: AnalysisConfig) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load Malakar et al. (2025) RpSy and RpSyu converted to mm/day for the 485 wells."""
    with netCDF4.Dataset(cfg.data_dir / "recharge_rpsy_malakar2025.nc", "r") as ds:
        dates = _decode_time_days(ds, "time")
        site_no = np.asarray(_decode_char_or_str(ds.variables["site_no"][:]))
        rpsy_var = ds.variables["rpsy"]
        rpsy_var.set_auto_mask(False)
        rpsyu_var = ds.variables["rpsyu"]
        rpsyu_var.set_auto_mask(False)
        rpsy_mm = np.asarray(rpsy_var[:], dtype=np.float32) * np.float32(1000.0)
        rpsyu_mm = np.asarray(rpsyu_var[:], dtype=np.float32) * np.float32(1000.0)
    return dates, site_no, rpsy_mm, rpsyu_mm


def load_prism_daily(
    cfg: AnalysisConfig,
    well_indices: np.ndarray,
    scale: Literal["4km", "800m"] = "4km",
) -> tuple[np.ndarray, np.ndarray]:
    """Load PRISM daily precipitation (mm) for specified well indices from compact cache."""
    cache_path = build_or_load_prism_compact(cfg)
    var_name = "ppt_4km" if scale == "4km" else "ppt_800m"
    with netCDF4.Dataset(cache_path, "r") as ds:
        dates = _decode_time_days(ds, "time")
        v = ds.variables[var_name]
        v.set_auto_mask(False)
        ppt = np.asarray(v[well_indices, :], dtype=np.float32)
    return dates, ppt


def load_pet_daily(cfg: AnalysisConfig, well_indices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Load decoded gridMET reference ET (mm/day) for specified well indices."""
    with netCDF4.Dataset(cfg.data_dir / "gridmet_pet_daily_wells.nc", "r") as ds:
        dates = _decode_time_days(ds, "time")
        v = ds.variables["pet"]
        # Use auto_mask/scale because pet is packed int16 with scale_factor=0.1
        v.set_auto_maskandscale(True)
        arr = v[well_indices, :]
        pet = np.ma.filled(arr, np.nan).astype(np.float32)
    # Sanity check against corrupted packing
    finite = np.isfinite(pet)
    if np.any(finite) and (np.nanmax(pet) > 40.0 or np.nanmin(pet) < 0.0):
        raise AssertionError(
            f"Decoded gridMET PET out of plausible physical bounds [0, 40] mm/d: "
            f"min={np.nanmin(pet):.3f}, max={np.nanmax(pet):.3f}"
        )
    return dates, pet


def load_gwl_daily(
    cfg: AnalysisConfig, well_indices: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load USGS daily water depth (ft below land surface), flags, and sentinel mask."""
    with netCDF4.Dataset(cfg.data_dir / "usgs_daily_water_levels_wells.nc", "r") as ds:
        dates = _decode_time_days(ds, "time")
        dm = ds.variables["depth_mean"]
        dm.set_auto_mask(False)
        fl = ds.variables["flag_mean"]
        fl.set_auto_mask(False)
        depth_ft = np.asarray(dm[well_indices, :], dtype=np.float32)
        flags = np.asarray(fl[well_indices, :], dtype=np.uint8)

    sentinel = np.isfinite(depth_ft) & (
        (depth_ft < cfg.gwl_min_ft) | (depth_ft > cfg.gwl_max_ft)
    )
    depth_clean_ft = np.where(sentinel, np.float32(np.nan), depth_ft)
    return dates, depth_clean_ft, flags, sentinel


def _clean_smap_vals(
    sm: np.ndarray,
    tm: np.ndarray,
    qual: np.ndarray,
    surf: np.ndarray | None,
    cfg: AnalysisConfig,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mask fill values, out-of-range soil moisture, and frozen/snow retrievals."""
    valid = (
        np.isfinite(sm)
        & (sm >= cfg.sm_min_valid)
        & (sm <= cfg.sm_max_valid)
        & np.isfinite(tm)
        & (tm > -1e6)
    )
    if surf is not None:
        valid_surf = (surf != cfg.smap_fill_uint16) & (surf != cfg.smap_out_of_swath_uint16)
        surf_ok = valid_surf & ((surf & cfg.smap_frozen_snow_mask) == 0)
        valid &= surf_ok

    sm_clean = np.where(valid, sm, np.float32(np.nan))
    tm_clean = np.where(valid, tm, np.float64(np.nan))
    qual_rec = valid & (qual != cfg.smap_fill_uint16) & ((qual & cfg.smap_qual_rec_bit) == 0)
    return sm_clean, tm_clean, qual_rec


def load_smap_l3e(
    cfg: AnalysisConfig, well_indices: np.ndarray
) -> dict[str, np.ndarray]:
    """Load SMAP L3E (9 km) AM and PM retrievals with exact timestamps and quality/surface masks."""
    with netCDF4.Dataset(cfg.data_dir / "smap_l3e_spl3smp_e_daily_wells.nc", "r") as ds:
        dates = _decode_time_days(ds, "time")
        out: dict[str, np.ndarray] = {"dates": dates}
        for pass_id in ("am", "pm"):
            for prefix in ("sm", "qual", "surf", "time"):
                ds.variables[f"{prefix}_{pass_id}"].set_auto_mask(False)
            sm = np.asarray(ds.variables[f"sm_{pass_id}"][well_indices, :], dtype=np.float32)
            tm = np.asarray(ds.variables[f"time_{pass_id}"][well_indices, :], dtype=np.float64)
            qual = np.asarray(ds.variables[f"qual_{pass_id}"][well_indices, :], dtype=np.uint16)
            surf = np.asarray(ds.variables[f"surf_{pass_id}"][well_indices, :], dtype=np.uint16)
            sm_c, tm_c, q_rec = _clean_smap_vals(sm, tm, qual, surf, cfg)
            out[f"sm_{pass_id}"] = sm_c
            out[f"time_{pass_id}"] = tm_c
            out[f"qual_rec_{pass_id}"] = q_rec
            valid_surf = (surf != cfg.smap_fill_uint16) & (surf != cfg.smap_out_of_swath_uint16)
            out[f"frozen_{pass_id}"] = valid_surf & (
                (surf & cfg.smap_frozen_snow_mask) != 0
            )
    return out


def load_smap_smos(
    cfg: AnalysisConfig, well_indices: np.ndarray, l3e_data: dict[str, np.ndarray] | None = None
) -> dict[str, np.ndarray]:
    """Load combined SMAP+SMOS (NSIDC-0800) retrievals masked for frozen/snow via L3E surface flags."""
    if l3e_data is None:
        l3e_data = load_smap_l3e(cfg, well_indices)
    l3e_dates = l3e_data["dates"]
    l3e_date_to_col = {d: i for i, d in enumerate(l3e_dates)}

    with netCDF4.Dataset(cfg.data_dir / "smap_smos_l3_nsidc0800_daily_wells.nc", "r") as ds:
        dates = _decode_time_days(ds, "time")
        l3e_cols = np.array([l3e_date_to_col.get(d, -1) for d in dates], dtype=np.int64)
        valid_col = l3e_cols >= 0

        # Build aligned frozen masks from L3E
        n_w = len(well_indices)
        n_t = len(dates)
        frozen_any = np.zeros((n_w, n_t), dtype=bool)
        if np.any(valid_col):
            f_am = l3e_data["frozen_am"][:, l3e_cols[valid_col]]
            f_pm = l3e_data["frozen_pm"][:, l3e_cols[valid_col]]
            frozen_any[:, valid_col] = f_am | f_pm

        out: dict[str, np.ndarray] = {"dates": dates}
        for sensor in ("smap", "smos"):
            for pass_id in ("am", "pm"):
                for prefix in ("sm", "qual", "time"):
                    ds.variables[f"{sensor}_{prefix}_{pass_id}"].set_auto_mask(False)
                sm = np.asarray(
                    ds.variables[f"{sensor}_sm_{pass_id}"][well_indices, :], dtype=np.float32
                )
                tm = np.asarray(
                    ds.variables[f"{sensor}_time_{pass_id}"][well_indices, :], dtype=np.float64
                )
                qual = np.asarray(
                    ds.variables[f"{sensor}_qual_{pass_id}"][well_indices, :], dtype=np.uint16
                )
                sm_c, tm_c, q_rec = _clean_smap_vals(sm, tm, qual, None, cfg)
                sm_c = np.where(~frozen_any, sm_c, np.float32(np.nan))
                tm_c = np.where(~frozen_any, tm_c, np.float64(np.nan))
                q_rec = q_rec & (~frozen_any)
                out[f"{sensor}_sm_{pass_id}"] = sm_c
                out[f"{sensor}_time_{pass_id}"] = tm_c
                out[f"{sensor}_qual_rec_{pass_id}"] = q_rec
    return out


def load_smap_l4_rootzone(
    cfg: AnalysisConfig, well_indices: np.ndarray
) -> dict[str, np.ndarray]:
    """Load 3-hourly SMAP L4 root-zone soil moisture with exact end-of-window J2000 seconds."""
    with netCDF4.Dataset(cfg.data_dir / "smap_l4_spl4smgp_3hourly_wells.nc", "r") as ds:
        tvar = ds.variables["time"]
        mins = np.asarray(tvar[:], dtype=np.int64)
        anchor = np.datetime64("2015-03-31T01:30:00", "s")
        center_dt = anchor + (mins * 60).astype("timedelta64[s]")
        # 3-hour window spans [center - 90m, center + 90m]; end timestamp prevents leakage
        end_dt = center_dt + np.timedelta64(90, "m")
        end_j2000 = (end_dt - _EPOCH_J2000_NOON).astype("timedelta64[s]").astype(np.float64)

        v = ds.variables["sm_rootzone"]
        v.set_auto_mask(False)
        sm = np.asarray(v[well_indices, :], dtype=np.float32)
        valid = np.isfinite(sm) & (sm >= 0.0) & (sm <= cfg.smap_l4_max_valid)
        sm = np.where(valid, sm, np.float32(np.nan))
    return {"end_j2000": end_j2000, "sm_rootzone": sm}
