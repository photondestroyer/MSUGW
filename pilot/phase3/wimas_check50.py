"""Task 11 check of 50 WIMAS units, drawn at random (analysis_plan.md section 10, row of 2026-11-25). Run after the
panel (wimas_panel.py) and the models (wimas_models.py); EXPLORATORY (Kansas).

Draw: 50 units at random (numpy default_rng, D28 seed) from the units with at least one clean unit-year and a
thickness (stage2/wimas/models/panel_unit_year.parquet).
Per unit, from the data on disk (place of use and reported crop are not on disk; those columns stay blank):
  points          its points of diversion (right-point graph of wimas_panel.units), their cells (Task 0.2 cells)
  one_cell        every point inside the unit's cell (wimas_panel's clear link)
  on_irrigated    share of LANID years 2011-2020 in which at least one point has an irrigated pixel within 30 m
                  (the 3 x 3 pixels around it)
  mapped acres    LANID irrigated share x cell area, summed over the cells holding its points, mean 2011-2015 (ac);
                  AIM-HPA the same, 2011-2015
  reported acres  mean of ACRES over 2011-2015 years with acres > 0; ratio = reported / LANID mapped
  depth           median applied depth of its clean unit-years (mm)
Verdict (fixed before the check was run):
  consistent              on_irrigated >= 0.5 and 0.5 <= ratio <= 1.5
  acres differ from map   on_irrigated >= 0.5, ratio outside 0.5-1.5 (place of use may extend beyond the points' cells)
  not on mapped irrigation  on_irrigated < 0.5
Also a contact sheet: LANID 2015 irrigated pixels (2 km around each unit), its cells' outlines and its points.
Writes pilot/results/complete_round_2026_11/requests/wimas_check50_random.csv and stage2/wimas/check50/.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.phase3.wimas_check50
"""
import os

import numpy as np

from .wimas_panel import OUT as WIMAS, units

OUT = f"{WIMAS}/check50"
REQ = os.path.join(os.path.dirname(os.path.dirname(WIMAS)), "requests")
LANID_YEARS = list(range(2011, 2021))
AC_PER_HA = 2.47105


def verdict(on_irr, ratio):
    if not on_irr >= 0.5:
        return "not on mapped irrigation"
    return "consistent" if 0.5 <= ratio <= 1.5 else "acres differ from map"


