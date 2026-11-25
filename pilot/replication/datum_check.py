"""Vertical datum and land-surface check of every well used for thickness (Kansas, Texas, Nebraska).

Why it matters: the water table is built as DEM land surface (GLO30, EGM2008 heights) minus measured depth to water,
at wells and at cells alike (D22; rep_thickness.usable). A well's reported elevation, and so its vertical datum,
never enters A. What can go wrong is (a) a well placed at the wrong spot, so the DEM is sampled at the wrong height,
and (b) an offset between the DEM's datum and the base surfaces'. (a) shows as a large DEM - reported difference;
(b) as a systematic median offset by datum. Both are summarised here by source and stated datum.

Kansas: Task 1.5's well table (KGS winter levels + USGS; reported land surface with ALTITUDE_DATUM).
Texas:  wells used in texas_high_plains/thickness; reported LandSurfaceElevation from TWDB WellMain (by state well
        number, or by USGS site number for USGS wells). TWDB states no vertical datum (feet above sea level).
Nebraska: wells used in sw_nebraska/thickness (and thickness_necsd when present); reported Surf_Elev from UNL-CSD
        Well_Info (by CSD_ID; USGS wells match where the CSD_ID is the USGS site number). No datum stated.
Difference = DEM - reported (m). Flag: |difference| > 10 m (likely a location or elevation error).
Writes pilot/results/complete_round_2026_11/replication/datum_check/{by_source.csv,coverage.csv,flagged_wells.csv,
README.md}.  Run: python -m pilot.replication.datum_check"""
import os

import numpy as np
import pandas as pd

FT = 0.3048
PILOT = os.path.join(os.path.dirname(__file__), "..")
RES = os.path.join(PILOT, "results", "complete_round_2026_11", "replication")
KS_WELLS = "H:/MSU_GWB/pilot_out/t1_5/e0d9dede/well_year.csv"
TX_MAIN = "H:/MSU_GWB/_state_gw_raw/TX/GWDBDownload/WellMain.txt"
NE_INFO = "H:/MSU_GWB/_state_gw_raw/NE/Well_Info.csv"


def summary(df, keys):
    g = df.groupby(keys, dropna=False).diff_m
    out = g.agg(wells="size", median_m="median").reset_index()
    out["robust_sd_m"] = g.apply(lambda s: 1.4826 * float(np.median(np.abs(s - s.median())))).to_numpy()
    out["share_abs_gt_5m"] = g.apply(lambda s: float((s.abs() > 5).mean())).to_numpy()
    out["share_abs_gt_10m"] = g.apply(lambda s: float((s.abs() > 10).mean())).to_numpy()
    return out


def kansas():
    w = pd.read_csv(KS_WELLS, usecols=["well_id", "source", "land_m", "reported_land_m", "datum", "use"],
                    low_memory=False)
    w = w[w.use.astype(str) == "True"].drop_duplicates("well_id")
    used = len(w)
    w = w[np.isfinite(w.reported_land_m) & np.isfinite(w.land_m)].copy()
    w["diff_m"] = w.land_m - w.reported_land_m
    w["datum"] = w.datum.fillna("not stated")
    w["method"] = ""
    return "Kansas (pilot wells, Check 2.4)", used, w


def _read_wellmain():
    with open(TX_MAIN, encoding="utf-8", errors="replace") as fh:
        head = fh.readline()
    sep = "|" if head.count("|") > head.count("\t") else "\t"
    return pd.read_csv(TX_MAIN, sep=sep, dtype=str, usecols=["StateWellNumber", "USGSSiteNumber", "LandSurfaceElevation",
                                                             "LandSurfaceElevationMethod"], encoding_errors="replace")


