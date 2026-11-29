"""Drought timing of the extra ET that groundwater (pumping) supplies, all four samples. EXPLORATORY (analysis_plan.md
section 10, row of 2026-11-28; the user's hypothesis, asked after the results were read).

Hypothesis: the extra ET is largest at drought onset and tapers towards a lower, steady value as stored water is used
and supply falls to what the aquifer can transmit (pumping shocks blur when and where it levels off).

Extra ET X (county x year x month, May-September) = mean whole-cell ensemble ET of cohort (irrigated) cells minus mean
of rainfed cells in the county (cells and cell-years of primary_b.design; month valid when >= 4 of 6 models, D21).
Classes: all cohort cells, and the thin and thick thirds (tertiles of cohort uncapped thickness A_raw, as yearly_gap).
Dry season: the sample's dry_season flag (D20).
  (A) within season:  X = county x month effects + sum_m beta_m [dry season][month m]; beta_m in mm, and as % of the
      mean X in the other seasons (the ratio removes the crop calendar, which alone makes X peak in July-August).
  (B) across seasons: July-August X = county effects + sum_k b_k [k-th consecutive dry season], k = 1 (onset year),
      2, 3+; and the slope of X per 100 mm of seasonal deficit anomaly in onset against later dry seasons.
      A year before the sample counts as not dry (shortcut: Kansas 2011 and Nebraska 2016 may be second years).
County clusters, t with G - 1 df below 50 counties; fixest-type SE (as every replication table since 2026-11-26).
Writes pilot/results/complete_round_2026_11/replication/drought_timing/{within_season.csv,across_seasons.csv,README.md}.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.drought_timing
"""
import os

import numpy as np

from . import primary_b as PB

SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains", "kansas_2016_2024"]
MONTHS = (5, 6, 7, 8, 9)


def county_x(sample):
    """County-year-month extra ET per class, with the dry flag and the consecutive-dry-season index (run)."""
    import pandas as pd
    from .. import config as C
    big = f"{C.LOCAL_OUT}/_main/replication/{sample}"
    d = PB.design(sample, require_y=False)
    q1, q2 = np.quantile(d[d.irr > 0].drop_duplicates("cell_id").A_raw, [1 / 3, 2 / 3])
    d["third"] = np.where(d.A_raw <= q1, "thin", np.where(d.A_raw >= q2, "thick", "mid"))
    E = f"{C.ET_ENSEMBLE}_all"
    et = pd.read_parquet(f"{big}/et_cell_month.parquet", columns=["cell_id", "year", "month", E, "models_ok_all"])
    et = et[(et.models_ok_all >= 4) & et.month.isin(MONTHS)]
    m = d[["cell_id", "year", "county", "irr", "third"]].merge(et, on=["cell_id", "year"])
    rain = m[m.irr == 0].groupby(["county", "year", "month"])[E].mean().rename("rain")
    out = []
    for cls in ("all", "thin", "thick"):
        c = m[(m.irr > 0) & ((m.third == cls) if cls != "all" else True)]
        x = c.groupby(["county", "year", "month"])[E].mean().rename("irr").to_frame().join(rain, how="inner")
        out.append(x.assign(X=x.irr - x.rain, cls=cls).reset_index())
    x = pd.concat(out)
    w = pd.read_parquet(f"{big}/weather_county_year.parquet")[["county", "year", "deficit_season_mm", "dry_season"]]
    w["county"] = w.county.astype(str)
    w = w.sort_values(["county", "year"]).reset_index(drop=True)
    prev, run = {}, []
    for c, y, dry in w[["county", "year", "dry_season"]].itertuples(index=False):
        prev[(c, y)] = (prev.get((c, y - 1), 0) + 1) if dry else 0
        run.append(prev[(c, y)])
    w["run"] = run
    return x.merge(w, on=["county", "year"]), (q1, q2)


def fit(y, X, fe, cl):
    from ..common import stats
    f = stats.fe_ols(y, X, fe=fe, cluster=cl)
    fx = f["df_resid"] / max(f["n"] - len(f["beta"]), 1)
    se = np.sqrt(np.clip(np.diag(f["cov"]) * fx, 0, None))
    return f, se, [stats.ci95(b, s, f["n_clusters"]) for b, s in zip(f["beta"], se)]


