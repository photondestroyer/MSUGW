"""The Next stpes.docx primary test and its secondary tests, cohort-only form, in every sample, with the descriptive
curves of the pilot summary (analysis_plan.md section 10, row of 2026-11-25). Kansas 2016-2024 is exploratory.

Primary: cohort cells, July-August ensemble ET over baseline-irrigated pixels; cell and county-by-year effects; Abar x D,
root-zone storage x D, corn years x D, pumping limit alone and x D; county clusters (t, G - 1); contrast
beta[Abar x D] x (20 - 70) x 200 mm. Corrected for error in A (share 0.5) where S - G is positive.
Secondary (same form, uncorrected): peak-month ET; each of the six ET models; thermal mean; thickness uncapped;
whole-cell ET; soil moisture (S of the peak month for D; contrast (20 - 70) x (S q10 - median)); without pumping-limit
cells; rainfed placebo. Leave one county / year out. By month (May-September, monthly deficit; contrast 20 vs 70 m at
the month's 90th minus 50th percentile deficit). Yearly thin-minus-thick gap (Stage 1 form) and its trend.
Descriptive: peak-month ET by deciles of S (rainfed, thin, thick; mean of county means); quadratic surface in deficit
and thickness (year effects only); share of cohort among cohort and rainfed cells by thickness. Pool of the three
confirmatory samples.
Writes pilot/results/complete_round_2026_11/replication/option_a/*.csv and README.md.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.option_a
"""
import os

import numpy as np

from . import primary_b as PB
from .secondary_b import THERMAL, fit_a, peak_month

SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains", "kansas_2016_2024"]
CONF = SAMPLES[:3]
K = (PB.A_LO - PB.A_HI) * PB.PER_MM
PK = (6, 7, 8)


def con(f, k, **meta):
    """Contrast with the fixest/xtreg-type SE as headline (lo_mm, hi_mm; Next stpes.docx item 6) and the current
    small-sample factor beside it (lo_current_mm, hi_current_mm)."""
    from ..common import stats
    se_c = float(np.sqrt(max(f["cov"][0, 0], 0))) * abs(k)
    se = se_c * float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1)))
    v = float(f["beta"][0] * k)
    lo, hi = stats.ci95(v, se, f["n_clusters"])
    lc, hc = stats.ci95(v, se_c, f["n_clusters"])
    return dict(contrast_mm=v, se_mm=se, lo_mm=float(lo), hi_mm=float(hi), se_current_mm=se_c,
                lo_current_mm=float(lc), hi_current_mm=float(hc), n=int(f["n"]), counties=int(f["n_clusters"]), **meta)


def run(d, y, k=K, **meta):
    d = d.assign(y=np.asarray(y, float)).pipe(lambda x: x[np.isfinite(x.y.to_numpy(float))]).reset_index(drop=True)
    f, X, fe = fit_a(d)
    dry = int(d.loc[d.dry_season.astype(bool), ["county", "year"]].drop_duplicates().shape[0]) if "dry_season" in d else -1
    return con(f, k, cells=int(d.cell_id.nunique()), dry_county_years=dry, **meta), (d, f, X, fe)


def peak(d, dom):
    """ET of the county-year's peak month, domain 'irr' (baseline-irrigated pixels) or 'all' (whole cell)."""
    pm = d.peak_month.fillna(0).astype(int).to_numpy()
    return np.select([pm == m for m in PK], [d[f"{PB_E}_{dom}_m{m}"] for m in PK], np.nan)


def county_month(sample, what):
    """County-month S (S, S_valid) or weather (deficit_mm) of a sample; None if absent."""
    import glob
    import pandas as pd
    from .. import config as C
    ks = sample == "kansas_2016_2024"
    if what == "S":
        p = (sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t1_3/*/county_month_S.parquet"))[-1] if ks else
             f"{C.LOCAL_OUT}/_main/replication/{sample}/monthly/county_month_S.parquet")
    else:
        p = (sorted(glob.glob(f"{C.LOCAL_OUT}/_main/t1_1/*/weather_county_month.parquet"))[-1] if ks else
             f"{C.LOCAL_OUT}/_main/replication/{sample}/monthly/weather_county_month.parquet")
    if not os.path.exists(p):
        return None
    t = pd.read_parquet(p)
    t["county"] = t.county.astype(str)
    return t


