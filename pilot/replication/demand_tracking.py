"""Demand-tracking slope by thickness, after Zhang et al. (2026) (analysis_plan.md section 10, row of 2026-11-25).
EXPLORATORY in every sample (not a registered test).

Per cohort and rainfed cell: slope of the deseasonalised May-September monthly whole-cell ensemble ET anomaly (cell x
calendar-month mean removed) on the county gridMET grass reference-ET anomaly (county x calendar-month mean
removed); cells with >= 20 valid months. Across cells: slope on Abar x Irr, Abar and Irr with county effects, county
clusters (t, G - 1); contrast (20 - 70) x beta[Abar x Irr] = how much less (negative) a 20 m irrigated field's ET
follows demand than a 70 m one's, beyond the same difference among rainfed fields; slope units mm ET per mm ETo.
Also mean slope by thickness class (< 30, 30-50, >= 50 m) and role.
Samples: Kansas 2011-2015, SW Nebraska, Texas High Plains, Kansas 2016-2024 (Abar and roles from primary_b.design).
Writes pilot/results/complete_round_2026_11/replication/demand_tracking/{contrasts.csv,by_class.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.demand_tracking
"""
import os

import numpy as np

from . import primary_b as PB

SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains", "kansas_2016_2024"]
MIN_MONTHS = 20


def eto_monthly(sample):
    import glob
    import pandas as pd
    from .. import config as C
    p = (sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t1_1/*/weather_county_month.parquet"), key=os.path.getmtime)[-1]
         if sample == "kansas_2016_2024" else f"{C.LOCAL_OUT}/_main/replication/{sample}/monthly/weather_county_month.parquet")
    w = pd.read_parquet(p)[["county", "year", "month", "eto_mm"]]
    w["county"] = w.county.astype(str)
    return w


def slopes(et, eto):
    """Per-cell OLS slope of ET anomaly on ETo anomaly (both deseasonalised); n valid months."""
    d = et.merge(eto, on=["county", "year", "month"])
    d = d[np.isfinite(d[["et", "eto_mm"]].to_numpy(float)).all(axis=1)].copy()
    d["a_et"] = d.et - d.groupby(["cell_id", "month"]).et.transform("mean")
    d["a_o"] = d.eto_mm - d.groupby(["county", "month"]).eto_mm.transform("mean")
    g = d.assign(xy=d.a_et * d.a_o, xx=d.a_o ** 2).groupby("cell_id").agg(xy=("xy", "sum"), xx=("xx", "sum"),
                                                                           n=("et", "size"))
    g["slope"] = g.xy / g.xx
    return g[g.n >= MIN_MONTHS][["slope", "n"]]


def main():
    import pandas as pd
    from .. import config as C
    from ..common import stats
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/demand_tracking"
    os.makedirs(out, exist_ok=True)
    E = C.ET_ENSEMBLE
    con, cls = [], []
    for sample in SAMPLES:
        cy = PB.design(sample, require_y=False)
        cell = cy.drop_duplicates("cell_id")[["cell_id", "county", "irr", "Abar"]]
        et = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/et_cell_month.parquet",
                             columns=["cell_id", "year", "month", f"{E}_all"]).rename(columns={f"{E}_all": "et"})
        et = et[et.month.between(5, 9)].merge(cell[["cell_id", "county"]], on="cell_id")
        s = cell.join(slopes(et, eto_monthly(sample)), on="cell_id", how="inner").reset_index(drop=True)
        A, I = s.Abar.to_numpy(float), s.irr.to_numpy(float)
        f = stats.fe_ols(s.slope.to_numpy(float), np.column_stack([A * I, A, I]), fe=[s.county.to_numpy()],
                         cluster=s.county.to_numpy())
        k = PB.A_LO - PB.A_HI
        se_c = float(f["se"][0]) * abs(k)
        se = se_c * float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1)))                       # fixest headline, current beside (2026-11-26)
        lo, hi = stats.ci95(float(f["beta"][0] * k), se, f["n_clusters"])
        lc, hc = stats.ci95(float(f["beta"][0] * k), se_c, f["n_clusters"])
        con.append(dict(sample=sample, contrast=float(f["beta"][0] * k), se=se, lo=float(lo), hi=float(hi),
                        lo_current=float(lc), hi_current=float(hc),
                        mean_slope_cohort=float(s.slope[I > 0].mean()), mean_slope_rainfed=float(s.slope[I == 0].mean()),
                        cohort_cells=int((I > 0).sum()), rainfed_cells=int((I == 0).sum()), counties=int(f["n_clusters"]),
                        median_months=float(s.n.median())))
        s["cls"] = pd.cut(s.Abar, [-np.inf, 30, 50, np.inf], right=False, labels=["< 30 m", "30-50 m", ">= 50 m"])
        for (r, c), g in s.groupby(["irr", "cls"], observed=True):
            cls.append(dict(sample=sample, role="cohort" if r > 0 else "rainfed", thickness_class=str(c),
                            mean_slope=float(g.slope.mean()), cells=len(g)))
        print(sample, "done", flush=True)
    con, cls = pd.DataFrame(con), pd.DataFrame(cls)
    con.to_csv(f"{out}/contrasts.csv", index=False)
    cls.to_csv(f"{out}/by_class.csv", index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Demand-tracking slope by thickness (exploratory)", "", __doc__, "",
                            con.round(4).to_string(index=False), "", cls.round(3).to_string(index=False)]) + "\n")
    print(con.round(4).to_string(index=False))
    print(cls.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
