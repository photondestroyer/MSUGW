"""Round 2, Stage 2: the WIMAS panel, Kansas 2011-2023 (decision D35). Builds and cleans it; no model is fitted here.

Units: points of diversion (PoD) joined by shared water rights. Rights and PoDs form a graph (a right links its
PoDs); each connected group is one unit, so a PoD that serves several rights is counted once. Only irrigation (IRR),
groundwater (G), appropriated or vested (A, V) rights, from the WIMAS right-to-point downloads (pilot test/WIMAS/raw,
one file per county by raw_index.csv).
Use per PoD and year: ACRES_YYYY and AF_USED_IRR_YYYY of the KGS points-of-diversion table, summed per unit.
Outcomes per unit-year: acres share (acres / the unit's largest reported acres), withdrawal (acre-feet), applied depth
(mm = acre-feet / acres x 304.8). Flags (counted): missing year, zero use, use without acres, depth above 1000 mm,
duplicate PoD records (dropped).
Link to cells (departure, D35): the quarter section holding each PoD; a unit has a clear link when all its PoDs lie
in one cell. Thickness: cell mean A over 2011-2023 (Check 2.4), capped at 70 m (D34); corn unit: linked cell corn in
>= 2 of 2013-2015 (D05).
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.wimas_panel
"""
import os

import numpy as np

YEARS = list(range(2011, 2024))
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "complete_round_2026_11", "stage2", "wimas")
CAP_M = 70.0


def units(links):
    """links: wr_id, pdiv_id -> pdiv_id -> unit id (connected groups of the right-PoD graph)."""
    import pandas as pd
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    p = pd.factorize(links.pdiv_id)[0]
    r = pd.factorize(links.wr_id)[0] + p.max() + 1
    n = r.max() + 1
    _, lab = connected_components(coo_matrix((np.ones(len(p)), (p, r)), shape=(n, n)), directed=False)
    return pd.Series(lab[p], index=links.pdiv_id.to_numpy()).groupby(level=0).first()