def main():
    import glob
    import geopandas as gpd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from ..common import io
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)

    # ══════ STEP K-1  the draw ══════
    pu = pd.read_parquet(f"{WIMAS}/models/panel_unit_year.parquet")
    pop = np.sort(pu.unit.unique())
    pick = np.sort(np.random.default_rng(D.value("D28")["seed"]).choice(pop, 50, replace=False))
    print(f"population {len(pop)} units; drew 50", flush=True)

    # ══════ STEP K-2  points of each unit (as wimas_panel W-1/W-3) ══════
    W = f"{C.PILOT_TEST}/WIMAS"
    idx = pd.read_csv(f"{W}/raw_index.csv")
    idx = idx[idx.study].sort_values("rows", ascending=False).drop_duplicates("county")
    lk = pd.concat([pd.read_csv(f"{W}/raw/{f}", skipinitialspace=True, low_memory=False) for f in idx.file],
                   ignore_index=True)
    for col in ("umw_code", "source_of_supply", "right_type"):
        lk[col] = lk[col].astype(str).str.strip()
    lk = lk[(lk.umw_code == "IRR") & (lk.source_of_supply == "G") & lk.right_type.isin(["A", "V"])]
    lk = lk.drop_duplicates(["wr_id", "pdiv_id"])
    u = units(lk[["wr_id", "pdiv_id"]])
    units_csv = pd.read_csv(f"{WIMAS}/wimas_units.csv").set_index("unit")
    pod = pd.read_csv(C.src("wimas_pods"), low_memory=False)
    pod = pod[~pod.PDIV_ID.duplicated(keep=False)]
    pts = pod[pod.PDIV_ID.isin(u.index)][["PDIV_ID", "long_nad83", "lat_nad83"] +
                                          [f"ACRES_{y}" for y in range(2011, 2016)]].copy()
    pts["unit"] = pts.PDIV_ID.map(u)
    pts = pts[pts.unit.isin(pick)]
    g = gpd.GeoDataFrame(pts, geometry=gpd.points_from_xy(pts.long_nad83, pts.lat_nad83), crs=4269).to_crs(5070)
    pts["x"], pts["y"] = g.geometry.x.to_numpy(), g.geometry.y.to_numpy()
    geo = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.gpkg"))[-1], layer="cells")
    geo = geo[["cell_id", "geometry"]].to_crs(5070)
    j = gpd.sjoin(gpd.GeoDataFrame(pts[["PDIV_ID"]], geometry=gpd.points_from_xy(pts.x, pts.y), crs=5070), geo,
                  predicate="within", how="left").drop_duplicates("PDIV_ID")
    pts["cell_id"] = pts.PDIV_ID.map(j.set_index("PDIV_ID").cell_id)
    # the recomputed units must be wimas_panel's (same cell for every drawn unit)
    mism = [k for k in pick if pts[pts.unit == k].cell_id.notna().any()
            and pts[pts.unit == k].cell_id.mode().iloc[0] != units_csv.loc[k, "cell_id"]]
    assert not mism, f"unit ids differ from wimas_panel: {mism[:5]}"

    # ══════ STEP K-3  LANID at the points; mapped acres of the cells ══════
    ln = io.lanid()
    years = [int(v) for v in ln["time"][:]]
    inv = ~io.lanid_transform(ln)
    var = ln["irrigated"]
    col, row = inv * (pts.x.to_numpy(), pts.y.to_numpy())
    col, row = np.floor(col).astype(int), np.floor(row).astype(int)
    on = np.zeros((len(pts), len(LANID_YEARS)), bool)
    for i, (r, c) in enumerate(zip(row, col)):
        win = np.stack([np.asarray(var[years.index(y), r - 1:r + 2, c - 1:c + 2]) for y in LANID_YEARS])
        on[i] = (win == 1).any(axis=(1, 2))
    pts["on_years"] = list(on)
    cells = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"))[-1],
                            columns=["cell_id", "area_ha", "county"] + [f"lanid_{y}" for y in range(2011, 2016)] +
                                    [f"aim_{y}" for y in range(2011, 2016)]).set_index("cell_id")
    rows = []
    for k in pick:
        p = pts[pts.unit == k]
        cs = cells.reindex(p.cell_id.dropna().unique())
        lan = float((cs[[f"lanid_{y}" for y in range(2011, 2016)]].mean(axis=1) * cs.area_ha).sum() * AC_PER_HA)
        aim = float((cs[[f"aim_{y}" for y in range(2011, 2016)]].mean(axis=1) * cs.area_ha).sum() * AC_PER_HA)
        ac = p[[f"ACRES_{y}" for y in range(2011, 2016)]].sum(axis=0, min_count=1)
        rep = float(ac[ac > 0].mean()) if (ac > 0).any() else np.nan
        on_irr = float(np.vstack(p.on_years.to_numpy()).any(axis=0).mean()) if len(p) else np.nan
        ratio = rep / lan if lan > 0 else np.inf
        uy = pu[pu.unit == k]
        rows.append(dict(unit=int(k), county=units_csv.loc[k, "county"], cell_id=units_csv.loc[k, "cell_id"],
                         thickness_m=float(uy.Abar.iloc[0]), n_points=len(p), n_cells=int(p.cell_id.nunique()),
                         one_cell=bool(units_csv.loc[k, "clear_link"]), points_on_irrigated_share=on_irr,
                         reported_acres_2011_15=rep, lanid_mapped_acres=lan, aim_mapped_acres=aim,
                         ratio_reported_to_lanid=ratio, median_depth_mm=float(uy.depth_mm.median()),
                         clean_years=len(uy), verdict=verdict(on_irr, ratio),
                         place_of_use="", crop_reported=""))
    res = pd.DataFrame(rows)
    res.to_csv(f"{REQ}/wimas_check50_random.csv", index=False)
    res.to_csv(f"{OUT}/check.csv", index=False)
    summ = res.verdict.value_counts().rename_axis("verdict").reset_index(name="units")
    summ["share"] = summ.units / len(res)
    summ.to_csv(f"{OUT}/summary.csv", index=False)

    # ══════ STEP K-4  contact sheet (LANID 2015) ══════
    tf, t15 = io.lanid_transform(ln), years.index(2015)
    f, axs = plt.subplots(5, 10, figsize=(20, 11), dpi=110)
    for ax, r in zip(axs.ravel(), res.itertuples()):
        p = pts[pts.unit == r.unit]
        cx, cy = float(p.x.mean()), float(p.y.mean())
        c0, r0 = (int(v) for v in np.floor(inv * (cx - 2000, cy + 2000)))
        x0, y0 = tf * (c0, r0)
        img = np.asarray(var[t15, r0:r0 + 134, c0:c0 + 134]) == 1
        ax.imshow(img, cmap="Blues", vmin=0, vmax=1.6, extent=(x0, x0 + 134 * 30, y0 - 134 * 30, y0))
        geo[geo.cell_id.isin(p.cell_id.dropna())].boundary.plot(ax=ax, color="#eb6834", lw=1.2)
        ax.plot(p.x, p.y, "o", ms=4, color="#0b0b0b")
        ax.set_xlim(cx - 2000, cx + 2000)
        ax.set_ylim(cy - 2000, cy + 2000)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"{r.unit} · {r.verdict.split()[0]}\nrep {r.reported_acres_2011_15:.0f} / map "
                     f"{r.lanid_mapped_acres:.0f} ac", fontsize=7.5)
    ln.close()
    f.suptitle("Task 11 check, 50 random WIMAS units: LANID 2015 irrigated (blue), the unit's cells (orange), its "
               "points (black); 4 km squares", fontsize=12)
    f.tight_layout(rect=(0, 0, 1, 0.97))
    f.savefig(f"{OUT}/contact_sheet.png")
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Task 11 check: 50 random WIMAS units", "", __doc__, "", summ.round(2).to_string(index=False),
                            "", res.drop(columns=["place_of_use", "crop_reported"]).round(2).to_string(index=False)])
                 + "\n")
    print(summ.round(2).to_string(index=False))
    print(res[["thickness_m", "points_on_irrigated_share", "ratio_reported_to_lanid", "median_depth_mm"]].describe()
          .round(2).to_string())


if __name__ == "__main__":
    main()
