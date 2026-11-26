"""Extensive-margin model, Kansas (analysis_plan.md section 10, row of 2026-11-25): does drought speed retirement
of irrigation on thin aquifer? EXPLORATORY; uncorrected.

(a) LANID: cells irrigated (share >= D04) in each of 2011-2013; outcome = irrigated in year t (x 100, pp), 2014-2020.
(b) WIMAS: units reporting acres > 0 in each of 2011-2013; outcome = acres > 0 in year t (x 100), 2014-2023.
Both: cell (unit) and county-by-year effects; Abar x D_t (Abar = cell mean thickness 2011-2023, Check 2.4, poor
cell-years out, capped 70 m; D_t = May-September deficit, D01); LEMA (D36) alone and x D_t; county clusters,
t(G-1); contrast beta x (20 - 70) x 200 mm, in percentage points. Secondary: previous-year D in place of D_t.
Writes pilot/results/complete_round_2026_11/stage2/extensive_drought/{results.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.phase3.extensive_drought
"""
import os

import numpy as np

from .stage2_primary import A_HI, A_LO, LEMAS, PER_MM
from .wimas_panel import OUT as WIMAS

OUT = os.path.join(os.path.dirname(WIMAS), "extensive_drought")
K = (A_LO - A_HI) * PER_MM
BASE = [2011, 2012, 2013]


def fit(d, dcol, label, **meta):
    from ..common import stats
    d = d[np.isfinite(d[[dcol, "Abar", "y"]].to_numpy(float)).all(axis=1)].reset_index(drop=True)
    D_ = d[dcol].to_numpy(float)
    L = d.lema.to_numpy(float)
    X = np.column_stack([d.Abar.to_numpy(float) * D_, L, L * D_])
    fe = [d.unit.astype(str).to_numpy(), (d.county.astype(str) + "_" + d.year.astype(str)).to_numpy()]
    Xw = stats.within(X, fe)
    keep = Xw.std(axis=0) > 1e-9 * np.maximum(X.std(axis=0), 1e-12)
    keep[0] = True
    f = stats.fe_ols(d.y.to_numpy(float), X[:, keep], fe=fe, cluster=d.county.to_numpy())
    se_c = float(f["se"][0]) * abs(K)
    se = se_c * float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1)))                           # fixest headline, current beside (2026-11-26)
    lo, hi = stats.ci95(float(f["beta"][0] * K), se, f["n_clusters"])
    lc, hc = stats.ci95(float(f["beta"][0] * K), se_c, f["n_clusters"])
    return dict(test=label, drought=dcol, contrast_pp=float(f["beta"][0] * K), se_pp=se, lo_pp=float(lo),
                hi_pp=float(hi), lo_current_pp=float(lc), hi_current_pp=float(hc), mean_still_pp=float(d.y.mean()), n=int(f["n"]), units=int(d.unit.nunique()),
                counties=int(f["n_clusters"]), years=f"{d.year.min()}-{d.year.max()}", **meta)


def main():
    import glob
    import logging
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    from ..common import report
    from ..core.errors import PipelineStop
    from .explore_t1_by_month import _Ctx
    from .extensive_margin_2011_2020 import season_deficit
    from .stage2_primary import lema_polygons
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")

    class Ctx(_Ctx):
        log = logging.getLogger("pilot.extensive_drought")
        check_budget = staticmethod(lambda: None)
    ctx = Ctx()
    os.makedirs(OUT, exist_ok=True)

    # thickness, deficit (current and previous year), LEMA polygons
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.between(2011, 2023) & ~th.A_poor.astype(bool)]
    abar = th.groupby("cell_id").A_m.mean().clip(upper=70.0).rename("Abar")
    w = season_deficit(ctx, list(range(2011, 2024)))
    w["county"] = w.county.astype(str)
    w = w[["county", "year", "deficit_season_mm"]].rename(columns={"deficit_season_mm": "D"})
    w["D_prev"] = w.sort_values("year").groupby("county").D.shift(1)
    polys = lema_polygons(C)

    def lema(df):
        pts = gpd.GeoSeries(gpd.points_from_xy(df.x5070, df.y5070), crs=5070)
        on = np.zeros(len(df), bool)
        for name, y0, y1 in LEMAS:
            on |= pts.within(polys[name]).to_numpy() & (df.year >= y0).to_numpy() & (df.year <= y1).to_numpy()
        return on

    cells = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"), key=os.path.getmtime)[-1],
                            columns=["cell_id", "county", "x5070", "y5070"] + [f"lanid_{y}" for y in range(2011, 2021)])
    cells["county"] = cells.county.astype(str)
    rows, counts = [], []

    # (a) LANID cells
    irr = {y: DEF.is_irrigated_year(cells[f"lanid_{y}"].to_numpy()) for y in range(2011, 2021)}
    act = cells[np.all([irr[y] for y in BASE], axis=0)].copy()
    counts.append(dict(step="(a) cells irrigated in each of 2011-2013 (LANID)", n=len(act)))
    act = act.join(abar, on="cell_id").dropna(subset=["Abar"])
    counts.append(dict(step="(a) ... with thickness", n=len(act)))
    a = pd.concat([act[["cell_id", "county", "x5070", "y5070", "Abar"]].assign(
        year=y, y=100.0 * DEF.is_irrigated_year(act[f"lanid_{y}"].to_numpy())) for y in range(2014, 2021)])
    a = a.merge(w, on=["county", "year"]).rename(columns={"cell_id": "unit"}).reset_index(drop=True)
    a["lema"] = lema(a)

    # (b) WIMAS units
    uy = pd.read_parquet(f"{WIMAS}/wimas_unit_year.parquet")
    uy["county"] = uy.county.astype(str).str.replace(r"\.0$", "", regex=True)
    on = uy.assign(on=uy.acres > 0).pivot_table(index="unit", columns="year", values="on", aggfunc="max")
    act_u = on.index[on[BASE].fillna(False).astype(bool).all(axis=1)]
    counts.append(dict(step="(b) WIMAS units with acres > 0 in each of 2011-2013", n=len(act_u)))
    b = uy[uy.unit.isin(act_u) & uy.year.between(2014, 2023)][["unit", "year", "county", "cell_id", "acres"]].copy()
    b["y"] = 100.0 * (b.acres > 0)
    b = (b.join(abar, on="cell_id").dropna(subset=["Abar"])
          .merge(cells[["cell_id", "x5070", "y5070"]], on="cell_id").merge(w, on=["county", "year"]))
    b = b.reset_index(drop=True)
    b["lema"] = lema(b)
    counts.append(dict(step="(b) ... with thickness and a cell location", n=int(b.unit.nunique())))

    for name, d in (("(a) LANID irrigated, cells active 2011-13", a), ("(b) WIMAS acres reported, units active 2011-13", b)):
        for dcol in ("D", "D_prev"):
            rows.append(fit(d, dcol, name, version="primary" if dcol == "D" else "secondary (previous-year D)"))
    res, ct = pd.DataFrame(rows), pd.DataFrame(counts)
    res.to_csv(f"{OUT}/results.csv", index=False)
    ct.to_csv(f"{OUT}/counts.csv", index=False)
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Extensive-margin model, Kansas (exploratory)", "", __doc__, "", "## Counts", "",
                            ct.to_string(index=False), "", "## Contrasts (percentage points, 20 m vs 70 m per 200 mm)",
                            "", res.round(3).to_string(index=False)]) + "\n")
    print(ct.to_string(index=False))
    print(res.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
