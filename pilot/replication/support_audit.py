"""Task 2 supporting evidence of 06_Aquifer Thickness and Evapotranspiration_Nov27.docx: audit of the Kansas
retention/prevalence and WIMAS results. EXPLORATORY (analysis_plan.md section 10, row of 2026-11-30).

Document rules checked: explicit populations, endpoints and cell/unit denominators; selected cohort shares are not
cropland-area fractions; WIMAS linkage verified; reported zeros kept in withdrawal/acreage models and missing reports
left missing; applied depth = withdrawal / that year's positive reported acres x 304.8 mm (undefined at zero acres);
diversion-point screening does not verify place of use; pumping-ET associations exploratory.
WIMAS task 11 models refitted (phase3.wimas_models.contrast, unchanged) under two zero rules:
  zeros kept     (Nov27 rule) a reported 0 acre-feet / 0 acres stays in the withdrawal and acres-share models;
                 depth defined only where acres > 0 (0 af on positive acres -> depth 0); depth > 1000 mm screened
  zeros dropped  (the 2026-11-25 run) every flagged unit-year left out
The KGS points-of-diversion table has no blanks (every point-year holds a number), so a reported zero cannot be told
from a missing report there; "zeros kept" assumes every 0 is a reported zero (Kansas requires annual water-use reports).
Linkage: wimas_panel counts, an aquifer-wide check of reported acres against the linked quarter section's area, and
the verdicts of the 50-unit hand check (phase3/wimas_check50.py) when present.
Writes pilot/results/nov27_plan/task2_support/{wimas_zero_rule.csv, linkage.csv, populations.csv, README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.support_audit
"""
import glob
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "nov27_plan",
                   "task2_support")
RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
ACRES_PER_HA = 2.471054


def cells_t02(cols):
    import pandas as pd
    from .. import config as C
    return pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"), key=os.path.getmtime)[-1],
                           columns=cols)


def panel(rule):
    """The wimas_models STEP M-1 panel under one zero rule (thickness, cells, deficit, dry, LEMA)."""
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import definitions as DEF
    from ..phase3.explore_t1_by_month import _Ctx
    from ..phase3.extensive_margin_2011_2020 import season_deficit
    from ..phase3.stage2_primary import LEMAS, lema_polygons
    from ..phase3.wimas_panel import OUT as WIMAS, YEARS
    u = pd.read_parquet(f"{WIMAS}/wimas_unit_year.parquet")
    flags = [c for c in u if c.startswith("flag_")]
    if rule == "zeros dropped":
        u = u[~u[flags].any(axis=1)].copy()
    else:
        u = u[~u.flag_missing].copy()
        u.loc[u.flag_depth_gt_1000, "depth_mm"] = np.nan          # implausible depth screened for the depth model only
    u = u[u.A_cap70_m.notna()].merge(cells_t02(["cell_id", "role", "x5070", "y5070"]), on="cell_id", how="inner")
    w = season_deficit(_Ctx(), YEARS)
    w["county"] = w.county.astype(str)
    w["dry"] = DEF.season_dry(w.deficit_season_mm.to_numpy())[0]
    u["county"] = u.county.astype(str).str.replace(r"\.0$", "", regex=True)
    u = u.merge(w[["county", "year", "deficit_season_mm", "dry"]], on=["county", "year"]).rename(
        columns={"deficit_season_mm": "D", "A_cap70_m": "Abar"})
    polys = lema_polygons(C)
    pts = gpd.GeoSeries(gpd.points_from_xy(u.x5070, u.y5070), crs=5070)
    u["lema"] = False
    for name, y0, y1 in LEMAS:
        u["lema"] |= pts.within(polys[name]).to_numpy() & (u.year >= y0).to_numpy() & (u.year <= y1).to_numpy()
    return u.reset_index(drop=True)


def zero_rule_models():
    import pandas as pd
    from ..phase3.wimas_models import contrast
    rows = []
    for rule in ("zeros kept", "zeros dropped"):
        u = panel(rule)
        for samp, s in (("all units", u), ("corn units", u[u.corn_unit])):
            for y in ("acres_share", "af", "depth_mm"):
                r = contrast(s, y, "(a) task 11", sample=samp)
                rows.append(dict(r, zero_rule=rule, zero_unit_years=int((s[y] == 0).sum())))
        print(rule, "done", flush=True)
    return pd.DataFrame(rows)


