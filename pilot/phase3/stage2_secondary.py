"""Round 2, Stage 2: SECONDARY TESTS on Kansas 2016-2024 (Next steps.docx), labelled as such. EXPLORATORY.

Same model and contrast as the primary test (stage2_primary.estimate: cell and county-by-year effects, Abar x D,
rzws x D, corn years x D, LEMA alone and x D, county clusters; 20 m vs 70 m per 200 mm), changing one thing at a time:
  peak month        ET of the county-year's peak month (June-August, Task 1.1), baseline-irrigated pixels
  whole cell        July + August ET over the whole cell (the frozen et_cell_month), not only irrigated pixels
  each model        July + August ET of each of the six OpenET models, baseline-irrigated pixels
  thermal mean      mean of eeMETRIC, geeSEBAL, SSEBop and DisALEXI July + August ET (all four valid)
  soil moisture     peak-month ET with S of the peak month in place of D: contrast (20 - 70) x (S q10 - median)
  uncapped          the primary test with Abar not capped at 70 m
  rainfed placebo   rainfed cropland cells, whole-cell July + August ET: no effect expected
Uncorrected and corrected (spatial errors, KGS share 0.5) as in the primary test.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.stage2_secondary
"""
import os

import numpy as np

THERMAL = ["eemetric", "geesebal", "ssebop", "disalexi"]


