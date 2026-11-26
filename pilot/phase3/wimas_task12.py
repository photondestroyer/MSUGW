"""Task 12 of Next stpes.docx (analysis_plan.md section 10, row of 2026-11-25): irrigated area from reported acres,
by thickness class, beside the irrigation maps. EXPLORATORY (Kansas); descriptive.

WIMAS (wimas_panel.py, every unit-year, flags not applied: the question is whether acres are reported at all):
  active   reported acres > 0 in at least one of 2011-2013
  still    of the active units, reported acres > 0 in at least one of 2021-2023
Maps, for the cells of the clear-link units (Task 0.2 cell shares; irrigated cell-year = share >= D04):
  LANID    irrigated in at least one of 2011-2013, still in at least one of 2018-2020 (its last three years)
  AIM-HPA  irrigated in at least one of 2011-2013, still in at least one of 2015-2017 (its last three years)
Thickness classes: < 30, 30-50, >= 50 m (cell mean 2011-2023, capped 70 m). Shares with 95% intervals clustered by
county (t, G - 1 df); thin minus thick difference with county effects (within-county comparison), county clusters.
Writes pilot/results/complete_round_2026_11/stage2/wimas/task12/{shares.csv,differences.csv,README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.wimas_task12
"""
import os

import numpy as np

from .wimas_panel import OUT as WIMAS

OUT = f"{WIMAS}/task12"
CLASSES = [(-np.inf, 30, "< 30 m"), (30, 50, "30-50 m"), (50, np.inf, ">= 50 m")]


def cls(a):
    out = np.full(len(a), None, object)
    for lo, hi, lab in CLASSES:
        out[(a >= lo) & (a < hi)] = lab
    return out


def share(y, county):
    """Mean of a 0/1 outcome and its county-clustered 95% interval."""
    from ..common import stats
    y = np.asarray(y, float)
    g = np.unique(np.asarray(county), return_inverse=True)[1]
    p, n, G = float(y.mean()), len(y), int(g.max() + 1)
    se = float(np.sqrt(np.sum(np.bincount(g, weights=y - p) ** 2) * G / max(G - 1, 1)) / n)
    lo, hi = stats.ci95(p, se, G)
    return dict(share=p, lo=float(lo), hi=float(hi), n=n, counties=G)


def thin_minus_thick(d, y):
    """Within-county difference, < 30 m minus >= 50 m, county effects, county clusters."""
    from ..common import stats
    s = d[d.cls.isin(["< 30 m", ">= 50 m"])]
    X = (s.cls == "< 30 m").to_numpy(float)
    f = stats.fe_ols(s[y].to_numpy(float), X, fe=[s.county.to_numpy()], cluster=s.county.to_numpy())
    lo, hi = stats.ci95(float(f["beta"][0]), float(f["se"][0]) * float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1))), f["n_clusters"])   # fixest
    lc, hc = stats.ci95(float(f["beta"][0]), float(f["se"][0]), f["n_clusters"])
    return dict(difference=float(f["beta"][0]), lo=float(lo), hi=float(hi), lo_current=float(lc), hi_current=float(hc),
                n=int(f["n"]), counties=int(f["n_clusters"]))


def main():
    import glob
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    os.makedirs(OUT, exist_ok=True)
    uy = pd.read_parquet(f"{WIMAS}/wimas_unit_year.parquet")
    uy = uy[uy.A_cap70_m.notna()]
    pos = uy.assign(on=uy.acres > 0).pivot_table(index="unit", columns="year", values="on", aggfunc="max").fillna(False)
    un = uy.drop_duplicates("unit").set_index("unit")[["county", "cell_id", "clear_link", "A_cap70_m"]]
    un["active"] = pos[[2011, 2012, 2013]].any(axis=1).reindex(un.index).fillna(False)
    un["still"] = pos[[2021, 2022, 2023]].any(axis=1).reindex(un.index).fillna(False)
    un["cls"] = cls(un.A_cap70_m.to_numpy(float))
    un["county"] = un.county.astype(str)
    w = un[un.active].reset_index()
    w["y"] = w.still.astype(float)

    cells = pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"))[-1],
                            columns=["cell_id"] + [f"lanid_{y}" for y in (2011, 2012, 2013, 2018, 2019, 2020)] +
                                    [f"aim_{y}" for y in (2011, 2012, 2013, 2015, 2016, 2017)]).set_index("cell_id")
    irr = lambda c: DEF.is_irrigated_year(cells[c].to_numpy())
    mp = pd.DataFrame(index=cells.index)
    mp["lanid_active"] = irr("lanid_2011") | irr("lanid_2012") | irr("lanid_2013")
    mp["lanid_still"] = irr("lanid_2018") | irr("lanid_2019") | irr("lanid_2020")
    mp["aim_active"] = irr("aim_2011") | irr("aim_2012") | irr("aim_2013")
    mp["aim_still"] = irr("aim_2015") | irr("aim_2016") | irr("aim_2017")
    cl = un[un.clear_link].drop_duplicates("cell_id").join(mp, on="cell_id")   # one row per cell

    rows, diffs = [], []
    series = [("WIMAS reported acres, all units (2011-13 -> 2021-23)", w, "y"),
              ("WIMAS reported acres, clear-link units", w[w.clear_link], "y"),
              ("LANID map, clear-link cells (2011-13 -> 2018-20)",
               cl[cl.lanid_active.astype(bool)].assign(y=lambda x: x.lanid_still.astype(float)), "y"),
              ("AIM-HPA map, clear-link cells (2011-13 -> 2015-17)",
               cl[cl.aim_active.astype(bool)].assign(y=lambda x: x.aim_still.astype(float)), "y")]
    for name, d, y in series:
        d = d[d.cls.notna()]
        for _, _, lab in CLASSES:
            s = d[d.cls == lab]
            rows.append(dict(source=name, thickness_class=lab, **share(s[y], s.county)))
        rows.append(dict(source=name, thickness_class="all", **share(d[y], d.county)))
        diffs.append(dict(source=name, **thin_minus_thick(d, y)))
    sh, df = pd.DataFrame(rows), pd.DataFrame(diffs)
    sh.to_csv(f"{OUT}/shares.csv", index=False)
    df.to_csv(f"{OUT}/differences.csv", index=False)
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Task 12: still irrigating, by thickness class (Kansas, exploratory)", "", __doc__, "",
                            "## Shares still irrigating", "", sh.round(3).to_string(index=False), "",
                            "## Thin (< 30 m) minus thick (>= 50 m), within county", "", df.round(3).to_string(index=False)])
                 + "\n")
    print(sh.round(3).to_string(index=False))
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
