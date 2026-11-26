"""Like-for-like Ott check, Kansas (analysis_plan.md section 10, row of 2026-11-25). EXPLORATORY.

Units: the clear-link WIMAS units in cohort cells, clean unit-years 2016-2023 (wimas_models matched_unit_year).
ET: May-September ensemble ET over baseline-irrigated pixels (rep_et kansas_2016_2024 with May and September added),
all five months valid. Effective rain per month, simplified USDA-SCS (FAO CROPWAT), chosen by the analyst:
Pe = P (125 - 0.2 P) / 125 for P < 250 mm, else 125 + 0.1 P; county gridMET monthly rain, summed May-September.
Net ET = ET - Pe. Ott's rule: unit-years with applied depth below 0.7 or above 1.5 times Net ET removed.
Fits of applied depth on Net ET (OLS with intercept; county-clustered intervals), all unit-years and after the
rule; implied efficiency = mean Net ET / mean applied depth. Also shown, step by step, how the June-August,
all-rain fit of the first check moves to this one.
Writes pilot/results/complete_round_2026_11/stage2/wimas/ott_check/{fits.csv,README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.ott_check
"""
import os

import numpy as np

from .wimas_panel import OUT as WIMAS

OUT = f"{WIMAS}/ott_check"


def pe_usda_scs(p):
    """Monthly effective rain (mm), simplified USDA-SCS as in FAO CROPWAT."""
    p = np.asarray(p, float)
    return np.where(p < 250.0, p * (125.0 - 0.2 * p) / 125.0, 125.0 + 0.1 * p)


assert np.allclose(pe_usda_scs([0, 100, 250, 300]), [0, 84, 150, 155])


def ols(y, x, county, label, **meta):
    from ..common import stats
    f = stats.fe_ols(y, x, fe=[], cluster=county)
    b, se = float(f["beta"][0]), float(f["se"][0])
    lo, hi = stats.ci95(b, se, f["n_clusters"])
    r2 = 1 - float(np.sum(f["resid"] ** 2) / np.sum((y - y.mean()) ** 2))
    return dict(fit=label, slope=b, lo=float(lo), hi=float(hi), intercept_mm=float(y.mean() - b * x.mean()), r2=r2,
                implied_efficiency=float(x.mean() / y.mean()), n=int(f["n"]), counties=int(f["n_clusters"]), **meta)


def main():
    import glob
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)
    E = C.ET_ENSEMBLE
    m = pd.read_parquet(f"{WIMAS}/models/matched_unit_year.parquet")
    et = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/kansas_2016_2024/et_cell_month.parquet",
                         columns=["cell_id", "year", "month", f"{E}_irr"])
    et = et.pivot_table(index=["cell_id", "year"], columns="month", values=f"{E}_irr")
    et["et_ms_mm"] = et[[5, 6, 7, 8, 9]].sum(axis=1, min_count=5)
    wm = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t1_1/*/weather_county_month.parquet"),
                                key=os.path.getmtime)[-1])
    wm["county"] = wm.county.astype(str)
    wm["pe_mm"] = pe_usda_scs(wm.p_mm)
    pw = wm.groupby(["county", "year"]).agg(p_ms_mm=("p_mm", lambda s: s.sum(min_count=5)),
                                            pe_ms_mm=("pe_mm", lambda s: s.sum(min_count=5)))
    d = m.merge(et[["et_ms_mm"]].reset_index(), on=["cell_id", "year"]).merge(pw.reset_index(), on=["county", "year"])
    n0 = len(d)
    d = d[np.isfinite(d[["et_ms_mm", "pe_ms_mm", "depth_mm"]].to_numpy(float)).all(axis=1)].reset_index(drop=True)
    d["net_ms_mm"] = d.et_ms_mm - d.pe_ms_mm
    ratio = d.depth_mm / d.net_ms_mm
    keep = (d.net_ms_mm > 0) & (ratio >= 0.7) & (ratio <= 1.5)
    y, c = d.depth_mm.to_numpy(float), d.county.to_numpy()
    rows = [ols(y, d.net_et_mm.to_numpy(float), c, "step 0: June-August ET minus all rain (first check)"),
            ols(y, (d.et_ms_mm - d.p_ms_mm).to_numpy(float), c, "step 1: May-September ET minus all rain"),
            ols(y, d.net_ms_mm.to_numpy(float), c, "step 2: May-September ET minus USDA-SCS effective rain (all)"),
            ols(y[keep.to_numpy()], d.net_ms_mm.to_numpy(float)[keep.to_numpy()], c[keep.to_numpy()],
                "step 3: as step 2, after Ott's 70-150% rule")]
    res = pd.DataFrame(rows)
    res["unit_years_removed_by_rule"] = [0, 0, 0, int((~keep).sum())]
    res["share_removed"] = [0, 0, 0, float((~keep).mean())]
    res.to_csv(f"{OUT}/fits.csv", index=False)
    lines = ["# Like-for-like Ott check, Kansas (exploratory)", "", __doc__, "",
             f"Unit-years: {n0} matched; {len(d)} with all five months of ET and rain; units {d.unit.nunique()}.", "",
             res.round(3).to_string(index=False), "",
             f"Mean May-September ET {d.et_ms_mm.mean():.0f} mm, rain {d.p_ms_mm.mean():.0f} mm, effective rain "
             f"{d.pe_ms_mm.mean():.0f} mm, Net ET {d.net_ms_mm.mean():.0f} mm, applied depth {d.depth_mm.mean():.0f} mm."]
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
