"""Texas aquifer-base check against driller logs (lever 2). NO ET IS READ.

Points: TWDB Submitted Driller Reports (SDR, downloaded 2026-11-24), wells in the 49 Texas study counties.
Base pick (primary): depth of the TOP of the first lithology interval described as "red bed(s)" / "redbed" - the
drillers' term for the Triassic / Permian beds under the Ogallala. Sensitivity: also a TERMINAL "red clay" /
"red shale" interval (drillers often stop there; red clay also occurs inside the Ogallala, so not primary).
Pick elevation = GLO30 land surface at the well - depth (as D22). Compared with the two Texas base surfaces (R08):
TWDB HPAS v2 (the base) and USGS 11HGHPLN (the second surface): error = surface - pick.
Pick noise: half the variance of differences between picks < 500 m apart (the surfaces are smooth at that scale),
removed from the error variance to give the surface's own error SD.
Independence: USGS (1998) predates SDR (2001-); TWDB HPAS v2 (2025) may have used SDR logs, so wells drilled from
2024 on are reported separately.
No personal fields are kept (owner names and addresses are never read).
Writes pilot/results/complete_round_2026_11/replication/texas_high_plains/base_check/.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.base_check_tx
"""
import os
import re

import numpy as np

SDR = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-24/twdb_sdr/x/SDRDownload"
RDIR = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-23/twdb_hpas_gam/rasters"
FT = 0.3048
RED_BED = re.compile(r"red\s*-?\s*beds?\b|redbeds?\b")
RED_TERMINAL = re.compile(r"\bred\s*(?:clay|shale)\b|\bredclay\b")


def picks(county_names):
    """One row per SDR well in the counties: total depth and the red-bed pick depth (ft), primary and sensitivity."""
    import pandas as pd
    wd = pd.read_csv(f"{SDR}/WellData.txt", sep="|", dtype=str, quoting=3, on_bad_lines="skip",
                     encoding_errors="replace",
                     usecols=["WellReportTrackingNumber", "County", "CoordDDLat", "CoordDDLong", "DrillingStartDate"])
    wd = wd[wd.County.str.upper().isin(county_names)].copy()
    wd["lat"], wd["lon"] = pd.to_numeric(wd.CoordDDLat, errors="coerce"), pd.to_numeric(wd.CoordDDLong, errors="coerce")
    wd["year"] = pd.to_datetime(wd.DrillingStartDate, errors="coerce").dt.year
    wd = wd.dropna(subset=["lat", "lon"]).drop_duplicates("WellReportTrackingNumber")
    li = pd.read_csv(f"{SDR}/WellLithology.txt", sep="|", dtype=str, quoting=3, on_bad_lines="skip",
                     encoding_errors="replace")
    li = li[li.WellReportTrackingNumber.isin(set(wd.WellReportTrackingNumber))].copy()
    li["top"], li["bot"] = pd.to_numeric(li.TopDepth, errors="coerce"), pd.to_numeric(li.BottomDepth, errors="coerce")
    li = li.dropna(subset=["top", "bot"]).sort_values(["WellReportTrackingNumber", "top"])
    li["desc"] = li.LithologyDescription.fillna("").str.lower()
    li["red_bed"] = li.desc.str.contains(RED_BED)
    first = li[li.red_bed & (li.top > 0)].groupby("WellReportTrackingNumber").top.min().rename("pick_ft")
    g = li.groupby("WellReportTrackingNumber")
    total = g.bot.max().rename("total_depth_ft")
    lastrow = g.tail(1).set_index("WellReportTrackingNumber")
    term = lastrow[lastrow.desc.str.contains(RED_TERMINAL) & (lastrow.top > 0)].top.rename("pick_terminal_ft")
    out = wd.set_index("WellReportTrackingNumber")[["County", "lat", "lon", "year"]].join([total, first, term])
    out["pick_sens_ft"] = out.pick_ft.fillna(out.pick_terminal_ft)
    return out.reset_index(), len(wd)


def surface_error(e, x, y):
    """Robust SD of e (1.4826 MAD), pick-noise SD from pairs < 500 m apart, and the surface's own SD."""
    from scipy.spatial import cKDTree
    ok = np.isfinite(e)
    e, xy = e[ok], np.c_[x[ok], y[ok]]
    if not ok.any():
        return dict(n=0)
    rsd = 1.4826 * np.median(np.abs(e - np.median(e)))
    pr = cKDTree(xy).query_pairs(500.0, output_type="ndarray")
    noise = np.nan
    if len(pr) > 30:
        dd = e[pr[:, 0]] - e[pr[:, 1]]
        noise = 1.4826 * np.median(np.abs(dd - np.median(dd))) / np.sqrt(2)
    own = float(np.sqrt(max(rsd ** 2 - noise ** 2, 0))) if np.isfinite(noise) else np.nan
    return dict(n=int(ok.sum()), median_m=float(np.median(e)), robust_sd_m=float(rsd), pairs_500m=int(len(pr)),
                pick_noise_sd_m=float(noise), surface_sd_m=own)


