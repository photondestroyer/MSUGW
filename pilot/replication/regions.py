"""Replication regions: what the Colab exports fetch and where the processing reads them. One source of truth for
Colab notebooks/make_openet_rep_nb.py, make_smap_rep_nb.py and pilot/replication/check_inputs.py.

The values below were derived (derive(), 2026-11-19) from the frozen study-county layer (counties task, `region`
column; REP_REGIONS of config) and the OpenET v2.1 tile frames of the whole-aquifer export:
  tiles  the OpenET 30 m tiles whose frame overlaps the region's counties by more than 1 km2. Tiles already
         exported for Kansas (OPENET_v2_1_monthly_30m_tiles_KS_pilot holds every aquifer pixel of its tiles,
         2016-2024) are read from there and not fetched again.
  box    counties + 150 km (reference-footprint radius, D13 fallback) + 18 km (half a 36 km footprint), in
         EPSG:5070, as lon/lat bounds rounded outward to 0.01 deg. The same rule reproduces the Kansas SMAP box
         (-104.04, 35.49, -95.22, 41.50) to 0.01 deg.
Self-check:  python -m pilot.replication.regions   (re-derives and compares; needs the frozen outputs and G:)
"""
YEARS = list(range(2016, 2025))
MONTHS = [5, 6, 7, 8, 9]          # May-September: every planned test uses these months
KS_OPENET = "OPENET_v2_1_monthly_30m_tiles_KS_pilot"

REGIONS = {
    "texas_high_plains": dict(
        label="Texas High Plains", short="TX", counties=49,
        openet_folder="OPENET_v2_1_monthly_30m_tiles_TX_rep",
        new_tiles=["z13e04n22", "z13e04n23", "z13e04n24", "z13e04n25", "z13e04n26", "z13e05n22", "z13e05n23",
                   "z13e05n24", "z13e05n25", "z13e05n26", "z14e01n22", "z14e01n23", "z14e01n24", "z14e01n25",
                   "z14e02n24", "z14e02n25"],
        shared_tiles=["z14e01n26", "z14e02n26"],
        box=(-105.12, 30.13, -98.10, 38.00)),
    "sw_nebraska": dict(
        label="SW Nebraska", short="NE", counties=13,
        openet_folder="OPENET_v2_1_monthly_30m_tiles_NE_rep",
        new_tiles=["z13e04n28", "z13e04n29", "z14e01n29", "z14e02n29", "z14e02n30", "z14e03n29",
                   "z14e03n30"],
        shared_tiles=["z14e01n28", "z14e02n28"],
        box=(-104.08, 38.50, -97.17, 43.25)),
}
# One SMAP run for both regions: each daily granule is global, so run time follows the days, not the box.
SMAP_BOX = (min(r["box"][0] for r in REGIONS.values()), min(r["box"][1] for r in REGIONS.values()),
            max(r["box"][2] for r in REGIONS.values()), max(r["box"][3] for r in REGIONS.values()))
SMAP_FOLDER = "SMAP_L3E_TX_NE_rep"
SMAP_PREFIX = "SPL3SMP_E_TX_NE_rep_"
KS_BOX = (-104.04, 35.49, -95.22, 41.50)        # the Kansas SMAP box, for the self-check


def derive(counties_gpkg, frames_json, buffer_m=168000.0, min_km2=1.0):
    """Region -> (tiles overlapping its counties, lon/lat box of counties + buffer). 'kansas' uses the study
    counties. Returns {region: dict(tiles=[(tile, km2)], box=(lon0, lat0, lon1, lat1))}."""
    import json
    import os
    import geopandas as gpd
    import numpy as np
    import shapely
    g = gpd.read_file(counties_gpkg).to_crs(5070)
    frames = json.load(open(frames_json))["frames"]
    # coverage.json beside frames.json: OpenET has no images for some frames (z13e05n28 lies east of the zone-13
    # edge and is served by zone-14 tiles), so those are left out
    cov = json.load(open(os.path.join(os.path.dirname(frames_json), "coverage.json")))
    cov = cov.get("tiles", cov)
    frames = {k: f for k, f in frames.items() if cov.get(k, {}).get("has_data", True)}
    out = {}
    for reg in ("kansas", *REGIONS):
        sel = g[(g.region == reg) & (g.study.astype(bool) if reg == "kansas" else True)]
        u = sel.union_all()
        b = gpd.GeoSeries([u.buffer(buffer_m)], crs=5070).to_crs(4326).total_bounds
        box = (np.floor(b[0] * 100) / 100, np.floor(b[1] * 100) / 100, np.ceil(b[2] * 100) / 100,
               np.ceil(b[3] * 100) / 100)
        tiles = []
        for k, f in frames.items():
            if not f:
                continue
            t = shapely.box(f["x0"], f["y0"] - 30 * f["h"], f["x0"] + 30 * f["w"], f["y0"])
            km2 = t.intersection(gpd.GeoSeries([u], crs=5070).to_crs(f["crs"]).iloc[0]).area / 1e6
            if km2 > min_km2:
                tiles.append((k, round(km2)))
        out[reg] = dict(tiles=sorted(tiles), box=tuple(float(v) for v in box), counties=len(sel))
    return out


if __name__ == "__main__":
    import glob
    d = derive(glob.glob("H:/MSU_GWB/pilot_out/_main/counties/*/counties.gpkg")[0],
               "G:/My Drive/MSUGWB/OPENET_v2_1_monthly_30m_tiles/frames.json")
    assert all(abs(a - b) <= 0.0101 for a, b in zip(d["kansas"]["box"], KS_BOX)), d["kansas"]["box"]
    for reg, r in REGIONS.items():
        tiles = sorted(t for t, _ in d[reg]["tiles"])
        assert tiles == sorted(r["new_tiles"] + r["shared_tiles"]), (reg, tiles)
        assert d[reg]["box"] == r["box"] and d[reg]["counties"] == r["counties"], (reg, d[reg])
    print("regions.py matches the derivation:", {k: (v["counties"], len(v["tiles"]), v["box"]) for k, v in d.items()})
