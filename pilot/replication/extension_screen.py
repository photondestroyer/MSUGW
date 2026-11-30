"""Whole-High-Plains extension, steps 4.1-4.2 of the Nov27 plan: coverage map (Figure 1) and screening of every
aquifer county against the document's requirements BEFORE any of its ET-thickness results is examined. No ET read.
EXPLORATORY (analysis_plan.md section 10, row of 2026-11-30).

Per county overlapping the High Plains aquifer (Census 2023 counties x hp_bound2010 aquifer polygon, EPSG:5070):
  et_status     OpenET v2.1 2016-2024 tiles on disk / in the extension export (19 tiles, notebook ready) / none,
                by the share of the county's aquifer area inside the tiles (>= 50%)
  wells         wells of the merged well file with >= 2 depth readings in 2016-2024 (validation of thickness);
                Kansas: USGS only in that file (KGS levels not yet added)
  irrigated area by thickness: 1 km grid of gde_buffer (LANID irrigated share, any of 2005-2020 every third year)
                x Haacker 2015 saturated thickness (gde_thickness thk.npz): km2 below 30 m, 30-50 m, above 50 m
  source_info   state-level status of groundwater/surface-water irrigation records
Proposed screen (NOT decided; for the analyst): ET on disk or in the export, >= 10 wells, >= 10 km2 irrigated below
30 m and >= 10 km2 above 50 m, irrigation-source records available or obtainable.
Writes pilot/results/nov27_plan/extension/{screen.csv, README.md} and figures/fig1_coverage.png.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.extension_screen
"""
import json
import os

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "nov27_plan")
OUT = f"{ROOT}/extension"
EXT_TILES = ["z13e02n30", "z13e03n23", "z13e03n24", "z13e03n25", "z13e03n26", "z13e03n28", "z13e03n29", "z13e03n30",
             "z13e03n31", "z13e04n30", "z13e04n31", "z14e01n30", "z14e01n31", "z14e02n31", "z14e03n25", "z14e03n31",
             "z14e04n28", "z14e04n29", "z14e04n30"]        # Colab notebooks/make_openet_rep_nb.py, HP_EXT_TILES
DISK = ["OPENET_v2_1_monthly_30m_tiles_KS_pilot", "OPENET_v2_1_monthly_30m_tiles_NE_rep",
        "OPENET_v2_1_monthly_30m_tiles_TX_rep"]
SOURCE = {"20": "Kansas: WIMAS source of supply (on disk)", "31": "Nebraska: DNR / NRD records (to download)",
          "08": "Colorado: CDSS irrigated parcels with supply source (to download)",
          "48": "Texas: few surface-water systems; TCEQ rights (to download)",
          "40": "Oklahoma: OWRB permits (to download)", "35": "New Mexico: OSE records (to download)",
          "56": "Wyoming: SEO permits (to download)", "46": "South Dakota: DANR permits (to download)"}
PROPOSED = dict(min_wells=10, min_thin_km2=10, min_thick_km2=10)


def tile_union(tiles, frames):
    import geopandas as gpd
    from shapely.geometry import box
    gs = [gpd.GeoSeries([box(F["x0"], F["y0"] - 30 * F["h"], F["x0"] + 30 * F["w"], F["y0"])], crs=F["crs"])
          .to_crs(5070).iloc[0] for t, F in frames.items() if t in tiles]
    return gpd.GeoSeries(gs, crs=5070).union_all()