def within_season(x, sample, cls, v="X"):
    """v: X (extra ET), or its parts irr (cohort ET) and rain (rainfed ET), to see which side moves."""
    s = x[x.cls == cls]
    dry = s.dry_season.astype(bool).to_numpy()
    X = np.column_stack([(dry & (s.month == m).to_numpy()).astype(float) for m in MONTHS])
    f, se, ci = fit(s[v].to_numpy(float), X, [(s.county + "_" + s.month.astype(str)).to_numpy()], s.county.to_numpy())
    base = s[~dry].groupby("month")[v].mean()
    return [dict(sample=sample, cls=cls, outcome=v, month=m, dry_minus_other_mm=b, se_mm=e, lo_mm=lo, hi_mm=hi,
                 other_mm=base.get(m, np.nan), pct_of_other=100 * b / base.get(m, np.nan),
                 dry_county_years=int(s[dry].groupby(["county", "year"]).ngroups), counties=f["n_clusters"])
            for m, b, e, (lo, hi) in zip(MONTHS, f["beta"], se, ci)]


def across_seasons(x, sample, cls):
    s = x[(x.cls == cls) & x.month.isin((7, 8))]
    s = s[s.groupby(["county", "year"]).month.transform("size") == 2]        # both months valid
    s = s.groupby(["county", "year", "run", "deficit_season_mm"]).X.sum().reset_index()
    k3 = s.run.clip(upper=3)
    ks = [k for k in (1, 2, 3) if (k3 == k).any()]
    y, cl = s.X.to_numpy(float), s.county.to_numpy()
    f, se, ci = fit(y, np.column_stack([(k3 == k).to_numpy(float) for k in ks]), [cl], cl)
    rows = [dict(sample=sample, cls=cls, term=f"run_{k}{'+' if k == 3 else ''}_minus_not_dry", est_mm=b, se_mm=e,
                 lo_mm=lo, hi_mm=hi, county_years=int((k3 == k).sum()), counties=f["n_clusters"])
            for k, b, e, (lo, hi) in zip(ks, f["beta"], se, ci)]
    dA = (s.deficit_season_mm - s.groupby("county").deficit_season_mm.transform("mean")).to_numpy(float) / 100
    parts = {"per100mm_onset": s.run == 1, "per100mm_later": s.run >= 2, "per100mm_not_dry": s.run == 0}
    if (s.run >= 2).sum() >= 3:
        f, se, ci = fit(y, np.column_stack([dA * p.to_numpy(float) for p in parts.values()]), [cl], cl)
        rows += [dict(sample=sample, cls=cls, term=t, est_mm=b, se_mm=e, lo_mm=lo, hi_mm=hi,
                      county_years=int(p.sum()), counties=f["n_clusters"])
                 for (t, p), b, e, (lo, hi) in zip(parts.items(), f["beta"], se, ci)]
    return rows


# m depth to water (land minus mean water table): access possible / out of root reach; REP_SHALLOW=10 the sensitivity
SHALLOW, DEEP = float(os.environ.get("REP_SHALLOW", "5")), 20.0
SPELL_Z = 0.5                # dry month: county monthly deficit > its May-Sep calendar-month mean + 0.5 SD


def monthly_weather(sample):
    import glob
    import pandas as pd
    from .. import config as C
    p = f"{C.LOCAL_OUT}/_main/replication/{sample}/monthly/weather_county_month.parquet"
    if sample == "kansas_2016_2024":                                       # the pilot's own Task 1.1 table
        p = sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t1_1/*/weather_county_month.parquet"))[-1]
    w = pd.read_parquet(p, columns=["county", "year", "month", "deficit_mm"])
    return spell_index(w)


def spell_index(w):
    """w: county (any unit id), year, month, deficit_mm. Adds z and k, the months since dry-spell onset."""
    w["county"] = w.county.astype(str)
    g = w.groupby(["county", "month"]).deficit_mm
    w["z"] = (w.deficit_mm - g.transform("mean")) / g.transform("std")
    w = w.sort_values(["county", "year", "month"]).reset_index(drop=True)
    k, prev = [], {}
    for c, y, m, z in w[["county", "year", "month", "z"]].itertuples(index=False):
        prev[(c, y, m)] = (prev.get((c, y, m - 1), -1) + 1) if z > SPELL_Z else -1   # spells stop at the winter gap
        k.append(prev[(c, y, m)])
    w["k"] = k                                         # months since spell onset (0 = onset month), -1 = not dry
    return w


def rainfed_gw(sample):
    """County-year-month ET of shallow-water rainfed cells minus deep-water rainfed cells (natural groundwater)."""
    import glob
    import pandas as pd
    from .. import config as C
    big = f"{C.LOCAL_OUT}/_main/replication/{sample}"
    d = PB.design(sample, require_y=False)
    r = d[d.irr == 0][["cell_id", "year", "county"]]
    c = pd.read_parquet(f"{big}/cells.parquet")
    if "land_m" not in c:                                      # Kansas 2011-15: the Task 0.2 cell table has it
        c = c[["cell_id"]].merge(pd.read_parquet(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t0_2/*/cells.parquet"))[-1],
                                                 columns=["cell_id", "land_m"]), on="cell_id")
    wte = pd.read_parquet(f"{big}/thickness_cell_year.parquet", columns=["cell_id", "wte_m"]).groupby("cell_id").wte_m.mean()
    dtw = (c.set_index("cell_id").land_m - wte).rename("dtw").dropna()
    r = r.merge(dtw, left_on="cell_id", right_index=True)
    r["band"] = np.where(r.dtw < SHALLOW, "shallow", np.where(r.dtw >= DEEP, "deep", "mid"))
    E = f"{C.ET_ENSEMBLE}_all"
    et = pd.read_parquet(f"{big}/et_cell_month.parquet", columns=["cell_id", "year", "month", E, "models_ok_all"])
    m = r[r.band != "mid"].merge(et[(et.models_ok_all >= 4) & et.month.isin(MONTHS)], on=["cell_id", "year"])
    t = m.groupby(["county", "year", "month", "band"])[E].mean().unstack("band").dropna()
    t["G"] = t.shallow - t.deep
    cells = r.drop_duplicates("cell_id").band.value_counts()
    return t.reset_index().merge(monthly_weather(sample), on=["county", "year", "month"]), cells


