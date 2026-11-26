"""Year-to-year thin-to-thick gap, all four samples (analysis_plan.md section 10, row of 2026-11-25; Next stpes.docx
task 7 carried to the replication samples). EXPLORATORY.

Outcome W (July-August whole-cell ensemble ET) as cell anomalies (each cell's own mean removed). Thickness thirds cut
on cohort uncapped thickness A_raw (tertiles), the same cuts for rainfed cells. Per year:
  cohort        thin minus thick, cohort cells (Stage 1 form: no fixed effects, county clusters)
  beyond rainfed  anomaly on thin x Irr, thin and Irr, county effects, county clusters: the thin x Irr coefficient
Across years: OLS of each yearly gap on the year's mean seasonal deficit (counties with cohort cells), slope per
200 mm, t(years - 2) interval.
Writes pilot/results/complete_round_2026_11/replication/yearly_gap/{yearly.csv,trend.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.yearly_gap
"""
import os

import numpy as np

from . import primary_b as PB

SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains", "kansas_2016_2024"]


def trend(x, y):
    """OLS slope of y on x per 200 mm and its t(n-2) 95% interval."""
    from scipy import stats as st
    r = st.linregress(x, y)
    q = st.t.ppf(0.975, len(x) - 2)
    return dict(slope_per_200mm=200 * r.slope, lo=200 * (r.slope - q * r.stderr), hi=200 * (r.slope + q * r.stderr),
                years=len(x), r=r.rvalue)


def main():
    import pandas as pd
    from .. import config as C
    from ..common import stats
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/yearly_gap"
    os.makedirs(out, exist_ok=True)
    yr, tr = [], []
    for sample in SAMPLES:
        d = PB.design(sample)
        d["anom"] = d.y - d.groupby("cell_id").y.transform("mean")
        # uncapped A: capped Abar ties both cut points at 70 m in Nebraska (as Figure 9)
        q1, q2 = np.quantile(d[d.irr > 0].drop_duplicates("cell_id").A_raw, [1 / 3, 2 / 3])
        assert q1 < q2, (sample, q1, q2)
        d["third"] = np.where(d.A_raw <= q1, "thin", np.where(d.A_raw > q2, "thick", "middle"))
        s = d[d.third != "middle"]
        for y, g in s.groupby("year"):
            co = g[g.irr > 0]
            f1 = stats.fe_ols(co.anom.to_numpy(), (co.third == "thin").to_numpy(float), cluster=co.county.to_numpy())
            T, I = (g.third == "thin").to_numpy(float), g.irr.to_numpy(float)
            f2 = stats.fe_ols(g.anom.to_numpy(), np.column_stack([T * I, T, I]), fe=[g.county.to_numpy()],
                              cluster=g.county.to_numpy())
            row = dict(sample=sample, year=int(y), thirds_cut_m=f"{q1:.1f} / {q2:.1f}",
                       deficit_mm=float(co.drop_duplicates("county").deficit_season_mm.mean()),
                       counties=int(f2["n_clusters"]), cohort_cells=int(co.cell_id.nunique()))
            for k, f in (("cohort", f1), ("beyond_rainfed", f2)):
                sc = float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1))) if k == "beyond_rainfed" else 1.0   # fixest: county effects nested (f1 has none)
                lo, hi = stats.ci95(float(f["beta"][0]), float(f["se"][0]) * sc, f["n_clusters"])
                row.update({f"{k}_gap_mm": float(f["beta"][0]), f"{k}_lo": float(lo), f"{k}_hi": float(hi)})
            yr.append(row)
        g = pd.DataFrame([r for r in yr if r["sample"] == sample])
        for k in ("cohort", "beyond_rainfed"):
            tr.append(dict(sample=sample, gap=k, **trend(g.deficit_mm.to_numpy(), g[f"{k}_gap_mm"].to_numpy())))
        print(sample, "done", flush=True)
    yr, tr = pd.DataFrame(yr), pd.DataFrame(tr)
    yr.to_csv(f"{out}/yearly.csv", index=False)
    tr.to_csv(f"{out}/trend.csv", index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Year-to-year thin-to-thick gap (exploratory)", "", __doc__, "", "## Trend across years", "",
                            tr.round(2).to_string(index=False), "", "## By year", "", yr.round(2).to_string(index=False)])
                 + "\n")
    print(tr.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
