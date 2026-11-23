"""Round 2, Stage 2: the PRIMARY TEST on Kansas 2016-2024 (Next steps.docx; D34, D36). EXPLORATORY in Kansas (the
Kansas result was seen on 17 November); the same test is the confirmatory one in Texas and Nebraska.

Outcome: July + August OpenET ensemble ET (mm) over each cohort cell's baseline-irrigated pixels (pixel_et.py).
Model: cell effects and county-by-year effects; Abar x D; root-zone storage x D; baseline corn years x D; pumping
limit in force (LEMA, D36 provisional), alone and x D; errors clustered by county. D = seasonal deficit (May-Sep
gridMET reference ET minus rain, Task 1.1); Abar = the cell's mean thickness over 2016-2024 (Check 2.4, poor
cell-years left out), capped at 70 m.
Contrast: beta[Abar x D] x (20 - 70) x 200: the July-August ET of a field over 20 m minus one over 70 m, per 200 mm
more seasonal deficit. Expected sign negative. Evidence: a 95% interval excluding zero.
Versions: uncorrected (the test) and corrected for thickness error (spatially correlated per-cell errors, KGS share
0.5, Stage 1); both SE types (current, fixest). Also the test without the LEMA cells, with the sample lost.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.stage2_primary
"""
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "complete_round_2026_11", "stage2", "primary")
CAP_M, A_LO, A_HI, PER_MM = 70.0, 20.0, 70.0, 200.0
LEMAS = [("Sheridan 6", 2013, 9999), ("GMD 4 district-wide", 2018, 9999), ("Wichita County", 2021, 2025)]


