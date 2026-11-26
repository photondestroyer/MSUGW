"""Contribution of factors to the drought sensitivity of irrigated ET, linear and non-linear (analysis_plan.md
section 10, row of 2026-11-25; after Lamb et al. 2021). EXPLORATORY and descriptive: importance is association.

Outcome per cohort cell: drought sensitivity = within-cell OLS slope of July-August whole-cell ensemble ET on the
county seasonal deficit, mm per 100 mm (cells with >= 4 valid years).
Factors: thickness (uncapped), depth to water (land surface minus mean water table), root-zone storage, corn years,
irrigated years (baseline), irrigated fraction of the cell, the county's mean seasonal deficit, share of years under a
pumping limit, and the county's mean rainfed sensitivity (the place effect). A factor constant in a sample is left out.
Linear: OLS on standardised factors (county-clustered intervals) and the LMG (Shapley) split of R2.
Non-linear: HistGradientBoostingRegressor (defaults, random_state = D28 seed); out-of-fold R2 over 5 county-grouped
folds (linear OLS on the same folds beside it); permutation importance on the held-out folds (drop in R2, 5
repeats, averaged over folds); partial dependence of sensitivity on thickness (full-data model).
Writes pilot/results/complete_round_2026_11/replication/factor_importance/{linear,nonlinear,skill,pdp}.csv, README.md.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.factor_importance
"""
import itertools
import math
import os

import numpy as np

from . import primary_b as PB

SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains", "kansas_2016_2024"]
FACTORS = ["thickness_m", "depth_to_water_m", "rzws_mm", "corn_years", "irr_years", "irrigated_fraction",
           "county_mean_deficit_mm", "limit_share", "rainfed_sensitivity_county"]


def r2_ols(X, y):
    Z = np.column_stack([np.ones(len(y)), X]) if X.shape[1] else np.ones((len(y), 1))
    e = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    return 1 - float(e @ e) / float(((y - y.mean()) ** 2).sum())


def lmg(X, y):
    """Shapley (LMG) split of the OLS R2 over the columns of X; exact over all subsets."""
    p = X.shape[1]
    r2 = {s: r2_ols(X[:, list(s)], y) for k in range(p + 1) for s in itertools.combinations(range(p), k)}
    out = np.zeros(p)
    for j in range(p):
        for s, v in r2.items():
            if j in s:
                continue
            w = math.factorial(len(s)) * math.factorial(p - len(s) - 1) / math.factorial(p)
            out[j] += w * (r2[tuple(sorted(s + (j,)))] - v)
    return out


_rs = np.random.default_rng(0)
_X = _rs.normal(size=(300, 3))
_y = _X @ [1.0, 0.5, 0.0] + _rs.normal(size=300)
assert np.isclose(lmg(_X, _y).sum(), r2_ols(_X, _y))           # shares add up to the full R2


def sensitivity(d):
    """Within-cell slope of y on deficit, per 100 mm; cells with >= 4 valid years."""
    g = d.assign(dy=d.y - d.groupby("cell_id").y.transform("mean"),
                 dx=d.deficit_season_mm - d.groupby("cell_id").deficit_season_mm.transform("mean"))
    s = g.assign(xy=g.dx * g.dy, xx=g.dx ** 2).groupby("cell_id").agg(xy=("xy", "sum"), xx=("xx", "sum"),
                                                                       n=("y", "size"))
    s = s[(s.n >= 4) & (s.xx > 0)]
    return (100 * s.xy / s.xx).rename("sens")


