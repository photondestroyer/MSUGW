"""Replication cells for Texas High Plains and SW Nebraska (analysis_plan.md sections 2 and 9 step 2). NO ET IS READ.

Same rules as Kansas Task 0.2 (t0_2_cells.py, D03-D09), with each region's inputs (Next stpes.docx table):
  Nebraska  BLM CadNSDI PLSS sections (downloaded_2026-11-23/ne_plss), quartered as Kansas (D03).
  Texas     RRC original land-survey polygons (downloaded_2026-11-23/tx_survey). A polygon that is a regular one-mile
            square (is_square_section) is quartered as a PLSS section; everywhere else in the study counties the
            cells are an 805 m EPSG:5070 grid (half a mile: a quarter-section's side), clipped to the counties and
            to the regular sections. Every cell keeps `source` (section / grid), so the split is recorded.
Attributes and labels as Kansas: root-zone storage (gSSURGO), LANID and AIM-HPA shares 2011-2020, CDL 2011-2015,
cohort / rainfed / crop class / rainfed matching (definitions.py), USGS bottom, Haacker base, land surface.
Kansas-only inputs are left out: KGS sections and extent classes, GMDs (pumping limits come later, per region).
D09 surface-water flag (1.6 km, R05): Texas from TCEQ irrigation diversion points; Nebraska from NHD canal/ditch
flowlines densified every 100 m (sw_points). Without a source on disk, sw_km is NaN and the summary says so.
Texas cohort without the corn test (CORN_RULE; analysis_plan.md section 10).
Writes  H:/MSU_GWB/pilot_out/_main/replication/<region>/cells.{gpkg,parquet}  and the summaries to
        pilot/results/complete_round_2026_11/replication/<region>/.
Run:    PILOT_RUN_MODE=main python -m pilot.replication.rep_cells sw_nebraska|texas_high_plains
"""
import os
import sys

import numpy as np

REP_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decisions_rep.yaml")   # R entries; Kansas log untouched


def _r(did):
    from .. import decisions as D
    return D.value(did, REP_LOG)


GRID_M = float(_r("R03")["grid_m"])
CORN_RULE = _r("R04")["corn_test"]                # Texas cohort without the corn test (R04)
CORN_RULE.setdefault("colorado_ext", True)        # extension: the frozen rule (Kansas, Nebraska)
CORN_RULE.setdefault("oklahoma_ext", True)
CORN_RULE.setdefault("nebraska_ext", True)
DL = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-23"
RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "complete_round_2026_11", "replication")


class _Log:
    """The bits of a pipeline ctx that t0_2's helpers use."""
    def __init__(self):
        import logging
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
        self.log = logging.getLogger("rep_cells")

    @staticmethod
    def check_budget():
        return None


def is_square_section(geom):
    """True when a survey polygon (EPSG:5070) is a regular one-mile square section, to be quartered like PLSS.
    A one-mile section is 259 ha; D03 keeps quarters of 55-75 ha, i.e. sections of 220-300 ha."""
    r = _r("R03")
    ha = geom.area / 1e4
    # fill = area / best-fit rotated rectangle: ~1 for a clean rectangle; a MultiPolygon's parts lower it
    return (r["quarter_min_ha"] <= ha <= r["quarter_max_ha"]
            and geom.area / geom.minimum_rotated_rectangle.area >= r["quarter_min_fill"])