def surface(co, levels=(10, 20, 40, 70, 100)):
    """Year-effects-only quadratic of y in D and A; curves at each A level inside the sample's 5-95% range and the
    difference from the lowest such level, county-clustered 95% intervals."""
    from ..common import stats
    D, A = co.deficit_season_mm.to_numpy(float), co.A_raw.to_numpy(float)
    X = np.column_stack([D, D ** 2, A, A ** 2, D * A])
    f = stats.fe_ols(co.y.to_numpy(float), X, fe=[co.year.to_numpy()], cluster=co.county.to_numpy())
    a5, a95 = np.quantile(co.drop_duplicates("cell_id").A_raw, [0.05, 0.95])
    lv = [a for a in levels if a5 <= a <= a95] or [float(round(np.median(A)))]
    base = float(co.y.mean() - X.mean(axis=0) @ f["beta"])                 # year effects averaged
    rows = []
    for a in lv:
        for g in np.linspace(*np.quantile(D, [0.01, 0.99]), 40):
            x = np.array([g, g * g, a, a * a, g * a])
            dd = np.array([0, 0, a - lv[0], a * a - lv[0] ** 2, g * (a - lv[0])])
            se = float(np.sqrt(max(dd @ f["cov"] @ dd, 0)))
            lo, hi = stats.ci95(float(dd @ f["beta"]), se, f["n_clusters"])
            rows.append(dict(A_m=a, deficit_mm=float(g), et_mm=base + float(x @ f["beta"]),
                             diff_from_lowest_mm=float(dd @ f["beta"]), lo=float(lo), hi=float(hi), lowest_A=lv[0],
                             A_p05=float(a5), A_p95=float(a95)))
    return rows


