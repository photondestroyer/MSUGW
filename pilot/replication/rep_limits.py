"""Pumping limit in force per cell-year (analysis_plan.md section 3; decisions_rep.yaml R13; Kansas: D36). NO ET.

A cell-year is under a limit when the cell's centre lies in a district whose mandatory volumetric cap of at most
2 acre-feet (24 in) per acre per year was in force that year:
  Texas     TWDB GCD boundaries (TCEQ, Nov 2019): High Plains UWCD No.1 1.50 ac-ft (from 2015), North Plains GCD
            1.5 ac-ft (rules of 2015-04-14), Panhandle GCD 1 ac-ft (coded from 2024, the earliest dated source)
  Nebraska  state NRD boundaries: Upper Republican 13 in (12.5 from 2023), Middle Republican 12 in, Lower
            Republican 9 in; Tri-Basin only in Union Township (Union precinct, Gosper County) 9 in
  Kansas    2011-2015 sample: the D36 LEMAs (stage2_primary.LEMAS and lema_polygons)
Writes H:/MSU_GWB/pilot_out/_main/replication/<sample>/limits_cell_year.parquet and a summary CSV per sample.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.rep_limits
"""
import os

import numpy as np

DL = "H:/MSU_GWB/datasets/pilot test/downloaded_2026-11-24"
# district -> (first year in force, last year in force, cap in inches per acre per year)
TEXAS = {"High Plains UWCD No.1": (2015, 9999, 18.0), "North Plains GCD": (2015, 9999, 18.0),
         "Panhandle GCD": (2024, 9999, 12.0)}
NEBRASKA = {"Upper Republican": (1980, 9999, None), "Middle Republican": (1980, 9999, 12.0),
            "Lower Republican": (2005, 9999, 9.0), "Union Township (Tri-Basin)": (1980, 9999, 9.0)}


# nebraska_ext (analyst confirmed 2026-12-01, ne_limits_draft.md): districts with a cap of at most 24 in in force in
# 2016-2024. Main run: the cap coded over the whole district. Sensitivity "lim0": the four districts whose cap holds
# only in sub-areas (no boundary layer on disk) set to 0. South Platte caps are 13-16 in by sub-area (16 = largest).
NE_EXT = {"Lower Republican": (2005, 9999, 9.0), "South Platte": (2009, 9999, 16.0),
          "North Platte": (2007, 9999, 14.0), "Upper Niobrara-White": (2007, 9999, 13.0),
          "Lower Platte North": (2015, 9999, 9.0), "Lower Platte South": (2017, 9999, 7.0)}
NE_EXT_SUBAREA_ONLY = ("North Platte", "Upper Niobrara-White", "Lower Platte North", "Lower Platte South")


def _cap_in(name, year):
    if name == "Upper Republican":
        return 12.5 if year >= 2023 else 13.0
    return (TEXAS.get(name) or NEBRASKA.get(name) or NE_EXT.get(name))[2]


def flags(cells, districts, table, years):
    """cells (cell_id, x5070, y5070), districts (name, geometry, EPSG:5070) -> one row per cell-year."""
    import geopandas as gpd
    import pandas as pd
    pts = gpd.GeoDataFrame(cells[["cell_id"]].reset_index(drop=True),
                           geometry=gpd.points_from_xy(cells.x5070, cells.y5070), crs=5070)
    j = gpd.sjoin(pts, districts, how="left", predicate="within").drop_duplicates("cell_id")
    d = j.set_index("cell_id").name.reindex(cells.cell_id).to_numpy()
    rows = []
    for y in years:
        on = np.array([isinstance(n, str) and n in table and table[n][0] <= y <= table[n][1] for n in d])
        rows.append(pd.DataFrame(dict(cell_id=cells.cell_id.to_numpy(), year=y, district=d, limit=on,
                                      cap_in_per_yr=[_cap_in(n, y) if o else np.nan for n, o in zip(d, on)])))
    return pd.concat(rows, ignore_index=True)