def sw_points(region):
    """D09 surface-water points of diversion with irrigation use, EPSG:5070 (n, 2); None when the region has no
    source yet. Texas: TCEQ water-right points (WaterRightsViewer layer 3) of a diversion type (not reservoirs,
    discharge or release points, not wells) whose right lists agriculture among its uses in the TCEQ Water Use
    table (layer 13, 2009-2024): the counterpart of WIMAS 'S' points with AF_USED_IRR or ACRES > 0."""
    import glob
    import json
    import geopandas as gpd
    import pandas as pd
    if region in ("sw_nebraska", "nebraska_ext"):     # R05: surface-water-right land tracts, irrigation rights
        fs = sorted(glob.glob("H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-24/ne_sw_tracts/tracts_*.geojson"
                              if region == "sw_nebraska" else "H:/MSU_GWB/datasets/merged_datasets/"
                              "extension_downloads_2026-11-30/raw/ne/sw_tracts_*.geojson"))   # statewide, Colab
        if not fs:
            return None
        t = pd.concat([gpd.read_file(f) for f in fs], ignore_index=True)
        t = gpd.GeoDataFrame(t, crs=4326).to_crs(5070)
        t = t[t.PurposeOfUse.eq("Irrigation") & t.geometry.notna() & ~t.geometry.is_empty]
        t["geometry"] = t.geometry.make_valid()
        return dict(active=t[t.RightStatus.isin(["Active", "Pending"])][["geometry"]], any=t[["geometry"]])
    EXT = "H:/MSU_GWB/datasets/merged_datasets/extension_downloads_2026-11-30"
    if region == "colorado_ext":    # CDSS parcels supplied by surface water (alone or with wells); baseline 2015
        p = gpd.read_file(f"{EXT}/compiled/irrigation_source_CO_OK.gpkg", layer="co_irrigated_parcels")
        p = p[p.supply.isin(["surface water only", "both"])]
        return dict(active=p[p.CAL_YEAR == 2015][["geometry"]], any=p[["geometry"]])
    if region == "oklahoma_ext":    # OWRB surface-water areas of use (irrigation); active = STATUS active
        a = gpd.read_file(f"{EXT}/raw/ok_sw_areas_of_use.geojson").to_crs(5070)
        a = a[a.PRIMARY_PURPOSE.astype(str).str.contains("rrig", case=False)]
        return dict(active=a[a.STATUS.astype(str).str.contains("activ", case=False)][["geometry"]], any=a[["geometry"]])
    if region != "texas_high_plains":
        return None
    P = f"{DL}/tx_tceq"
    p = pd.concat([gpd.read_file(f) for f in sorted(glob.glob(f"{P}/points_*.geojson"))], ignore_index=True)
    agri = {a["attributes"]["WR_ID"] for f in sorted(glob.glob(f"{P}/use_*.json")) for a in json.load(open(f))["features"]}
    keep = p.TYPE.str.contains("Diversion", case=False) & ~p.TYPE.str.contains("Well") & p.WR_ID.isin(agri)
    g = gpd.GeoSeries(p[keep].geometry, crs=4326).to_crs(5070)
    return np.c_[g.x, g.y]