def main():
    import glob
    import geopandas as gpd
    import netCDF4 as nc
    import pandas as pd
    from .. import config as C
    from ..common import io
    from ..core.errors import PipelineStop
    from . import gde_buffer as GB
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)
    hp = gpd.read_file(os.path.join(C.MERGED, "..", "HPA_polygon", "hp_bound2010.shp"))
    hp = hp[hp.AQUIFER == "High Plains aquifer"].to_crs(5070).union_all()
    co = gpd.read_file("zip://H:/MSU_GWB/drive_local/MSUGWB/P1_rain_only/_shared/counties/cb_2023_us_county_500k.zip")
    co = co.to_crs(5070)
    co = co[co.intersects(hp)].copy()
    co["aq"] = co.geometry.intersection(hp)
    co["aquifer_km2"] = co.aq.area / 1e6
    co = co[co.aquifer_km2 >= 1].reset_index(drop=True)
    # ET coverage
    frames = io.tile_frames("cdl")
    root = os.environ.get("PILOT_LOCAL_DRIVE", "H:/MSU_GWB/drive_local/MSUGWB")
    disk = {f.replace("\\", "/").split("/")[-2] for d in DISK for f in glob.glob(f"{root}/{d}/*/*/*.nc")}
    ud, ue = tile_union(disk, frames), tile_union(EXT_TILES, frames)
    sd = co.aq.intersection(ud).area / co.aq.area
    se = co.aq.intersection(ud.union(ue)).area / co.aq.area
    co["et_status"] = np.where(sd >= 0.5, "on disk", np.where(se >= 0.5, "export ready", "none"))
    # study counties
    st = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/counties/*/counties.gpkg"))[-1])
    st = st[((st.region == "kansas") & st.study.astype(bool)) | (st.region != "kansas")]
    co["study"] = co.GEOID.map(dict(zip(st.county.astype(str), st.region))).fillna("")
    # wells with >= 2 readings 2016-2024
    w = nc.Dataset(io.path("wells_ts"))
    stn, yr = np.asarray(w["station_index"][:]), np.asarray(w["year"][:])
    dtw = np.ma.filled(w["depth_to_water"][:].astype(float), np.nan)
    dup = np.asarray(w["duplicate_of_other_source"][:])
    lat, lon = np.ma.filled(w["lat"][:], np.nan), np.ma.filled(w["lon"][:], np.nan)
    w.close()
    ok = np.isfinite(dtw) & (dup == 0) & (yr >= 2016) & (yr <= 2024)
    n = pd.Series(stn[ok]).value_counts()
    s = n[n >= 2].index.to_numpy()
    wp = gpd.GeoDataFrame(geometry=gpd.points_from_xy(lon[s], lat[s]), crs=4326).to_crs(5070)
    co["wells"] = co.index.map(gpd.sjoin(wp, co[["geometry"]], predicate="within").index_right.value_counts()) \
        .fillna(0).astype(int)
    # irrigated km2 by thickness (1 km grid)
    s0 = np.load(f"{GB.paths()['cache']}/static.npz")
    thk = np.load(f"{C.LOCAL_OUT}/_main/replication/gde_thickness/thk.npz")["thk_m"]
    lo, la = np.meshgrid(s0["lon"], s0["lat"])
    dx = float(abs(s0["lon"][1] - s0["lon"][0])) * 111.32 * np.cos(np.radians(la))
    area = dx * float(abs(s0["lat"][1] - s0["lat"][0])) * 110.57
    irr = np.nan_to_num(s0["irrig"]) * area
    m = (irr > 0) & np.isfinite(thk)
    px = gpd.GeoDataFrame(dict(irr=irr[m], thk=thk[m]), geometry=gpd.points_from_xy(lo[m], la[m]), crs=4326).to_crs(5070)
    px = gpd.sjoin(px, co[["geometry"]], predicate="within")
    for name, sel in (("irr_below30_km2", px.thk < 30), ("irr_30_50_km2", (px.thk >= 30) & (px.thk <= 50)),
                      ("irr_above50_km2", px.thk > 50)):
        co[name] = co.index.map(px[sel].groupby("index_right").irr.sum()).fillna(0.0)
    co["source_info"] = co.STATEFP.map(SOURCE).fillna("unknown")
    co["proposed_screen"] = ((co.et_status != "none") & (co.wells >= PROPOSED["min_wells"])
                             & (co.irr_below30_km2 >= PROPOSED["min_thin_km2"])
                             & (co.irr_above50_km2 >= PROPOSED["min_thick_km2"]))
    cols = ["GEOID", "STATEFP", "NAME", "study", "aquifer_km2", "et_status", "wells", "irr_below30_km2",
            "irr_30_50_km2", "irr_above50_km2", "source_info", "proposed_screen"]
    co[cols].to_csv(f"{OUT}/screen.csv", index=False)
    figure(co, hp, s0, thk)
    t = co[co.study == ""]
    summ = t.groupby(["STATEFP", "et_status"]).agg(counties=("GEOID", "size"), aquifer_km2=("aquifer_km2", "sum"),
                                                   pass_proposed=("proposed_screen", "sum")).reset_index()
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("# Extension screening (steps 4.1-4.2; no ET read)\n\n" + __doc__ + "\n\nProposed thresholds: "
                 + json.dumps(PROPOSED) + "\n\n## Non-study counties by state and ET status\n\n```\n"
                 + summ.round(0).to_string(index=False) + "\n```\n\nStudy counties: "
                 + str(int((co.study != "").sum())) + "; aquifer counties in total: " + str(len(co)) + "\n")
    print(summ.round(0).to_string(index=False))


def figure(co, hp, s0, thk):
    import geopandas as gpd
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from report_builders.report_figures import BLUE, GREY, INK2, fig, save
    f, axs = fig("Figure 1. High Plains aquifer: thickness, study coverage and extension status",
                 "Left: saturated thickness 2015 (Haacker et al., 1 km), study counties outlined. Right: county "
                 "status; no ET-thickness result of a new county examined", ncols=2)
    hp4 = gpd.GeoSeries([hp], crs=5070).to_crs(4326)
    ext = [s0["lon"].min(), s0["lon"].max(), s0["lat"].min(), s0["lat"].max()]
    im = axs[0].imshow(np.clip(thk, 0, 150), extent=ext, cmap="Blues", origin="upper")
    plt.colorbar(im, ax=axs[0], shrink=0.7, label="thickness (m), clipped at 150")
    co4 = co.to_crs(4326)
    co4[co4.study != ""].boundary.plot(ax=axs[0], color="#e4572e", lw=0.8)
    cat = np.select([co4.study != "", co4.proposed_screen & (co4.et_status == "on disk"),
                     co4.proposed_screen & (co4.et_status == "export ready"), co4.et_status != "none"],
                    ["study", "candidate, ET on disk", "candidate, ET after export", "ET but fails proposed screen"],
                    "no ET export")
    colors = {"study": "#e4572e", "candidate, ET on disk": BLUE, "candidate, ET after export": "#8fbbe8",
              "ET but fails proposed screen": "#bdbdbd", "no ET export": "#ececec"}
    co4.assign(c=[colors[x] for x in cat]).plot(ax=axs[1], color=[colors[x] for x in cat], edgecolor="white", lw=0.3)
    for ax in axs:
        hp4.boundary.plot(ax=ax, color=INK2, lw=0.8)
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[2], ext[3])
        ax.set_aspect(1.25)
        ax.set_xticks([])
        ax.set_yticks([])
    axs[1].legend(handles=[Patch(color=v, label=k) for k, v in colors.items()], loc="center left",
                  bbox_to_anchor=(1.0, 0.5), fontsize=9, frameon=False)
    save(f, f"{os.path.abspath(ROOT)}/figures/fig1_coverage.png", "Counties: Census 2023. Aquifer: USGS hp_bound2010. "
         "Irrigation: LANID. Proposed screen not decided (see extension/README.md). Gray border: aquifer boundary.")


if __name__ == "__main__":
    main()