def texas():
    w = pd.read_csv(f"{RES}/texas_high_plains/thickness/well_year.csv", dtype={"well_id": str})
    w = w[w.use.astype(str) == "True"].drop_duplicates("well_id")[["well_id", "source", "land_m"]].copy()
    used = len(w)
    m = _read_wellmain()
    m["elev_m"] = pd.to_numeric(m.LandSurfaceElevation, errors="coerce") * FT
    by_swn = m.dropna(subset=["elev_m"]).drop_duplicates("StateWellNumber").set_index("StateWellNumber")
    by_usgs = m.dropna(subset=["elev_m", "USGSSiteNumber"]).drop_duplicates("USGSSiteNumber").set_index("USGSSiteNumber")
    key = w.well_id.str.split(":", n=1).str[1]
    tw = w.well_id.str.startswith("TWDB:")
    w["reported_land_m"] = np.where(tw, key.map(by_swn.elev_m), key.map(by_usgs.elev_m))
    w["method"] = np.where(tw, key.map(by_swn.LandSurfaceElevationMethod), key.map(by_usgs.LandSurfaceElevationMethod))
    w = w[np.isfinite(w.reported_land_m.astype(float)) & np.isfinite(w.land_m)].copy()
    w["diff_m"] = w.land_m - w.reported_land_m.astype(float)
    w["datum"] = "not stated (TWDB, ft above sea level)"
    return "Texas High Plains", used, w


def nebraska(folder):
    p = f"{RES}/sw_nebraska/{folder}/well_year.csv"
    if not os.path.exists(p):
        return None
    w = pd.read_csv(p, dtype={"well_id": str})
    w = w[w.use.astype(str) == "True"].drop_duplicates("well_id")[["well_id", "source", "land_m"]].copy()
    used = len(w)
    info = pd.read_csv(NE_INFO, dtype=str, usecols=["CSD_ID", "Surf_Elev", "Surf_Elev_Method"])
    info["elev_m"] = pd.to_numeric(info.Surf_Elev, errors="coerce") * FT
    info = info.dropna(subset=["elev_m"]).drop_duplicates("CSD_ID").set_index("CSD_ID")
    key = w.well_id.str.split(":", n=1).str[1]
    w["reported_land_m"] = key.map(info.elev_m)
    w["method"] = key.map(info.Surf_Elev_Method).fillna("")
    w = w[np.isfinite(w.reported_land_m.astype(float)) & np.isfinite(w.land_m)].copy()
    w["diff_m"] = w.land_m - w.reported_land_m.astype(float)
    w["datum"] = "not stated (UNL-CSD)"
    label = "SW Nebraska" + (" (with UNL-CSD wells)" if folder.endswith("necsd") else " (registered wells)")
    return label, used, w


def main():
    parts = [kansas(), texas(), nebraska("thickness"), nebraska("thickness_necsd")]
    parts = [p for p in parts if p is not None]
    by, cov, flag = [], [], []
    for label, used, w in parts:
        w = w.assign(region=label, source=w.well_id.str.split(":").str[0])
        by.append(summary(w, ["region", "source", "datum"]))
        cov.append(dict(region=label, wells_used=used, with_reported_elevation=len(w),
                        share=len(w) / used if used else np.nan, median_m=float(w.diff_m.median()),
                        robust_sd_m=float(1.4826 * np.median(np.abs(w.diff_m - w.diff_m.median()))),
                        flagged_gt_10m=int((w.diff_m.abs() > 10).sum())))
        flag.append(w[w.diff_m.abs() > 10][["region", "well_id", "source", "datum", "method", "land_m",
                                            "reported_land_m", "diff_m"]])
    by, cov, flag = pd.concat(by, ignore_index=True), pd.DataFrame(cov), pd.concat(flag, ignore_index=True)
    meth = []
    for label, used, w in parts:
        if (w.method.astype(str) != "").any():
            mm = summary(w.assign(region=label, method=w.method.fillna("").replace("", "not given")),
                         ["region", "method"])
            meth.append(mm[mm.wells >= 20])
    meth = pd.concat(meth, ignore_index=True) if meth else pd.DataFrame()
    out = f"{RES}/datum_check"
    os.makedirs(out, exist_ok=True)
    by.to_csv(f"{out}/by_source.csv", index=False)
    cov.to_csv(f"{out}/coverage.csv", index=False)
    flag.to_csv(f"{out}/flagged_wells.csv", index=False)
    if len(meth):
        meth.to_csv(f"{out}/by_elevation_method.csv", index=False)
    lines = ["# Vertical datum and land-surface check of the wells used for thickness", "", __doc__, "",
             "## Coverage (wells used for thickness; DEM - reported land surface, m)", "",
             cov.round(3).to_string(index=False), "", "## By region, source and stated datum", "",
             by.round(3).to_string(index=False), "", "## By elevation method (>= 20 wells)", "",
             meth.round(3).to_string(index=False) if len(meth) else "(none)", "",
             f"Flagged wells (|DEM - reported| > 10 m): {len(flag)}; listed in flagged_wells.csv."]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