def counties_of(region):
    import glob
    import geopandas as gpd
    from .. import config as C
    from . import regions as RG
    if region in RG.EXT_REGIONS:                    # extension counties: Census 2023, by GEOID (screen.csv)
        g = gpd.read_file(f"zip://{C.LOCAL_DRIVE}/P1_rain_only/_shared/counties/cb_2023_us_county_500k.zip")
        g = g[g.GEOID.isin(RG.EXT_REGIONS[region]["geoids"])].to_crs(5070)
        return g.rename(columns={"GEOID": "county", "NAME": "name"})[["county", "name", "geometry"]].reset_index(drop=True)
    g = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/counties/*/counties.gpkg"))[-1]).to_crs(5070)
    return g[g.region == region][["county", "name", "geometry"]].reset_index(drop=True)


def _in_counties(gdf, counties):
    """Rows of gdf whose centroid lies in a study county, with that county."""
    import geopandas as gpd
    cen = gpd.GeoDataFrame(dict(i=np.arange(len(gdf))), geometry=gdf.geometry.centroid.values, crs=5070)
    j = gpd.sjoin(cen, counties[["county", "geometry"]], predicate="within", how="inner").drop_duplicates("i")
    out = gdf.iloc[j["i"].to_numpy()].copy()
    out["county"] = j["county"].to_numpy()
    return out.reset_index(drop=True)


def nebraska_cells(counties):
    import glob
    import geopandas as gpd
    import pandas as pd
    from .. import definitions as DEF
    sec = pd.concat([gpd.read_file(f) for f in sorted(glob.glob(f"{DL}/ne_plss/*.geojson"))], ignore_index=True)
    sec = gpd.GeoDataFrame(sec.drop_duplicates("FRSTDIVID"), crs=4326).to_crs(5070)
    sec = _in_counties(sec[sec.geometry.notna() & ~sec.geometry.is_empty], counties)
    cells = DEF.build_cells(sec[["FRSTDIVID", "geometry"]])
    cells["county"] = cells.section_id.map(dict(zip(sec.FRSTDIVID.astype(str), sec.county)))
    cells["source"] = "section"
    return cells, len(sec)


def texas_cells(counties):
    import glob
    import geopandas as gpd
    import pandas as pd
    import shapely
    from .. import definitions as DEF
    sv = pd.concat([gpd.read_file(f) for f in sorted(glob.glob(f"{DL}/tx_survey/*.geojson"))], ignore_index=True)
    sv = gpd.GeoDataFrame(sv, crs=4326).to_crs(5070)
    sv = sv[sv.geometry.notna() & ~sv.geometry.is_empty]
    sv["geometry"] = sv.geometry.make_valid()
    sv = _in_counties(sv.drop_duplicates(":id"), counties)
    sq = np.array([is_square_section(g) for g in sv.geometry])
    reg = sv[sq].copy()
    reg["FRSTDIVID"] = "TX" + reg[":id"].str.replace(r"[^0-9A-Za-z]", "", regex=True)
    cells = DEF.build_cells(reg[["FRSTDIVID", "geometry"]])
    cells["county"] = cells.section_id.map(dict(zip(reg.FRSTDIVID, reg.county)))
    cells["source"] = "section"
    grid = grid_cells(counties, "TXG", minus=reg)                # 805 m grid over the rest of the study counties
    cells = pd.concat([cells[GRID_COLS], grid], ignore_index=True)
    assert cells.cell_id.is_unique
    return gpd.GeoDataFrame(cells, crs=5070), int(sq.sum()), len(sv)


GRID_COLS = ["cell_id", "section_id", "quarter", "county", "source", "area_ha", "regular", "geometry"]


def grid_cells(counties, prefix, minus=None):
    """805 m EPSG:5070 grid (R03) clipped to the counties, less the `minus` polygons; cell_id prefix+ix_iy_county."""
    import geopandas as gpd
    import shapely
    from .. import definitions as DEF
    x0, y0, x1, y1 = counties.total_bounds
    xs = np.arange(np.floor(x0 / GRID_M) * GRID_M, x1, GRID_M)
    ys = np.arange(np.floor(y0 / GRID_M) * GRID_M, y1, GRID_M)
    X, Y = np.meshgrid(xs, ys)
    grid = gpd.GeoDataFrame(dict(ix=np.rint(X / GRID_M).astype(int).ravel(), iy=np.rint(Y / GRID_M).astype(int).ravel()),
                            geometry=shapely.box(X.ravel(), Y.ravel(), X.ravel() + GRID_M, Y.ravel() + GRID_M),
                            crs=5070)
    grid = gpd.overlay(grid, counties[["county", "geometry"]], how="intersection", keep_geom_type=True)
    if minus is not None:
        grid = gpd.overlay(grid, minus[["geometry"]], how="difference", keep_geom_type=True)
    grid = grid[grid.geometry.area > 1.0].reset_index(drop=True)
    grid["cell_id"] = prefix + grid.ix.astype(str) + "_" + grid.iy.astype(str) + "_" + grid.county.astype(str)
    grid["section_id"], grid["quarter"], grid["source"] = "", "", "grid"
    grid["area_ha"] = grid.geometry.area / 1e4
    grid["regular"] = DEF.cell_regular(grid.area_ha.to_numpy())
    return grid[GRID_COLS]


def attributes_and_labels(ctx, cells, tiles, corn_rule=True, sw=None):
    """Task 0.2 steps 2-6 on any region's cells (t0_2_cells.run, without the Kansas-only inputs)."""
    import geopandas as gpd
    import rasterio
    from .. import config as C
    from .. import definitions as DEF
    from ..common import io, grids, cells as CL, zonal, stats
    from ..phase0 import t0_2_cells as T02
    cen = cells.geometry.centroid
    cells["x5070"], cells["y5070"] = cen.x.to_numpy(), cen.y.to_numpy()
    ll = gpd.GeoSeries(cen, crs=5070).to_crs(4326)
    cells["lon"], cells["lat"] = ll.x.to_numpy(), ll.y.to_numpy()
    ea = gpd.GeoSeries(cen, crs=5070).to_crs(6933)
    cells["r9"], cells["c9"] = grids.ease_index(ea.x, ea.y, C.EASE_M09)
    cells["r36"], cells["c36"] = grids.ease_index(ea.x, ea.y, C.EASE_M36)
    cells["fp"] = grids.fp_id(cells.r36, cells.c36)
    pts = gpd.GeoDataFrame(dict(i=np.arange(len(cells))), geometry=cen.values, crs=5070)
    cells["in_aquifer"] = pts.within(io.vector("aquifer_shp").to_crs(5070).union_all()).to_numpy()
    ctx.log.info("cells %d; regular %.1f%%; in aquifer %.1f%%", len(cells), 100 * cells.regular.mean(),
                 100 * cells.in_aquifer.mean())

    # static: root-zone storage, surface water (D09 pending), base surfaces, land
    gs = io.gssurgo()
    var = gs["rootznaws"]
    acc = zonal.Accumulator(len(cells), ["rz"])
    for r0, r1, c0, c1, ids in CL.strips(cells, io.gssurgo_transform(gs), var.shape, strip_rows=2048):
        acc.add("rz", ids, np.ma.filled(var[r0:r1, c0:c1].astype("float64"), np.nan))
    cells["rzws_mm"], cells["rzws_px"] = acc.mean("rz"), acc.cnt["rz"]
    gs.close()
    if sw is None:                                      # shortcut: D09 source pending (Nebraska), see docstring
        cells["sw_km"], cells["surface_water"] = np.nan, False
    elif isinstance(sw, dict):                          # Nebraska: the cell overlaps an irrigation-right tract
        cells["sw_km"] = np.nan
        for key, col in (("active", "surface_water"), ("any", "surface_water_any_status")):
            hit = gpd.sjoin(cells[["geometry"]].reset_index(), sw[key], how="inner", predicate="intersects")
            cells[col] = cells.index.isin(hit["index"].unique())
    else:
        cells["sw_km"] = stats.nearest_km(np.c_[cells.x5070, cells.y5070], sw)
        cells["surface_water"] = DEF.served_by_surface_water(cells["sw_km"].to_numpy())
    cells["usgs_bottom_ft"] = io.sample_raster("usgs_bottom", cells.x5070, cells.y5070, "EPSG:5070")
    cells["haacker_base_m"] = io.sample_raster(f"{io.path('haacker_dir')}/AqBase_m.tif", cells.x5070, cells.y5070,
                                               "EPSG:5070")
    cells["land_m"] = io.sample_raster("dem", cells.x5070, cells.y5070, "EPSG:5070")

    # irrigation shares, both maps (D06)
    primary, check = DEF.map_roles()
    AIM_YEARS, LANID_YEARS = T02._map_years(C, T02.AIM_LAST_YEAR), T02._map_years(C, T02.LANID_LAST_YEAR)
    with rasterio.open(io.aim_path(AIM_YEARS[0])) as r_:
        aim_tr, aim_shape = r_.transform, r_.shape
    aim_src = {y: rasterio.open(io.aim_path(y)) for y in AIM_YEARS}

    def aim_window(name, r0, r1, c0, c1):
        a = aim_src[int(name[1:])].read(1, window=((r0, r1), (c0, c1)))
        return a == io.AIM_IRRIGATED, (a == io.AIM_IRRIGATED) | (a == io.AIM_NOT_IRRIGATED)
    acc = T02._accumulate_5070(ctx, cells, aim_tr, aim_shape, aim_window, [f"a{y}" for y in AIM_YEARS], "AIM-HPA")
    for y in AIM_YEARS:
        cells[f"aim_{y}"], cells[f"aim_cov_{y}"] = DEF.map_share(acc.cnt[f"a{y}_hit"], acc.cnt[f"a{y}_map"],
                                                                  acc.cnt["px"])
    for s in aim_src.values():
        s.close()
    ln = io.lanid()
    ln_years = [int(v) for v in ln["time"][:]]
    lvar = ln["irrigated"]

    def lanid_window(name, r0, r1, c0, c1):
        a = np.asarray(lvar[ln_years.index(int(name[1:])), r0:r1, c0:c1])
        return a == 1, (a == 0) | (a == 1)
    acc = T02._accumulate_5070(ctx, cells, io.lanid_transform(ln), lvar.shape[1:], lanid_window,
                               [f"l{y}" for y in LANID_YEARS], "LANID")
    for y in LANID_YEARS:
        cells[f"lanid_{y}"], cells[f"lanid_cov_{y}"] = DEF.map_share(acc.cnt[f"l{y}_hit"], acc.cnt[f"l{y}_map"],
                                                                      acc.cnt["px"])
    ln.close()

    # CDL 2011-2015 on the region's tiles
    classes = list(C.CDL_CLASSES) + ["fallow", "noncrop"]
    lut = np.full(256, classes.index("noncrop"), "int64")
    for k, codes in C.CDL_CLASSES.items():
        lut[codes] = classes.index(k)
    lut[61] = classes.index("fallow")
    K = len(classes)
    counts = {y: np.zeros((len(cells), K)) for y in T02.CDL_YEARS}
    frames = io.tile_frames("cdl")
    sig = CL.cells_signature(cells)
    for tile in tiles:
        F = frames.get(tile)
        if F is None:
            continue
        ids = CL.tile_ids(cells, F, f"{C.shared_root()}/cellids", sig)
        m = ids >= 0
        if not m.any():
            continue
        idv = ids[m].astype("int64")
        for y in T02.CDL_YEARS:
            ds = io.open_tile(io.cdl_file(tile, y))
            io.tile_frame_of(ds, frames, tile)
            c = np.asarray(ds["cropland"][:])[m]
            ds.close()
            ok = c != 255
            counts[y] += np.bincount(idv[ok] * K + lut[c[ok]], minlength=len(cells) * K).reshape(len(cells), K)
        ctx.log.info("   CDL tile %s: %d cells", tile, len(np.unique(idv)))
    for y in T02.CDL_YEARS:
        tot = counts[y].sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = counts[y] / tot[:, None]
        for k, name in enumerate(classes):
            cells[f"cdl_{name}_{y}"] = np.where(tot > 0, sh[:, k], np.nan)
        cells[f"cdl_cropland_{y}"] = np.where(tot > 0, 1.0 - sh[:, classes.index("noncrop")], np.nan)
        cells[f"cdl_cov_{y}"] = tot * C.PIXEL_M ** 2 / 1e4 / cells["area_ha"].to_numpy()

    # labels (definitions.py, as Kansas)
    L = C.LABEL_YEARS
    prim = cells[[f"{primary}_{y}" for y in L]].to_numpy()
    chk = cells[[f"{check}_{y}" for y in L]].to_numpy()
    corn = cells[[f"cdl_corn_{y}" for y in C.CORN_YEARS]].to_numpy()
    crop = cells[[f"cdl_cropland_{y}" for y in L]].to_numpy()
    cells["primary_map"], cells["check_map"] = primary, check
    cells["irr_years"] = DEF.is_irrigated_year(prim).sum(axis=1)
    cells["irr_years_check"] = DEF.is_irrigated_year(chk).sum(axis=1)
    cells["corn_years"] = DEF.is_corn_year(corn).sum(axis=1)
    cells["maps_agree_years"], _ = DEF.maps_agree(prim, chk)
    corn_test = corn if corn_rule else np.ones_like(corn)          # no corn rule: the corn test always passes
    cohort, why_c = DEF.is_cohort(prim, chk, corn_test, cells.surface_water.to_numpy(), cells.regular.to_numpy())
    rainfed, why_r = DEF.is_rainfed(prim, chk, crop, cells.regular.to_numpy())
    names = list(C.CDL_CLASSES)
    shares = np.stack([cells[[f"cdl_{k}_{y}" for k in names]].to_numpy() for y in C.CORN_YEARS], axis=1)
    dom = DEF.dominant_class(shares, names)
    for i, y in enumerate(C.CORN_YEARS):
        cells[f"dominant_{y}"] = dom[:, i]
    cells["crop_class"] = DEF.crop_class(dom)
    nan = np.full(len(cells), np.nan)
    later = np.stack([np.column_stack([cells[f"{m}_{y}"].to_numpy() if f"{m}_{y}" in cells else nan
                                       for y in C.LATER_IRR_YEARS]) for m in (primary, check)], axis=-1)
    cells["irrigated_later"] = DEF.irrigated_later(later)
    role = np.where(cohort, "cohort", np.where(rainfed, "rainfed", "excluded")).astype(object)
    reason = np.full(len(cells), "", object)
    irr_any = DEF.is_irrigated_year(prim).any(axis=1)
    ex = role == "excluded"
    reason[ex & irr_any] = "irrigated, not cohort: " + why_c[ex & irr_any]
    reason[ex & ~irr_any] = "not rainfed: " + why_r[ex & ~irr_any]
    reason[~cells.in_aquifer.to_numpy() & ex] = "outside the aquifer polygon"
    cells["role"], cells["reason"] = role, reason
    cells["rainfed_matched"], cells["cohort_n_rainfed_matches"] = DEF.match_rainfed(
        cells.county, cells.crop_class, cells.rzws_mm, cohort, rainfed)
    ctx.log.info("cohort %d, rainfed %d (matched %d), excluded %d", int(cohort.sum()), int(rainfed.sum()),
                 int(cells.rainfed_matched.sum()), int(ex.sum()))
    return cells


def main(region):
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    from . import regions as RG
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the real inputs: run with PILOT_RUN_MODE=main")
    ctx = _Log()
    counties = counties_of(region)
    if region == "sw_nebraska":
        cells, n_src = nebraska_cells(counties)
        note = f"{n_src} PLSS sections with their centre in the {len(counties)} counties"
    elif region == "texas_high_plains":
        cells, n_sq, n_src = texas_cells(counties)
        note = f"{n_src} survey polygons in the {len(counties)} counties, {n_sq} regular one-mile squares quartered"
    elif region in RG.EXT_REGIONS:                  # extension: the 805 m grid only (analyst, 2026-11-30)
        import geopandas as gpd
        cells = gpd.GeoDataFrame(grid_cells(counties, RG.EXT_REGIONS[region]["short"] + "G"), crs=5070)
        note = f"805 m grid over the {len(counties)} counties"
    else:
        raise SystemExit(f"unknown region {region!r}")
    ctx.log.info("%s: %s", region, note)
    r = RG.ALL[region]
    sw = sw_points(region)
    ctx.log.info("D09 source: %s", "none yet" if sw is None else
                 {k: len(v) for k, v in sw.items()} if isinstance(sw, dict) else f"{len(sw)} points")
    cells = attributes_and_labels(ctx, cells, r["new_tiles"] + r["shared_tiles"], CORN_RULE[region], sw)
    cells["corn_rule"] = CORN_RULE[region]

    big = f"{C.LOCAL_OUT}/_main/replication/{region}"
    res = f"{RES}/{region}"
    os.makedirs(big, exist_ok=True)
    os.makedirs(res, exist_ok=True)
    if os.path.exists(f"{big}/cells.gpkg"):
        os.remove(f"{big}/cells.gpkg")
    cells[["cell_id", "county", "role", "source", "geometry"]].to_file(f"{big}/cells.gpkg", layer="cells")
    tab = pd.DataFrame(cells.drop(columns="geometry"))
    tab.to_parquet(f"{big}/cells.parquet", index=False)
    names = counties.set_index("county").name
    summ = tab.groupby(["county", "source", "role"]).size().unstack(fill_value=0).reset_index()
    summ.insert(1, "name", summ.county.map(names))
    summ.to_csv(f"{res}/role_summary.csv", index=False)
    tab.loc[tab.role == "excluded", "reason"].value_counts().rename_axis("reason").reset_index(name="cells") \
        .to_csv(f"{res}/exclusion_reasons.csv", index=False)
    (tab[tab.role != "excluded"].groupby(["county", "crop_class", "role"]).size().unstack(fill_value=0)
        .reset_index().to_csv(f"{res}/cells_by_county_crop.csv", index=False))
    summary = (f"{note}.\n\nCells {len(tab)}: cohort {int((tab.role == 'cohort').sum())}, rainfed "
               f"{int((tab.role == 'rainfed').sum())} (matched {int(tab.rainfed_matched.sum())}), excluded "
               f"{int((tab.role == 'excluded').sum())}. By source: {tab.source.value_counts().to_dict()}.\n\n"
               + (f"D09 (R05): irrigation-right tracts {len(sw['active'])} active/pending ({len(sw['any'])} any "
                  f"status); cells overlapping one {int(tab.surface_water.sum())} "
                  f"({int(tab.surface_water_any_status.sum())} with any status).\n" if isinstance(sw, dict) else
                  f"D09 (R05): {len(sw)} surface-water points; {int(tab.surface_water.sum())} cells within "
                  "1.6 km.\n" if sw is not None else
                  "D09 surface-water flag NOT applied (no source yet): cohort counts are upper bounds.\n")
               + ("Cohort without the corn test (analysis_plan.md section 10).\n" if not CORN_RULE[region] else ""))
    with open(f"{res}/README.md", "w", encoding="utf-8") as fh:
        fh.write(f"# Replication cells, {r['label']} (no ET read)\n\n{__doc__}\n\n{summary}")
    print(summary)


if __name__ == "__main__":
    main(sys.argv[1])