def s_deciles(d, S, third):
    """Peak-month ET by decile of S: mean of county means per group, 95% across counties."""
    import pandas as pd
    from scipy import stats as st
    pk = d.assign(month=d.peak_month).merge(S[S.S_valid.astype(bool)][["county", "year", "month", "S"]],
                                            on=["county", "year", "month"])
    pk["et"] = np.where(pk.irr > 0, peak(pk, "irr"), peak(pk, "all"))
    pk["group"] = np.where(pk.irr == 0, "rainfed", third(pk))
    pk = pk[(pk.group != "middle") & np.isfinite(pk.et)]
    dec = pd.qcut(pk.drop_duplicates(["county", "year"]).set_index(["county", "year"]).S, 10, labels=False)
    pk = pk.join(dec.rename("decile"), on=["county", "year"])
    cm = pk.groupby(["decile", "group", "county"]).agg(et=("et", "mean"), S=("S", "mean")).reset_index()
    rows = []
    for (dc, gr), h in cm.groupby(["decile", "group"]):
        n = len(h)
        half = float(st.t.ppf(0.975, n - 1) * h.et.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan
        rows.append(dict(decile=int(dc), group=gr, S=float(h.S.mean()), et_mm=float(h.et.mean()), half_mm=half,
                         counties=n))
    return rows


def main():
    import pandas as pd
    from scipy import stats as st
    from .. import config as C
    from .. import decisions as Dd
    from ..common import stats
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    global PB_E
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/option_a"
    os.makedirs(out, exist_ok=True)
    rs = np.random.default_rng(Dd.value("D28")["seed"])
    E = PB_E = C.ET_ENSEMBLE
    M = list(C.ET_MODELS)
    cols = ([f"{E}_irr_julaug"] + [f"{E}_irr_m{m}" for m in range(5, 10)] + [f"{E}_all_m{m}" for m in PK]
            + [f"et_{m}_irr_julaug" for m in M])
    prim, sec, loo, mon, gap, trend, sdec, surf, share, mats = ([] for _ in range(10))
    for sample in SAMPLES:
        d = PB.design(sample, et_cols=cols, require_y=False)          # y = whole-cell July-August
        d = d.merge(peak_month(sample, d), on=["county", "year"], how="left")
        wy = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/weather_county_year.parquet")
        d = d.merge(wy.assign(county=wy.county.astype(str))[["county", "year", "dry_season"]], on=["county", "year"],
                    how="left")
        co, rf = d[d.irr > 0].copy(), d[d.irr == 0].copy()
        q1, q2 = np.quantile(co.drop_duplicates("cell_id").A_raw, [1 / 3, 2 / 3])
        assert q1 < q2, (sample, q1, q2)
        third = lambda x: np.where(x.A_raw <= q1, "thin", np.where(x.A_raw > q2, "thick", "middle"))

        # primary, uncorrected and corrected
        r, (dd, f, X, fe) = run(co, co[f"{E}_irr_julaug"], sample=sample, version="uncorrected")
        prim.append(r)
        # every error version (Next stpes.docx items 4-5); share-0.5 spatial first so its draws reproduce earlier runs;
        # Texas: diagnostics only (plan section 7: projected error share above 0.9 -> uncorrected only)
        for bshare, indep in ((0.5, False), (0.25, False), (1.0, False), (0.5, True)):
            if not PB.CORRECT[sample] and indep:
                continue
            ver = f"corrected ({'independent errors, ' if indep else ''}share {bshare})"
            fc, extra = PB.corrected(sample, dd, f, X, fe, bshare, rs, T=dd.deficit_season_mm.to_numpy(float)[:, None],
                                     independent=indep, mats=mats)
            if fc is not None and PB.CORRECT[sample]:
                prim.append(dict(con(fc, K, cells=r["cells"], dry_county_years=r["dry_county_years"], sample=sample,
                                     version=ver), **extra))
            else:
                prim.append(dict(sample=sample, version=ver, **extra, note="S - G not positive definite" if fc is None
                                 else "not reported: projected error share above 0.9 (plan section 7)"))

        # secondary tests, cohort-only form
        ever = set(d.loc[d.limit > 0, "cell_id"])
        nolim = co[~co.cell_id.isin(ever)]
        specs = [("peak month", co, peak(co, "irr")),
                 ("thermal mean (4 models)", co, co[[f"et_{m}_irr_julaug" for m in THERMAL]].mean(axis=1, skipna=False)),
                 ("thickness uncapped", co.assign(Abar=co.A_raw), co[f"{E}_irr_julaug"]),
                 ("whole-cell ET", co, co.y)]
        specs += [(f"model {m}", co, co[f"et_{m}_irr_julaug"]) for m in M]
        specs += [("without pumping-limit cells", nolim, nolim[f"{E}_irr_julaug"]),
                  ("rainfed placebo (whole cell)", rf, rf.y)]
        for name, dd_, yy in specs:
            sec.append(run(dd_, yy, sample=sample, test=name)[0])
        S = county_month(sample, "S")
        if S is not None:
            s = co.assign(month=co.peak_month).merge(S[S.S_valid.astype(bool)][["county", "year", "month", "S"]],
                                                     on=["county", "year", "month"])
            s = s.assign(yy=peak(s, "irr"))
            s = s[np.isfinite(s[["yy", "S"]].to_numpy(float)).all(axis=1)]
            q10, q50 = np.quantile(s.drop_duplicates(["county", "year"]).S, [0.10, 0.50])
            sec.append(run(s.assign(deficit_season_mm=s.S), s.yy, k=(PB.A_LO - PB.A_HI) * (q10 - q50), sample=sample,
                           test="soil-moisture contrast (peak month)")[0])
            sdec += [dict(sample=sample, **x) for x in s_deciles(d, S, third)]

        # leave one out
        base = co.assign(y=co[f"{E}_irr_julaug"])
        base = base[np.isfinite(base.y)].reset_index(drop=True)
        for kind in ("county", "year"):
            for v in sorted(base[kind].unique()):
                b = base[base[kind] != v]
                loo.append(run(b, b.y, sample=sample, left_out=kind, value=str(v))[0])

        # by month, May-September, the month's own deficit
        W = county_month(sample, "weather")
        for m in range(5, 10):
            w = W[W.month == m][["county", "year", "deficit_mm"]].rename(columns={"deficit_mm": "deficit_season_mm"})
            dm = co.drop(columns="deficit_season_mm").merge(w, on=["county", "year"])
            q50, q90 = np.quantile(dm.drop_duplicates(["county", "year"]).deficit_season_mm.dropna(), [0.5, 0.9])
            mon.append(run(dm, dm[f"{E}_irr_m{m}"], k=(PB.A_LO - PB.A_HI) * (q90 - q50), sample=sample, month=m,
                           deficit_p50=float(q50), deficit_p90=float(q90))[0])

        # yearly cohort thin-minus-thick gap (Stage 1 form) and its trend on deficit
        g = base.copy()
        g["anom"] = g.y - g.groupby("cell_id").y.transform("mean")
        g["third"] = third(g)
        g = g[g.third != "middle"]
        ys = []
        for yv, h in g.groupby("year"):
            f1 = stats.fe_ols(h.anom.to_numpy(), (h.third == "thin").to_numpy(float), cluster=h.county.to_numpy())
            lo, hi = stats.ci95(float(f1["beta"][0]), float(f1["se"][0]), f1["n_clusters"])
            ys.append(dict(sample=sample, year=int(yv), gap_mm=float(f1["beta"][0]), lo_mm=float(lo), hi_mm=float(hi),
                           deficit_mm=float(h.drop_duplicates("county").deficit_season_mm.mean())))
        gap += ys
        t = pd.DataFrame(ys)
        lr = st.linregress(t.deficit_mm, t.gap_mm)
        q = st.t.ppf(0.975, len(t) - 2)
        trend.append(dict(sample=sample, slope_per_200mm=200 * lr.slope, lo=200 * (lr.slope - q * lr.stderr),
                          hi=200 * (lr.slope + q * lr.stderr), years=len(t), thirds_cut_m=f"{q1:.1f} / {q2:.1f}"))

        # descriptive: surface and cohort share by thickness
        surf += [dict(sample=sample, **x) for x in surface(base)]
        cc = d.drop_duplicates("cell_id")
        cc = cc.assign(bin=pd.cut(cc.A_raw.clip(upper=125), np.arange(0, 130, 10), right=False))
        for b, h in cc.groupby("bin", observed=True):
            share.append(dict(sample=sample, A_from_m=float(b.left), A_to_m=float(b.right), cells=len(h),
                              cohort_share=float((h.irr > 0).mean())))
        print(sample, "done", flush=True)

    prim, sec, loo, mon, gap, trend, sdec, surf, share = (pd.DataFrame(x) for x in
                                                          (prim, sec, loo, mon, gap, trend, sdec, surf, share))
    np.savez_compressed(f"{out}/correction_matrices.npz", **{
        f"{m['sample']}__{m['errors']}_share{m['share']}__{k}": m[k] for m in mats for k in ("S", "G")})
    u = prim[(prim.version == "uncorrected") & prim["sample"].isin(CONF)].set_index("sample")
    pool = []
    for se_t, col in (("fixest", "se_mm"), ("current", "se_current_mm")):
        w = 1 / u[col] ** 2
        mu, se = float((w * u.contrast_mm).sum() / w.sum()), float(np.sqrt(1 / w.sum()))
        Q = float((w * (u.contrast_mm - mu) ** 2).sum())
        pool.append(dict(se_type=se_t, contrast_mm=mu, se_mm=se, lo_mm=mu - 1.959964 * se, hi_mm=mu + 1.959964 * se,
                         Q=Q, df=len(u) - 1, I2=max(0.0, (Q - (len(u) - 1)) / Q) if Q > 0 else 0.0))
    pool = pd.DataFrame(pool)
    for t, n in ((prim, "primary"), (sec, "secondary"), (loo, "leave_one_out"), (mon, "by_month"), (gap, "yearly_gap"),
                 (trend, "yearly_trend"), (sdec, "s_deciles"), (surf, "surface"), (share, "cohort_share"),
                 (pool, "pool")):
        t.to_csv(f"{out}/{n}.csv", index=False)
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(["# Next stpes.docx primary and its secondary tests", "", __doc__, "", "## Primary", "",
                            prim.round(2).to_string(index=False), "", "## Pool", "", pool.round(3).to_string(index=False),
                            "", "## Secondary", "", sec.round(2).to_string(index=False), "", "## By month", "",
                            mon.round(2).to_string(index=False), "", "## Yearly trend", "",
                            trend.round(2).to_string(index=False)]) + "\n")
    print(prim.round(2).to_string(index=False))
    print(pool.round(2).to_string(index=False))
    print(sec[["sample", "test", "contrast_mm", "lo_mm", "hi_mm", "n"]].round(2).to_string(index=False))
    print(mon[["sample", "month", "contrast_mm", "lo_mm", "hi_mm"]].round(2).to_string(index=False))
    print(trend.round(2).to_string(index=False))


PB_E = "et_ensemble_mad"

if __name__ == "__main__":
    main()