def main():
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from ..common import io
    from ..core.errors import PipelineStop
    from .rep_cells import RES, counties_of
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/texas_high_plains/base_check"
    os.makedirs(out, exist_ok=True)
    cty = counties_of("texas_high_plains")

    # ══════ STEP B-1  picks ══════
    p, n_wells = picks(set(cty.name.str.upper()))
    g = gpd.GeoSeries(gpd.points_from_xy(p.lon, p.lat), crs=4269).to_crs(5070)
    p["x5070"], p["y5070"] = g.x.to_numpy(), g.y.to_numpy()
    p = p[g.within(cty.union_all()).to_numpy()].reset_index(drop=True)
    print(f"SDR wells in the counties: {n_wells}; inside the county polygons {len(p)}; with a red-bed pick "
          f"{int(p.pick_ft.notna().sum())}; with the sensitivity pick {int(p.pick_sens_ft.notna().sum())}", flush=True)

    # ══════ STEP B-2  elevations: land (GLO30), pick, the two surfaces ══════
    p["land_m"] = io.sample_raster("dem", p.x5070, p.y5070, "EPSG:5070")
    hd = io.sample_raster(f"{RDIR}/hd2020_og.tif", p.x5070, p.y5070, "EPSG:5070")
    sat = io.sample_raster(f"{RDIR}/sat2020_og.tif", p.x5070, p.y5070, "EPSG:5070")
    p["twdb_base_m"] = np.where(sat > 0, (hd - sat) * FT, np.nan)
    p["usgs_base_m"] = io.sample_raster("usgs_bottom", p.x5070, p.y5070, "EPSG:5070") * FT
    for k in ("", "_sens"):
        p[f"pick{k}_m"] = p.land_m - p[f"pick{k}_ft"] * FT
        p[f"err_twdb{k}_m"] = p.twdb_base_m - p[f"pick{k}_m"]
        p[f"err_usgs{k}_m"] = p.usgs_base_m - p[f"pick{k}_m"]

    # ══════ STEP B-3  error of each surface, all picks and wells drilled 2024 on ══════
    rows = []
    for rule, k in (("red bed (primary)", ""), ("red bed or terminal red clay/shale (sensitivity)", "_sens")):
        for sub, m in (("all picks", np.ones(len(p), bool)), ("wells drilled 2024 on", (p.year >= 2024).to_numpy())):
            for surf, lab in (("twdb", "TWDB HPAS v2 (base)"), ("usgs", "USGS 11HGHPLN (second)")):
                s = p[m]
                rows.append(dict(rule=rule, subset=sub, surface=lab,
                                 **surface_error(s[f"err_{surf}{k}_m"].to_numpy(), s.x5070.to_numpy(),
                                                 s.y5070.to_numpy())))
    res = pd.DataFrame(rows)
    used = pd.read_csv(f"{RES}/texas_high_plains/thickness/base_se_by_county.csv")
    used["county"] = used.county.astype(str)

    def rsd(e):
        e = e.dropna()
        return float(1.4826 * np.median(np.abs(e - np.median(e)))) if len(e) else np.nan
    by_cty = (p.dropna(subset=["err_twdb_m"]).groupby("County")
              .agg(picks=("err_twdb_m", "size"), twdb_median_m=("err_twdb_m", "median"),
                   twdb_robust_sd_m=("err_twdb_m", rsd), usgs_median_m=("err_usgs_m", "median"),
                   usgs_robust_sd_m=("err_usgs_m", rsd)).reset_index())
    names = cty.assign(County=cty.name.str.upper()).set_index("County").county.astype(str)
    by_cty["county"] = by_cty.County.str.upper().map(names)
    by_cty = by_cty.merge(used, on="county", how="left")

    # ══════ STEP B-4  write (no personal fields) ══════
    keep = ["WellReportTrackingNumber", "County", "lat", "lon", "year", "total_depth_ft", "pick_ft", "pick_sens_ft",
            "land_m", "pick_m", "twdb_base_m", "usgs_base_m", "err_twdb_m", "err_usgs_m"]
    p[keep].to_csv(f"{out}/picks.csv", index=False)
    res.to_csv(f"{out}/surface_error.csv", index=False)
    by_cty.to_csv(f"{out}/by_county.csv", index=False)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
    for a, surf, lab in ((ax[0], "twdb", "TWDB HPAS v2"), (ax[1], "usgs", "USGS 11HGHPLN")):
        s = p.dropna(subset=["pick_m", f"{surf}_base_m"])
        a.scatter(s.pick_m, s[f"{surf}_base_m"], s=2, alpha=0.2)
        lim = [np.nanpercentile(s.pick_m, 1), np.nanpercentile(s.pick_m, 99)]
        a.plot(lim, lim, "k-", lw=0.8)
        a.set_xlabel("driller red-bed pick (m elevation)")
        a.set_ylabel(f"{lab} base (m)")
        a.set_title(f"{lab}: median error {np.nanmedian(s[f'err_{surf}_m']):.1f} m (n={len(s)})", fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{out}/base_vs_picks.png", dpi=130)
    lines = ["# Texas base check against SDR driller logs (no ET read)", "", __doc__, "",
             res.round(2).to_string(index=False), "",
             f"Base SE used now (R08, by county): median {used.base_se_m.median():.1f} m.", "",
             "## By county (primary rule)", "", by_cty.round(1).to_string(index=False)]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:7]))


if __name__ == "__main__":
    main()