def table(sample):
    import glob
    import pandas as pd
    from .. import config as C
    big = f"{C.LOCAL_OUT}/_main/replication/{sample}"
    d = PB.design(sample, et_cols=["npx_irr_m7", "npx_all_m7"])
    d["frac"] = d.npx_irr_m7 / d.npx_all_m7
    cells = pd.read_parquet(f"{big}/cells.parquet")
    if "land_m" not in cells:                                      # Kansas 2011-15: the Task 0.2 cell table has it
        t02 = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"))[-1],
                              columns=["cell_id", "land_m"])
        cells = cells.merge(t02, on="cell_id", how="left")
    th = pd.read_parquet(f"{big}/thickness_cell_year.parquet")
    th = th[~th.A_poor.astype(bool)].groupby("cell_id").wte_m.mean()
    sens = sensitivity(d)
    c = d.groupby("cell_id").agg(county=("county", "first"), irr=("irr", "first"), thickness_m=("A_raw", "first"),
                                 rzws_mm=("rzws_mm", "first"), corn_years=("corn_years", "first"),
                                 irrigated_fraction=("frac", "mean"), limit_share=("limit", "mean"))
    c = c.join(sens, how="inner").join(cells.set_index("cell_id")[["land_m", "irr_years"]]).join(th)
    c["depth_to_water_m"] = c.land_m - c.wte_m
    cmd = d.drop_duplicates(["county", "year"]).groupby("county").deficit_season_mm.mean()
    c["county_mean_deficit_mm"] = c.county.map(cmd)
    c["rainfed_sensitivity_county"] = c.county.map(c[c.irr == 0].groupby("county").sens.mean())
    co = c[c.irr > 0].dropna(subset=FACTORS + ["sens"])
    return co[[f for f in FACTORS if co[f].std() > 0]].astype(float), co.sens.to_numpy(float), co.county.to_numpy()


def main():
    import pandas as pd
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.inspection import partial_dependence, permutation_importance
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import r2_score
    from sklearn.model_selection import GroupKFold
    from .. import config as C
    from .. import decisions as D
    from ..common import stats
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/factor_importance"
    os.makedirs(out, exist_ok=True)
    seed = D.value("D28")["seed"]
    lin, nl, sk, pdp = [], [], [], []
    for sample in SAMPLES:
        X, y, county = table(sample)
        names = list(X.columns)
        Z = ((X - X.mean()) / X.std()).to_numpy()
        f = stats.fe_ols(y, Z, fe=[], cluster=county)
        sh = lmg(Z, y)
        for j, n in enumerate(names):
            lo, hi = stats.ci95(float(f["beta"][j]), float(f["se"][j]), f["n_clusters"])
            lin.append(dict(sample=sample, factor=n, std_beta=float(f["beta"][j]), lo=float(lo), hi=float(hi),
                            lmg_r2=float(sh[j]), lmg_share=float(sh[j] / sh.sum())))
        oof_g, oof_l, imp = np.zeros(len(y)), np.zeros(len(y)), np.zeros(len(names))
        for tr, te in GroupKFold(5).split(X, y, county):
            m = HistGradientBoostingRegressor(random_state=seed).fit(X.iloc[tr], y[tr])
            oof_g[te] = m.predict(X.iloc[te])
            oof_l[te] = LinearRegression().fit(X.iloc[tr], y[tr]).predict(X.iloc[te])
            pi = permutation_importance(m, X.iloc[te], y[te], scoring="r2", n_repeats=5, random_state=seed)
            imp += pi.importances_mean / 5
        for j, n in enumerate(names):
            nl.append(dict(sample=sample, factor=n, permutation_importance_r2=float(imp[j])))
        sk.append(dict(sample=sample, cells=len(y), counties=int(len(set(county))), mean_sensitivity=float(y.mean()),
                       r2_linear_in_sample=float(r2_ols(Z, y)), r2_linear_oof=float(r2_score(y, oof_l)),
                       r2_boosting_oof=float(r2_score(y, oof_g))))
        full = HistGradientBoostingRegressor(random_state=seed).fit(X, y)
        pd_ = partial_dependence(full, X, [names.index("thickness_m")], grid_resolution=20)
        pdp += [dict(sample=sample, thickness_m=float(g), sensitivity=float(v))
                for g, v in zip(pd_["grid_values"][0], pd_["average"][0])]
        print(sample, "done", flush=True)
    lin, nl, sk, pdp = (pd.DataFrame(t) for t in (lin, nl, sk, pdp))
    for t, n in ((lin, "linear"), (nl, "nonlinear"), (sk, "skill"), (pdp, "pdp")):
        t.to_csv(f"{out}/{n}.csv", index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Contribution of factors to drought sensitivity (exploratory)", "", __doc__, "",
                            "## Skill", "", sk.round(3).to_string(index=False), "", "## Linear", "",
                            lin.round(3).to_string(index=False), "", "## Non-linear", "", nl.round(4).to_string(index=False)])
                 + "\n")
    print(sk.round(3).to_string(index=False))
    print(lin.merge(nl, on=["sample", "factor"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