def main():
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    big = f"{C.LOCAL_OUT}/_main/replication"
    years = list(C.PANEL_YEARS)

    def load(sample):
        c = pd.read_parquet(f"{big}/{sample}/cells.parquet", columns=["cell_id", "x5070", "y5070", "role"])
        return c[c.role.isin(["cohort", "rainfed"])].reset_index(drop=True)

    def write(sample, f, cells):
        f.to_parquet(f"{big}/{sample}/limits_cell_year.parquet", index=False)
        role = cells.set_index("cell_id").role
        s = (f.assign(role=f.cell_id.map(role)).groupby(["year", "role"])
             .agg(cells=("cell_id", "size"), limited=("limit", "sum")).reset_index())
        os.makedirs(f"{RES}/{sample}", exist_ok=True)
        s.to_csv(f"{RES}/{sample}/limits_summary.csv", index=False)
        by = f.groupby(f.district.fillna("(none)")).limit.agg(["size", "sum"])
        print(f"\n== {sample}\n{by.rename(columns={'size': 'cell_years', 'sum': 'limited'}).to_string()}\n"
              f"{s[s.role == 'cohort'].to_string(index=False)}", flush=True)

    # Texas
    cells = load("texas_high_plains")
    g = gpd.read_file(f"zip://{DL}/twdb_gcd/GCD_Shapefiles.zip!TWDB_GCD_NOV2019.shp").to_crs(5070)
    write("texas_high_plains", flags(cells, g.rename(columns={"SHORTNAM": "name"})[["name", "geometry"]], TEXAS,
                                     years), cells)
    # Nebraska: NRDs, with Union precinct (Gosper) carved out of Tri-Basin
    cells = load("sw_nebraska")
    nrd = gpd.read_file(f"{DL}/ne_nrd/nrd_boundaries.geojson").to_crs(5070)[["NRD_Name", "geometry"]]
    nrd = nrd.rename(columns={"NRD_Name": "name"})
    cs = gpd.read_file(f"zip://{DL}/census_cousub/cb_2023_31_cousub_500k.zip").to_crs(5070)
    union = cs[(cs.COUNTYFP == "073") & (cs.NAME == "Union")][["geometry"]].assign(name="Union Township (Tri-Basin)")
    assert len(union) == 1, "Union precinct, Gosper County, not found"
    nrd["geometry"] = nrd.geometry.difference(union.geometry.iloc[0])
    write("sw_nebraska", flags(cells, pd.concat([nrd, union], ignore_index=True), NEBRASKA, years), cells)
    # Kansas 2011-2015: D36 LEMAs (the first LEMA listed that contains the cell names it)
    from ..phase3 import stage2_primary as P
    cells = load("kansas_2011_2015")
    polys = P.lema_polygons(C)
    pts = gpd.GeoSeries(gpd.points_from_xy(cells.x5070, cells.y5070), crs=5070)
    inside = {n: pts.within(polys[n]).to_numpy() for n, _, _ in P.LEMAS}
    name = np.full(len(cells), None, object)
    for n, _, _ in P.LEMAS:
        name[inside[n] & (name == None)] = n                    # noqa: E711
    rows = []
    for y in range(2011, 2016):
        on = np.zeros(len(cells), bool)
        for n, y0, y1 in P.LEMAS:
            on |= inside[n] & (y0 <= y <= y1)
        rows.append(pd.DataFrame(dict(cell_id=cells.cell_id.to_numpy(), year=y, district=name, limit=on,
                                      cap_in_per_yr=np.nan)))
    write("kansas_2011_2015", pd.concat(rows, ignore_index=True), cells)


EXT_LIMITS = {   # analyst's decisions of 2026-11-30 (analysis_plan.md s10): every cell-year limited
    "colorado_ext": "Northern High Plains designated basin (analyst's decision; per-acre cap not verified)",
    "oklahoma_ext": "OWRB permit cap: equal proportionate share x acres; temporary permits 2 ac-ft/acre/yr",
}


def ext():
    """Extension regions: limit = 1 in every cell-year (constant, so absorbed by the cell effects in models a-d)."""
    import pandas as pd
    from .. import config as C
    from .rep_cells import RES
    big = f"{C.LOCAL_OUT}/_main/replication"
    for sample, district in EXT_LIMITS.items():
        c = pd.read_parquet(f"{big}/{sample}/cells.parquet", columns=["cell_id", "role"])
        c = c[c.role.isin(["cohort", "rainfed"])]
        f = pd.concat([pd.DataFrame(dict(cell_id=c.cell_id.to_numpy(), year=y, district=district, limit=True,
                                         cap_in_per_yr=np.nan)) for y in C.PANEL_YEARS], ignore_index=True)
        f.to_parquet(f"{big}/{sample}/limits_cell_year.parquet", index=False)
        os.makedirs(f"{RES}/{sample}", exist_ok=True)
        f.groupby("year").limit.agg(["size", "sum"]).to_csv(f"{RES}/{sample}/limits_summary.csv")
        print(sample, len(f), "cell-years, all limited", flush=True)


def ne_ext(variant="main"):
    """nebraska_ext limits by NRD (NE_EXT). variant "main": whole district; "lim0": NE_EXT_SUBAREA_ONLY set to 0.
    Writes limits_cell_year.parquet (the file the models read) and limits_summary[_lim0].csv."""
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .rep_cells import RES
    assert variant in ("main", "lim0")
    big = f"{C.LOCAL_OUT}/_main/replication/nebraska_ext"
    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "x5070", "y5070", "role"])
    cells = cells[cells.role.isin(["cohort", "rainfed"])].reset_index(drop=True)
    nrd = gpd.read_file(f"{DL}/ne_nrd/nrd_boundaries.geojson").to_crs(5070)[["NRD_Name", "geometry"]]
    nrd = nrd.rename(columns={"NRD_Name": "name"})
    assert set(NE_EXT) <= set(nrd.name), set(NE_EXT) - set(nrd.name)
    table = {k: v for k, v in NE_EXT.items() if variant == "main" or k not in NE_EXT_SUBAREA_ONLY}
    f = flags(cells, nrd, table, list(C.PANEL_YEARS))
    f.to_parquet(f"{big}/limits_cell_year.parquet", index=False)
    role = cells.set_index("cell_id").role
    s = (f.assign(role=f.cell_id.map(role)).groupby(["year", "role"])
         .agg(cells=("cell_id", "size"), limited=("limit", "sum")).reset_index())
    os.makedirs(f"{RES}/nebraska_ext", exist_ok=True)
    s.to_csv(f"{RES}/nebraska_ext/limits_summary{'' if variant == 'main' else '_lim0'}.csv", index=False)
    t = f[f.year == f.year.max()].assign(role=lambda t: t.cell_id.map(role),
                                         district=lambda t: t.district.fillna("(none)"))
    by = t.groupby(["district", "role"]).limit.agg(["size", "sum"]).unstack(fill_value=0)
    print(f"nebraska_ext limits ({variant}), last year:\n{by.to_string()}", flush=True)


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a == ["ext"]:
        ext()                                          # Colorado and Oklahoma extension regions
    elif a[:1] == ["ne_ext"]:
        ne_ext(*a[1:])                                 # nebraska_ext; optional "lim0"
    else:
        main()