def spell_rows(t, sample, cells):
    """v = county x calendar-month effects + sum_k b_k [k months into a dry spell]; G, and shallow and deep alone."""
    out = []
    kk = t.k.clip(upper=3)
    ks = [k for k in (0, 1, 2, 3) if (kk == k).sum() >= 5]
    X = np.column_stack([(kk == k).to_numpy(float) for k in ks])
    fe, cl = [(t.county + "_" + t.month.astype(str)).to_numpy()], t.county.to_numpy()
    for v in ("G", "shallow", "deep"):
        f, se, ci = fit(t[v].to_numpy(float), X, fe, cl)
        out += [dict(sample=sample, outcome=v, months_since_onset=f"{k}{'+' if k == 3 else ''}", dry_minus_normal_mm=b,
                     se_mm=e, lo_mm=lo, hi_mm=hi, county_months=int((kk == k).sum()), counties=f["n_clusters"],
                     normal_G_mm=float(t.G[t.k < 0].mean()), shallow_cells=int(cells.get("shallow", 0)),
                     deep_cells=int(cells.get("deep", 0)))
                for k, b, e, (lo, hi) in zip(ks, f["beta"], se, ci)]
    return out


def main_rainfed():
    """(C) natural groundwater in rainfed cells through a dry spell. Nebraska left out: 12 rainfed cells < 10 m."""
    import pandas as pd
    from .rep_cells import RES
    rows = []
    for sample in ("kansas_2011_2015", "texas_high_plains", "kansas_2016_2024"):
        t, cells = rainfed_gw(sample)
        rows += spell_rows(t, sample, cells)
    rows = pd.DataFrame(rows)
    rows.to_csv(f"{RES}/drought_timing/rainfed_spell{'' if SHALLOW == 5 else f'_shallow{SHALLOW:g}m'}.csv", index=False)
    print(rows.round(2).to_string(index=False))


def main():
    import pandas as pd
    from .. import config as C
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/drought_timing"
    os.makedirs(out, exist_ok=True)
    ws, ac, cuts = [], [], {}
    for sample in SAMPLES:
        x, cuts[sample] = county_x(sample)
        for cls in ("all", "thin", "thick"):
            ws += within_season(x, sample, cls)
            ac += across_seasons(x, sample, cls)
        for v in ("irr", "rain"):
            ws += within_season(x, sample, "all", v)
    ws, ac = pd.DataFrame(ws), pd.DataFrame(ac)
    ws.to_csv(f"{out}/within_season.csv", index=False)
    ac.to_csv(f"{out}/across_seasons.csv", index=False)
    r = lambda t: t.round(2).to_string(index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("# Drought timing of the extra ET (exploratory)\n\n" + __doc__ + "\n\nThickness thirds (m): "
                 + ", ".join(f"{k} {a:.1f} / {b:.1f}" for k, (a, b) in cuts.items())
                 + "\n\n## (A) Within season\n\n```\n" + r(ws) + "\n```\n\n## (B) Across seasons\n\n```\n" + r(ac)
                 + "\n```\n")
    print(r(ws))
    print(r(ac))


if __name__ == "__main__":
    if os.environ.get("REP_RAINFED") == "1":        # REP_RAINFED=1: part (C) only, rainfed_spell.csv
        main_rainfed()
    else:
        main()