def linkage():
    """Panel counts, clear-link units' reported acres against their quarter section, and the 50-unit check."""
    import pandas as pd
    from ..phase3.wimas_panel import OUT as WIMAS
    counts = pd.read_csv(f"{WIMAS}/wimas_counts.csv")
    uc = pd.read_csv(f"{WIMAS}/wimas_units.csv")
    mx = pd.read_parquet(f"{WIMAS}/wimas_unit_year.parquet", columns=["unit", "acres"]).groupby("unit").acres.max()
    c = uc[uc.clear_link.astype(bool)].join(mx.rename("max_acres"), on="unit").merge(
        cells_t02(["cell_id", "area_ha"]), on="cell_id", how="left")
    c["cell_acres"] = c.area_ha * ACRES_PER_HA
    act = c[c.max_acres > 0]
    extra = [dict(step="clear-link units with any reported acres > 0", n=len(act)),
             dict(step="... largest reported acres above the linked quarter section's area", n=int(
                 (act.max_acres > act.cell_acres).sum())),
             dict(step="... above 2 x the quarter section's area", n=int((act.max_acres > 2 * act.cell_acres).sum())),
             dict(step="median largest reported acres, active clear-link units", n=float(act.max_acres.median())),
             dict(step="median quarter-section area (acres)", n=float(act.cell_acres.median()))]
    ck = f"{RES}/complete_round_2026_11/requests/wimas_check50_random.csv"
    if os.path.exists(ck):
        v = pd.read_csv(ck)
        col = next((x for x in v.columns if x.lower().startswith("verdict")), None)
        if col:
            extra += [dict(step=f"50-unit hand check: {k}", n=int(n)) for k, n in v[col].value_counts().items()]
    return pd.concat([counts, pd.DataFrame(extra)], ignore_index=True)


def populations():
    """Populations, endpoints and denominators of the retained Kansas retention/prevalence results."""
    import pandas as pd
    ed = pd.read_csv(f"{RES}/complete_round_2026_11/stage2/extensive_drought/counts.csv")
    rows = [dict(result="extensive drought (a), LANID", population="cells irrigated (LANID, D04 share) in each of "
                 "2011-2013, with thickness", denominator_unit="cell", n=int(ed.n.iloc[1]),
                 endpoint="irrigated in year t, 2014-2020 (pp of cells)",
                 note="share of selected cells, not a cropland-area fraction"),
            dict(result="extensive drought (b), WIMAS", population="WIMAS units reporting acres > 0 in each of "
                 "2011-2013, with thickness and a cell location",
                 denominator_unit="unit (points of diversion joined by shared rights)", n=int(ed.n.iloc[3]),
                 endpoint="acres > 0 in year t, 2014-2023 (pp of units)",
                 note="a reported 0 counts as not irrigated; a missing report cannot be told from 0 in the KGS table")]
    em = f"{RES}/main_2026-11-17/extensive_margin_2011_2020_D06"
    for s, pop, end in (("S1", "baseline cropland cells of the 2016-2020 analysis (cell-years 2011-2020, A bins)",
                         "share of cells irrigated (LANID), %"),
                        ("S2", "cohort F: cells irrigated in >= 4 of 2006-2010, maps agreeing, not surface-water served",
                         "share of cohort F cells still irrigated, %")):
        w = pd.read_csv(f"{em}/{s}_within.csv")
        rows.append(dict(result=f"extensive margin 2011-2020 {s}", population=pop, denominator_unit="cell-year",
                         n=int(w.n.sum()), endpoint=end, note="share of selected cells, not a cropland-area fraction; "
                         "within-county effects relative to the 0-10 m bin"))
    return pd.DataFrame(rows)


def main():
    from .. import config as C
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)
    z = zero_rule_models()
    z.to_csv(f"{OUT}/wimas_zero_rule.csv", index=False)
    lk = linkage()
    lk.to_csv(f"{OUT}/linkage.csv", index=False)
    pp = populations()
    pp.to_csv(f"{OUT}/populations.csv", index=False)
    cols = ["zero_rule", "sample", "outcome", "outcome_mean", "contrast", "lo", "hi", "n", "units", "counties",
            "zero_unit_years"]
    r = lambda d: d.round(3).to_string(index=False)
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("# Task 2 supporting evidence: audit (exploratory)\n\n" + __doc__ + "\n\n## WIMAS task 11 under the "
                 "two zero rules (uncorrected; contrast 20 m minus 70 m per 200 mm deficit, outcome units)\n\n```\n"
                 + r(z[cols]) + "\n```\n\n## Linkage\n\n```\n" + r(lk) + "\n```\n\n## Populations and denominators"
                 "\n\n```\n" + r(pp) + "\n```\n")
    print(r(z[cols]))
    print(r(lk))


if __name__ == "__main__":
    main()