def lema_polygons(C):
    import glob
    import geopandas as gpd
    from ..common import io
    sd6 = gpd.read_file(f"{C.PILOT_TEST}/downloaded_2026-11-23/lema/sheridan6_lema.geojson").to_crs(5070)
    gmd = io.vector("gmd").to_crs(5070)
    cty = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/counties/*/counties.gpkg"))[-1]).to_crs(5070)
    return {"Sheridan 6": sd6.union_all(), "GMD 4 district-wide": gmd[gmd.GMD_ID.astype(int) == 4].union_all(),
            "Wichita County": cty[cty.name == "Wichita"].union_all()}


def estimate(d, draws, cellcode, xcol="deficit_season_mm", k=None):
    """The primary model on d (drought term xcol, deficit by default); uncorrected and corrected contrasts, both SE
    types. k: the factor turning beta[Abar x term] into the contrast (default (20 - 70) x 200 mm)."""
    from ..common import stats
    from .stage1 import gram
    D_ = d[xcol].to_numpy(float)
    X = np.column_stack([d.Abar.to_numpy() * D_, d.rzws_mm.to_numpy() * D_, d.corn_years.to_numpy() * D_,
                         d.lema.to_numpy(float), d.lema.to_numpy(float) * D_])
    fe = [d.cell_id.to_numpy(), (d.county.astype(str) + "_" + d.year.astype(str)).to_numpy()]
    f = stats.fe_ols(d.y.to_numpy(float), X, fe=fe, cluster=d.county.to_numpy())
    fx = f["df_resid"] / max(f["n"] - X.shape[1], 1)
    k = (A_LO - A_HI) * PER_MM if k is None else k
    Xw = stats.within(X, fe)
    S = Xw.T @ Xw
    G = gram(D_[:, None], fe, draws[:, cellcode], X.shape[1] - 1)
    M = S - G
    lam = float(np.linalg.eigvalsh((M + M.T) / 2).min())
    Li = np.linalg.pinv(np.linalg.pinv(S) @ M)
    out = []
    for ver, b, V in (("uncorrected", f["beta"], f["cov"]),
                      ("corrected (spatial, share 0.5)", Li @ f["beta"], Li @ f["cov"] @ Li.T)):
        if ver.startswith("corrected") and lam <= 0:
            out.append(dict(version=ver, note="S - G not positive definite"))
            continue
        for se_t, sc in (("current", 1.0), ("fixest", fx)):
            se = float(np.sqrt(max(V[0, 0] * sc, 0))) * abs(k)
            lo, hi = stats.ci95(float(b[0] * k), se, f["n_clusters"])
            out.append(dict(version=ver, se_type=se_t, contrast_mm=float(b[0] * k), se_mm=se, lo_mm=float(lo),
                            hi_mm=float(hi), lema_beta=float(b[3]), lema_x_D_beta=float(b[4]),
                            min_eig_S_minus_G=lam, diagG_over_S=float(G[0, 0] / S[0, 0])))
    return f, out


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
    from .explore_t1_by_month import _Ctx
    from .stage1 import correlated_draws, fit_rho
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen main-mode outputs: run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)
    ctx = _Ctx()
    E = C.ET_ENSEMBLE

    # ══════ STEP P-1  cell-years: outcome, deficit, thickness, controls, LEMA ══════
    px = pd.read_parquet(f"{PX.OUT}/pixel_et_cell_year.parquet")[["cell_id", "year", f"{E}_julaug"]]
    cells = T02.load(ctx.dep("t0_2"), columns=["cell_id", "county", "rzws_mm", "corn_years", "x5070", "y5070", "role"])
    cells = cells[cells.role == "cohort"].copy()
    cells["county"] = cells.county.astype(str)
    w = report.read(ctx.dep("t1_1"), "weather_county_year")[["county", "year", "deficit_season_mm"]]
    w["county"] = w.county.astype(str)
    w["dry_season"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    th = report.read(ctx.dep("c2_4"), "thickness_cell_year")
    th = th[th.year.isin(C.PANEL_YEARS) & ~th.A_poor.astype(bool)]
    cq = th.groupby("cell_id").agg(Abar=("A_m", "mean"), wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                   bse=("base_se_m", "first"))
    cq["Abar"] = cq.Abar.clip(upper=CAP_M)
    d = (px.rename(columns={f"{E}_julaug": "y"}).merge(cells, on="cell_id").merge(cq.reset_index(), on="cell_id")
           .merge(w, on=["county", "year"]))
    d = d[np.isfinite(d[["y", "Abar", "rzws_mm", "corn_years", "deficit_season_mm"]].to_numpy(float)).all(axis=1)]
    d = d.reset_index(drop=True)
    pts = gpd.GeoSeries(gpd.points_from_xy(d.x5070, d.y5070), crs=5070)
    polys = lema_polygons(C)
    d["lema"] = False
    d["lema_any"] = False
    for name, y0, y1 in LEMAS:
        inside = pts.within(polys[name]).to_numpy()
        d["lema_any"] |= inside
        d["lema"] |= inside & (d.year >= y0).to_numpy() & (d.year <= y1).to_numpy()

    # ══════ STEP P-2  thickness-error draws (Stage 1 correlograms, KGS share 0.5) ══════
    cg = pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(OUT)), "stage1", "correlograms.csv"))
    rho_w = fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
    rho_b = fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
    cu = d.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070", "wse", "bse"]].reset_index(drop=True)
    draws = correlated_draws(cu, cu.wse.to_numpy(), cu.bse.to_numpy(), rho_w, rho_b, 50,
                             np.random.default_rng(D.value("D28")["seed"]))
    code = {c: i for i, c in enumerate(cu.cell_id)}

    # ══════ STEP P-3  the test, and the test without LEMA cells ══════
    rows = []
    for sample, s in (("all cohort cells", d), ("without LEMA cells", d[~d.lema_any])):
        s = s.reset_index(drop=True)
        f, res = estimate(s, draws, s.cell_id.map(code).to_numpy())
        meta = dict(sample=sample, outcome="July+August ET, baseline-irrigated pixels, ensemble", years="2016-2024",
                    n=int(f["n"]), cells=int(s.cell_id.nunique()), counties=int(s.county.nunique()),
                    dry_county_years=int(s.loc[s.dry_season, ["county", "year"]].drop_duplicates().shape[0]),
                    clusters=int(f["n_clusters"]), lema_cell_years=int(s.lema.sum()))
        rows += [dict(meta, **r) for r in res]
    res = pd.DataFrame(rows)
    res.to_csv(f"{OUT}/primary_kansas.csv", index=False)
    lost = d[d.lema_any]
    tab = report.md(res[["sample", "version", "se_type", "contrast_mm", "lo_mm", "hi_mm", "n", "cells", "counties",
                         "dry_county_years", "clusters", "lema_cell_years"]].round(2))
    lines = ["# Round 2 primary test, Kansas 2016-2024 (EXPLORATORY)", "", __doc__, "", tab, "",
             f"Cells under 30 m inside a LEMA: {int(d[d.lema_any & (d.Abar < 30)].cell_id.nunique())}. Without LEMA "
             f"cells the sample loses {len(lost)} cell-years ({lost.cell_id.nunique()} cells).", "",
             "LEMA boundaries and dates are provisional (D36). Intervals leave out the differences between ET models "
             "and the error in S; thickness error enters only in the corrected version."]
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