def main():
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from .. import definitions as DEF
    from ..common import report
    from ..core.errors import PipelineStop
    from ..phase0 import t0_2_cells as T02
    from . import pixel_et as PX
    from . import stage2_primary as P
    from .explore_t1_by_month import _Ctx
    from .stage1 import correlated_draws, fit_rho
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen main-mode outputs: run with PILOT_RUN_MODE=main")
    ctx = _Ctx()
    E = C.ET_ENSEMBLE
    out = os.path.join(os.path.dirname(P.OUT), "secondary")
    os.makedirs(out, exist_ok=True)

    # ══════ STEP S-1  cell-years for cohort and rainfed cells ══════
    cells = T02.load(ctx.dep("t0_2"), columns=["cell_id", "county", "rzws_mm", "corn_years", "x5070", "y5070", "role"])
    cells = cells[cells.role.isin(["cohort", "rainfed"])].copy()
    cells["county"] = cells.county.astype(str)
    w = report.read(ctx.dep("t1_1"), "weather_county_year")[["county", "year", "deficit_season_mm", "peak_month"]]
    w["county"] = w.county.astype(str)
    w["dry_season"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(C.PANEL_YEARS) & ~th.A_poor.astype(bool)]
    cq = th.groupby("cell_id").agg(A_raw=("A_m", "mean"), wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                   bse=("base_se_m", "first")).reset_index()
    cq["Abar"] = cq.A_raw.clip(upper=P.CAP_M)
    px = pd.read_parquet(f"{PX.OUT}/pixel_et_cell_year.parquet")
    et = report.read(ctx.dep("et_cells"), "et_cell_month").rename(columns={"cell": "cell_id"})
    wc = et[et.month.isin([7, 8])].groupby(["cell_id", "year"])[E].agg(lambda s: s.sum(min_count=2)).rename("y_whole")
    mk = report.read(ctx.dep("t1_7"), "masks")[["cell_id", "year", "month", "S"]]
    d = (cells.merge(cq, on="cell_id").merge(w, on="county").merge(px, on=["cell_id", "year"], how="left")
              .merge(wc.reset_index(), on=["cell_id", "year"], how="left"))
    d = d[d.year.isin(C.PANEL_YEARS)].copy()
    pm = d.peak_month.astype(int)
    for v in [E] + [f"et_{m}" for m in C.ET_MODELS]:
        d[f"{v}_peak"] = np.select([pm == 6, pm == 7, pm == 8], [d[f"{v}_m6"], d[f"{v}_m7"], d[f"{v}_m8"]], np.nan)
    d = d.merge(mk.rename(columns={"month": "peak_month"}), on=["cell_id", "year", "peak_month"], how="left")
    d["thermal_julaug"] = d[[f"et_{m}_julaug" for m in THERMAL]].mean(axis=1, skipna=False)
    d = d.reset_index(drop=True)
    pts = gpd.GeoSeries(gpd.points_from_xy(d.x5070, d.y5070), crs=5070)
    polys = P.lema_polygons(C)
    d["lema"], d["lema_any"] = False, False
    for name, y0, y1 in P.LEMAS:
        inside = pts.within(polys[name]).to_numpy()
        d["lema_any"] |= inside
        d["lema"] |= inside & (d.year >= y0).to_numpy() & (d.year <= y1).to_numpy()

    # ══════ STEP S-2  thickness-error draws for every cell in use ══════
    cg = pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(P.OUT)), "stage1", "correlograms.csv"))
    rho_w = fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
    rho_b = fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
    cu = d.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070", "wse", "bse"]].reset_index(drop=True)
    draws = correlated_draws(cu, cu.wse.to_numpy(), cu.bse.to_numpy(), rho_w, rho_b, 50,
                             np.random.default_rng(D.value("D28")["seed"]))
    code = {c: i for i, c in enumerate(cu.cell_id)}

    # ══════ STEP S-3  the secondary tests ══════
    co, rf = d[d.role == "cohort"], d[d.role == "rainfed"]
    specs = [("peak month (ensemble)", co, f"{E}_peak", "deficit_season_mm", False),
             ("whole cell July+August (ensemble)", co, "y_whole", "deficit_season_mm", False),
             ("thermal mean July+August", co, "thermal_julaug", "deficit_season_mm", False)]
    specs += [(f"model {m} July+August", co, f"et_{m}_julaug", "deficit_season_mm", False) for m in C.ET_MODELS]
    specs += [("soil-moisture contrast (peak month, S)", co, f"{E}_peak", "S", False),
              ("uncapped thickness (primary outcome)", co, f"{E}_julaug", "deficit_season_mm", True),
              ("rainfed placebo (whole cell July+August)", rf, "y_whole", "deficit_season_mm", False)]
    rows = []
    for name, s, ycol, xcol, uncapped in specs:
        s = s.assign(y=s[ycol], Abar=s.A_raw if uncapped else s.Abar)
        s = s[np.isfinite(s[["y", "Abar", "rzws_mm", "corn_years", xcol]].to_numpy(float)).all(axis=1)]
        s = s.reset_index(drop=True)
        k = None
        if xcol == "S":
            q10, med = np.quantile(s.S, [0.1, 0.5])
            k = (P.A_LO - P.A_HI) * (q10 - med)
        f, res = P.estimate(s, draws, s.cell_id.map(code).to_numpy(), xcol=xcol, k=k)
        meta = dict(test=name, n=int(f["n"]), cells=int(s.cell_id.nunique()), counties=int(s.county.nunique()),
                    years="2016-2024", dry_county_years=int(s.loc[s.dry_season, ["county", "year"]].drop_duplicates()
                                                            .shape[0]), clusters=int(f["n_clusters"]))
        rows += [dict(meta, **r) for r in res]
        print("done:", name, flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(f"{out}/secondary_kansas.csv", index=False)
    tab = res[res.se_type.eq("current") | res.se_type.isna()][["test", "version", "contrast_mm", "lo_mm", "hi_mm",
                                                              "n", "cells", "counties", "diagG_over_S"]].round(2)
    lines = ["# Round 2 secondary tests, Kansas 2016-2024 (EXPLORATORY; labelled secondary)", "", __doc__, "",
             report.md(tab), "", "LEMA boundaries and dates as D36. Intervals leave out the differences between ET "
             "models (shown model by model) and the error in S; fixest SEs are in secondary_kansas.csv."]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(report.md(tab))


if __name__ == "__main__":
    main()
