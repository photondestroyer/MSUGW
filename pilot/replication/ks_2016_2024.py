"""Kansas 2016-2024 (the pilot years) as an Option B sample. EXPLORATORY: its ET was seen in the pilot; it is
reported alone and never pooled (analysis_plan.md section 8).

Cells and labels: the frozen pilot cells of Task 0.2 as they stand (cohort: LANID irrigated >= 4 of 2011-2015, corn
>= 2 of 2013-2015, D04-D07; rainfed: cropland, never irrigated 2011-2015), no re-labelling.
Thickness: the frozen Kansas Check 2.4 cell-years 2016-2024 with its own thirds and poor flags (D25, D26).
Deficit: May-September D01, county-area weighted, 2016-2024; dry seasons as D20.
Pumping limits: the D36 LEMAs in force each year (stage2_primary.LEMAS).
ET: rep_et.py kansas_2016_2024 (OpenET v2.1 Kansas tiles; baseline-irrigated pixels from LANID 2011-2015).
Writes H:/MSU_GWB/pilot_out/_main/replication/kansas_2016_2024/{cells,thickness_cell_year,weather_county_year,
limits_cell_year}.parquet.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.ks_2016_2024"""
import os

import numpy as np

PANEL = list(range(2016, 2025))


def main():
    import glob
    import logging
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    from ..common import report
    from ..core.errors import PipelineStop
    from ..phase3 import stage2_primary as P
    from ..phase3.explore_t1_by_month import _Ctx
    from ..phase3.extensive_margin_2011_2020 import season_deficit
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")

    class Ctx(_Ctx):
        log = logging.getLogger("pilot.ks_2016_2024")
        check_budget = staticmethod(lambda: None)
    ctx = Ctx()
    big = f"{C.LOCAL_OUT}/_main/replication/kansas_2016_2024"
    os.makedirs(big, exist_ok=True)

    # cells: the frozen pilot table (roles as the pilot fixed them)
    src = sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"), key=os.path.getmtime)[-1]
    c = pd.read_parquet(src)
    c["county"] = c.county.astype(str)
    c.to_parquet(f"{big}/cells.parquet", index=False)
    print("cells from", src, c.role.value_counts().to_dict(), flush=True)

    # thickness: frozen Check 2.4, 2016-2024, its own thirds and poor flags
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(PANEL)]
    if "role" in th:
        th = th.drop(columns="role")
    th = th.merge(c[["cell_id", "role"]], on="cell_id")
    th.to_parquet(f"{big}/thickness_cell_year.parquet", index=False)
    print("thickness cell-years", len(th), "poor share (cohort)",
          round(float(th[th.role == "cohort"].A_poor.astype(bool).mean()), 3), flush=True)

    # deficit 2016-2024
    w = season_deficit(ctx, PANEL)
    w["dry_season"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    w["county"] = w.county.astype(str)
    w.to_parquet(f"{big}/weather_county_year.parquet", index=False)

    # pumping limits: D36 LEMAs
    cr = c[c.role.isin(["cohort", "rainfed"])].reset_index(drop=True)
    polys = P.lema_polygons(C)
    pts = gpd.GeoSeries(gpd.points_from_xy(cr.x5070, cr.y5070), crs=5070)
    inside = {n: pts.within(polys[n]).to_numpy() for n, _, _ in P.LEMAS}
    name = np.full(len(cr), None, object)
    for n, _, _ in P.LEMAS:
        name[inside[n] & (name == None)] = n                    # noqa: E711
    rows = []
    for y in PANEL:
        on = np.zeros(len(cr), bool)
        for n, y0, y1 in P.LEMAS:
            on |= inside[n] & (y0 <= y <= y1)
        rows.append(pd.DataFrame(dict(cell_id=cr.cell_id.to_numpy(), year=y, district=name, limit=on,
                                      cap_in_per_yr=np.nan)))
    lim = pd.concat(rows, ignore_index=True)
    lim.to_parquet(f"{big}/limits_cell_year.parquet", index=False)
    print("limited cell-years by role:", lim.merge(cr[["cell_id", "role"]]).groupby("role").limit.sum().to_dict(),
          flush=True)


if __name__ == "__main__":
    main()