def main():
    import pandas as pd
    import geopandas as gpd
    from .. import config as C
    from ..common import report
    from ..core.errors import PipelineStop
    from ..phase0 import t0_2_cells as T02
    from .explore_t1_by_month import _Ctx
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen main-mode cells and thickness: run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)
    ctx = _Ctx()
    W = f"{C.PILOT_TEST}/WIMAS"
    counts = []

    # ══════ STEP W-1  right-to-point links: one file per study county, IRR + G + (A, V) ══════
    idx = pd.read_csv(f"{W}/raw_index.csv")
    idx = idx[idx.study].sort_values("rows", ascending=False).drop_duplicates("county")
    lk = pd.concat([pd.read_csv(f"{W}/raw/{f}", skipinitialspace=True, low_memory=False).assign(file_county=c)
                    for f, c in zip(idx.file, idx.county)], ignore_index=True)
    for col in ("umw_code", "source_of_supply", "right_type"):
        lk[col] = lk[col].astype(str).str.strip()
    counts.append(dict(step=f"link rows, {idx.county.nunique()} study counties", n=len(lk)))
    lk = lk[(lk.umw_code == "IRR") & (lk.source_of_supply == "G") & lk.right_type.isin(["A", "V"])]
    lk = lk.drop_duplicates(["wr_id", "pdiv_id"])
    counts.append(dict(step="IRR, groundwater, A/V right-point pairs", n=len(lk)))
    u = units(lk[["wr_id", "pdiv_id"]])
    shared = lk.groupby("pdiv_id").wr_id.nunique()
    counts += [dict(step="points serving more than one right", n=int((shared > 1).sum())),
               dict(step="units", n=int(u.nunique()))]

    # ══════ STEP W-2  use per point and year (KGS points-of-diversion table) ══════
    pod = pd.read_csv(C.src("wimas_pods"), low_memory=False)
    dup = pod.PDIV_ID.duplicated(keep=False)
    counts.append(dict(step="duplicate point records (dropped, all copies)", n=int(dup.sum())))
    pod = pod[~dup & pod.PDIV_ID.isin(u.index)]
    counts += [dict(step="linked points found in the use table", n=len(pod)),
               dict(step="linked points NOT in the use table", n=int((~u.index.isin(pod.PDIV_ID)).sum()))]
    long = pd.concat([pd.DataFrame(dict(pdiv_id=pod.PDIV_ID.to_numpy(), year=y,
                                        acres=pod[f"ACRES_{y}"].to_numpy(float),
                                        af=pod[f"AF_USED_IRR_{y}"].to_numpy(float))) for y in YEARS])
    long["unit"] = long.pdiv_id.map(u)

    # ══════ STEP W-3  link points to cells; thickness, corn ══════
    geo = T02.load_geometry(ctx.dep("t0_2"))[["cell_id", "geometry"]]
    pts = gpd.GeoDataFrame(pod[["PDIV_ID"]], geometry=gpd.points_from_xy(pod.long_nad83, pod.lat_nad83), crs=4269)
    j = gpd.sjoin(pts.to_crs(geo.crs), geo, predicate="within", how="left").drop_duplicates("PDIV_ID")
    cellof = j.set_index("PDIV_ID").cell_id
    cells = T02.load(ctx.dep("t0_2"), columns=["cell_id", "county", "corn_years"]).set_index("cell_id")
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(YEARS) & ~th.A_poor.astype(bool)].groupby("cell_id").A_m.mean().clip(upper=CAP_M)
    pu = pd.DataFrame(dict(unit=u.to_numpy(), cell_id=u.index.map(cellof)))
    uc = pu.groupby("unit").agg(n_pdiv=("cell_id", "size"), n_cells=("cell_id", "nunique"),
                                cell_id=("cell_id", lambda s: s.mode().iloc[0] if s.notna().any() else None))
    uc["clear_link"] = (uc.n_cells == 1) & uc.cell_id.notna() & (uc.n_pdiv == pu.dropna().groupby("unit").size()
                                                                .reindex(uc.index).fillna(0))
    uc["A_cap70_m"] = uc.cell_id.map(th)
    uc["county"] = uc.cell_id.map(cells.county)
    uc["corn_unit"] = uc.cell_id.map(cells.corn_years) >= 2
    uc["n_rights"] = lk.assign(unit=lk.pdiv_id.map(u)).groupby("unit").wr_id.nunique()
    counts += [dict(step="units with a clear one-cell link", n=int(uc.clear_link.sum())),
               dict(step="units with thickness", n=int(uc.A_cap70_m.notna().sum())),
               dict(step="corn units", n=int(uc.corn_unit.sum()))]

    # ══════ STEP W-4  unit-years, outcomes, flags ══════
    uy = long.groupby(["unit", "year"]).agg(acres=("acres", lambda s: s.sum(min_count=1)),
                                            af=("af", lambda s: s.sum(min_count=1))).reset_index()
    uy["flag_missing"] = uy.af.isna() | uy.acres.isna()
    uy["flag_zero_use"] = uy.af == 0
    uy["flag_use_no_acres"] = (uy.af > 0) & ~(uy.acres > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        uy["depth_mm"] = np.where(uy.acres > 0, uy.af / uy.acres * 304.8, np.nan)
    uy["flag_depth_gt_1000"] = uy.depth_mm > 1000
    uy["acres_share"] = uy.acres / uy.groupby("unit").acres.transform("max")
    flags = [c for c in uy.columns if c.startswith("flag_")]
    counts += [dict(step=f"unit-years flagged: {f[5:]}", n=int(uy[f].sum())) for f in flags]
    uy = uy.merge(uc.reset_index(), on="unit", how="left")
    uy.to_parquet(f"{OUT}/wimas_unit_year.parquet", index=False)
    uc.reset_index().to_csv(f"{OUT}/wimas_units.csv", index=False)
    ct = pd.DataFrame(counts)
    ct.to_csv(f"{OUT}/wimas_counts.csv", index=False)
    ok = uy[~uy[flags].any(axis=1)]
    lines = ["# WIMAS panel, Kansas 2011-2023 (round 2, D35; built, not yet modelled)", "", __doc__, "",
             "## Counts", "", report.md(ct), "",
             f"Clean unit-years (no flag): {len(ok)} of {len(uy)}; units {ok.unit.nunique()}; with a clear cell link "
             f"{int(ok.clear_link.sum())}.", "", "## Applied depth of clean unit-years by year (mm)", "",
             report.md(ok.groupby("year").depth_mm.describe()[["count", "25%", "50%", "75%"]].round(0).reset_index())]
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[lines.index("## Counts"):]))


if __name__ == "__main__":
    main()
