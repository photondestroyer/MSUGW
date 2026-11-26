"""Pool of the Next stpes.docx primary test (Option A: cohort cells, July + August ensemble ET over baseline-irrigated
pixels, Abar x D with the plan's controls). Per-sample contrasts are the 'Option A (cohort, irrigated pixels)' rows of
secondary_B (uncorrected, fixest SE: Next stpes.docx item 6, 2026-11-26). Pool = inverse-variance mean of Texas, Nebraska and Kansas 2011-2015 (admitted
by the version check, R11), normal 95% interval, Q and I2, as Next stpes.docx and analysis_plan.md section 8 define
it; DerSimonian-Laird random effects beside it (not pre-registered). Kansas 2016-2024 (stage2, exploratory) is listed
and never pooled. Option A has no irrigated term, so REP_DXIRR does not change it; REP_NECSD (Nebraska thickness with
UNL-CSD wells) does, and writes option_A_pool_necsd/.
Run:  python -m pilot.replication.pool_a"""
import os

import numpy as np
import pandas as pd
from scipy import stats as st

RES = os.path.join(os.path.dirname(__file__), "..", "results", "complete_round_2026_11")
SFX = "_necsd" if os.environ.get("REP_NECSD") == "1" else ""
TEST = "Option A (cohort, irrigated pixels)"
Z = 1.959964


def pool(rows):
    w = 1 / rows.se_mm ** 2
    mu = float((w * rows.contrast_mm).sum() / w.sum())
    se = float(np.sqrt(1 / w.sum()))
    Q = float((w * (rows.contrast_mm - mu) ** 2).sum())
    df = len(rows) - 1
    I2 = max(0.0, (Q - df) / Q) if Q > 0 else 0.0
    tau2 = max(0.0, (Q - df) / (w.sum() - (w ** 2).sum() / w.sum()))
    wr = 1 / (rows.se_mm ** 2 + tau2)
    mur, ser = float((wr * rows.contrast_mm).sum() / wr.sum()), float(np.sqrt(1 / wr.sum()))
    return [dict(pool="inverse variance (as defined)", contrast_mm=mu, se_mm=se, lo_mm=mu - Z * se, hi_mm=mu + Z * se,
                 Q=Q, Q_df=df, Q_p=float(st.chi2.sf(Q, df)), I2=I2),
            dict(pool="random effects, DerSimonian-Laird (not pre-registered)", contrast_mm=mur, se_mm=ser,
                 lo_mm=mur - Z * ser, hi_mm=mur + Z * ser, tau2=tau2)]


def main():
    sec = pd.read_csv(f"{RES}/replication/secondary_B{SFX}/results.csv")
    rows = sec[(sec.test == TEST) & (sec.version == "uncorrected") & (sec.se_type == "fixest")].set_index("sample")
    rows = rows.loc[["kansas_2011_2015", "sw_nebraska", "texas_high_plains"]]
    assert rows.se_mm.notna().all() and len(rows) == 3, rows
    corr = sec[(sec.test == TEST) & (sec.version == "corrected (share 0.5)") & (sec.se_type == "fixest")]
    ks = pd.read_csv(f"{RES}/stage2/primary/primary_kansas.csv")
    ks = ks[(ks["sample"] == "all cohort cells") & (ks.version == "uncorrected") & (ks.se_type == "fixest")].iloc[0]
    per = rows.reset_index()[["sample", "contrast_mm", "se_mm", "lo_mm", "hi_mm", "n", "cells", "counties"]]
    per["role"] = "confirmatory, pooled"
    per = pd.concat([per, pd.DataFrame([dict(sample="kansas_2016_2024", contrast_mm=ks.contrast_mm,
                                             se_mm=(ks.hi_mm - ks.lo_mm) / (2 * st.t.ppf(0.975, ks.clusters - 1)),
                                             lo_mm=ks.lo_mm, hi_mm=ks.hi_mm, n=ks.n, cells=ks.cells, counties=ks.counties,
                                             role="exploratory (pilot years), never pooled")])], ignore_index=True)
    pl = pd.DataFrame(pool(rows))
    out = f"{RES}/replication/option_A_pool{SFX}"
    os.makedirs(out, exist_ok=True)
    per.to_csv(f"{out}/samples.csv", index=False)
    pl.to_csv(f"{out}/pool.csv", index=False)
    cshow = corr[["sample", "contrast_mm", "lo_mm", "hi_mm"]] if len(corr) else pd.DataFrame()
    lines = ["# Option A (Next stpes.docx primary) pooled" + (" - Nebraska thickness with UNL-CSD wells" if SFX else ""),
             "", __doc__, "", "## Per sample (mm, 20 m vs 70 m per 200 mm deficit)", "",
             per.round(3).to_string(index=False), "", "## Pool of the three confirmatory samples", "",
             pl.round(3).to_string(index=False), "", "## Corrected for thickness error (share 0.5; size only)", "",
             cshow.round(2).to_string(index=False)]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
