"""Soil-moisture contrast, Texas and Nebraska (registered secondary test, analysis_plan.md section 6; run 2026-11-25,
after the results, row of that date in section 10).

Option B form (primary_b.fit): cohort and rainfed cell-years; outcome = whole-cell ensemble ET of the county-year's
peak month (June-August, largest deficit; secondary_b.peak_month); S of that peak month (rep_monthly county_month_S,
supported months only) in place of D in every drought term. REP_DXIRR=1 adds S x Irr (the completed model).
Contrast: beta[Abar x S x Irr] x (20 - 70) x (S 10th percentile - median), percentiles over the sample's county-years
with valid peak-month S. Expected sign negative (a thin irrigated field loses more ET than a thick one when the region
is dry, beyond the rainfed difference). Uncorrected; rows without valid S left out and counted.
Writes pilot/results/complete_round_2026_11/replication/sm_contrast{_dxirr}/{results.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB [REP_DXIRR=1] python -m pilot.replication.sm_contrast
"""
import os

import numpy as np

from . import primary_b as PB
from .secondary_b import peak_month

SAMPLES = ["sw_nebraska", "texas_high_plains"]


def main():
    import pandas as pd
    from .. import config as C
    from ..common import stats
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/sm_contrast{'_dxirr' if PB.DXIRR else ''}"
    os.makedirs(out, exist_ok=True)
    E = C.ET_ENSEMBLE
    rows = []
    for sample in SAMPLES:
        d = PB.design(sample, et_cols=[f"{E}_all_m6", f"{E}_all_m7", f"{E}_all_m8"], require_y=False)
        d = d.merge(peak_month(sample, d), on=["county", "year"], how="left")
        pm = d.peak_month.fillna(0).astype(int).to_numpy()
        d["y"] = np.select([pm == 6, pm == 7, pm == 8], [d[f"{E}_all_m6"], d[f"{E}_all_m7"], d[f"{E}_all_m8"]], np.nan)
        S = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/monthly/county_month_S.parquet")
        S = S[S.S_valid.astype(bool)].assign(county=lambda x: x.county.astype(str))
        d = d.merge(S[["county", "year", "month", "S"]].rename(columns={"month": "peak_month"}),
                    on=["county", "year", "peak_month"], how="left")
        n0 = int(np.isfinite(d.y).sum())
        d = d[np.isfinite(d[["y", "S"]].to_numpy(float)).all(axis=1)].reset_index(drop=True)
        d["deficit_season_mm"] = d.S                       # S stands in for D in every drought term of X_of
        cy = d.drop_duplicates(["county", "year"]).S.to_numpy(float)
        q10, q50 = np.quantile(cy, [0.10, 0.50])
        f, X, names, fe, keep = PB.fit(d)
        k = (PB.A_LO - PB.A_HI) * (q10 - q50)
        fx = f["df_resid"] / max(f["n"] - len(f["beta"]), 1)
        for se_t, sc in (("current", 1.0), ("fixest", fx)):
            se = float(np.sqrt(max(f["cov"][0, 0] * sc, 0))) * abs(k)
            lo, hi = stats.ci95(float(f["beta"][0] * k), se, f["n_clusters"])
            rows.append(dict(sample=sample, model="completed (+ S x Irr)" if PB.DXIRR else "as registered",
                             se_type=se_t, contrast_mm=float(f["beta"][0] * k), se_mm=se, lo_mm=float(lo),
                             hi_mm=float(hi), S_q10=float(q10), S_median=float(q50), n=int(f["n"]),
                             rows_without_valid_S=n0 - len(d), cells=int(d.cell_id.nunique()),
                             cohort_cells=int(d[d.irr > 0].cell_id.nunique()),
                             rainfed_cells=int(d[d.irr == 0].cell_id.nunique()), counties=int(f["n_clusters"]),
                             county_years=len(cy), terms=";".join(names)))
        print(sample, "done", flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(f"{out}/results.csv", index=False)
    show = res[res.se_type == "current"][["sample", "model", "contrast_mm", "lo_mm", "hi_mm", "S_q10", "S_median", "n",
                                          "rows_without_valid_S", "cohort_cells", "rainfed_cells", "counties",
                                          "county_years"]]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Soil-moisture contrast (secondary), Texas and Nebraska", "", __doc__, "",
                            show.round(3).to_string(index=False), "",
                            "fixest-type SEs in results.csv. S is a standardised anomaly (no units); the contrast is "
                            "in mm of peak-month ET."]) + "\n")
    print(show.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
