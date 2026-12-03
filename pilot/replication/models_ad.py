"""Task 1 of 06_Aquifer Thickness and Evapotranspiration_Nov27.docx: eligible panels, support, models a-d.
EXPLORATORY follow-up (analysis_plan.md section 10, row of 2026-11-29, Nov27 plan).

Samples: Kansas 2011-2015 (OpenET v2.0), SW Nebraska, Texas High Plains (v2.1), Kansas 2016-2024 (v2.1,
exploratory, never pooled). Groups fixed from the baseline years; cohort cells that later stopped irrigating kept.
Panel (primary_b.design): cell-years with valid whole-cell July-August ensemble ET (W), usable thickness, the
May-September deficit D (ETo minus rain) and all controls; Abar = cell-mean thickness capped at 70 m.
  a  cohort cells:   Abar x D, rzws x D, corn years x D, limit, limit x D;            cell + county-by-year effects
  b  rainfed cells:  as a
  c  both groups:    Abar x D x Irr, Abar x D, rzws x D (x Irr), corn x D (x Irr), limit, limit x D, limit x Irr,
                     limit x D x Irr, D x Irr;                                         cell + county-by-year effects
  d  as c with county-by-year effects separate for each group (absorbed terms, e.g. D x Irr, dropped and listed)
Contrast: (20 - 70) x 200 x beta (mm of July-August ET, 20 m against 70 m, per 200 mm of deficit). a: cohort slope;
b: rainfed slope; c, d: between-group (Abar x D x Irr), and the group-specific slopes (rainfed Abar x D; cohort the
sum). County clusters, fixest-type small-sample factor (current factor beside), t(G - 1).
Corrected for thickness error (primary_b.corrected; shares 0.5, 0.25, 1.0 spatial and 0.5 independent) for a, c, d;
Texas diagnostics only (plan section 7). c and d fitted on identical effective rows.
Writes pilot/results/nov27_plan/task1/{ledger,support,support_county,models,pool,w_vs_a,manifest}.* + formulas.md.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.models_ad
"""
import json
import os

import numpy as np

from . import primary_b as PB
from .secondary_b import X_a

SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains", "kansas_2016_2024"]
CONF = SAMPLES[:3]
K = PB.K
SHARES = ((0.5, False), (0.25, False), (1.0, False), (0.5, True))
NAMES_A = ["Abar_D", "rzws_D", "corn_D", "limit", "limit_D"]
NAMES_CD = ["Abar_D_Irr", "Abar_D", "rzws_D", "rzws_D_Irr", "corn_D", "corn_D_Irr", "limit", "limit_D", "limit_Irr",
            "limit_D_Irr", "D_Irr"]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "nov27_plan", "task1")


def X_cd(d):
    D_, I = d.deficit_season_mm.to_numpy(float), d.irr.to_numpy(float)
    A, rz, cn, L = (d[c].to_numpy(float) for c in ("Abar", "rzws_mm", "corn_years", "limit"))
    return np.column_stack([A * D_ * I, A * D_, rz * D_, rz * D_ * I, cn * D_, cn * D_ * I, L, L * D_, L * I,
                            L * D_ * I, D_ * I])


def effects(d, model):
    cy = (d.county + "_" + d.year.astype(str)).to_numpy()
    if model == "d":
        cy = cy + "_" + d.irr.astype(int).astype(str).to_numpy()
    return [d.cell_id.to_numpy(), cy]


def fit_model(d, model, keep=None):
    """(fit, X kept, names kept, fe, keep mask, dropped names). Thickness columns are never dropped."""
    from ..common import stats
    X, names = (X_a(d), NAMES_A) if model in ("a", "b") else (X_cd(d), NAMES_CD)
    fe = effects(d, model)
    if keep is None:
        Xw = stats.within(X, fe)
        keep = Xw.std(axis=0) > 1e-9 * np.maximum(X.std(axis=0), 1e-12)        # as primary_b.fit
    keep = keep.copy()
    keep[[i for i, n in enumerate(names) if n.startswith("Abar")]] = True
    f = stats.fe_ols(d.y.to_numpy(float), X[:, keep], fe=fe, cluster=d.county.to_numpy())
    kept = [n for n, k in zip(names, keep) if k]
    return f, X[:, keep], kept, fe, keep, [n for n, k in zip(names, keep) if not k]


def contrasts(f, kept, model, sample, version, extra=None):
    """Contrast rows for each effect the model identifies, both SE types."""
    from ..common import stats
    if model in ("a", "b"):
        combos = {("cohort slope" if model == "a" else "rainfed slope"): {"Abar_D": 1}}
    else:
        combos = {"between groups (cohort minus rainfed)": {"Abar_D_Irr": 1}, "rainfed slope": {"Abar_D": 1},
                  "cohort slope": {"Abar_D_Irr": 1, "Abar_D": 1}}
    fx = f["df_resid"] / max(f["n"] - len(f["beta"]), 1)
    out = []
    for effect, w in combos.items():
        L = np.zeros(len(kept))
        for n, v in w.items():
            L[kept.index(n)] = v
        est = float(L @ f["beta"]) * K
        for se_t, sc in (("fixest", fx), ("current", 1.0)):
            se = float(np.sqrt(max(L @ f["cov"] @ L * sc, 0))) * abs(K)
            lo, hi = stats.ci95(est, se, f["n_clusters"])
            out.append(dict(sample=sample, model=model, effect=effect, version=version, se_type=se_t,
                            contrast_mm=est, se_mm=se, lo_mm=float(lo), hi_mm=float(hi), n=f["n"],
                            counties=f["n_clusters"], **(extra or {})))
    return out


def ledger(sample):
    """Cell-years kept at each filter, by group."""
    import pandas as pd
    from .. import config as C
    big = f"{C.LOCAL_OUT}/_main/replication/{sample}"
    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "role"])
    cells = cells[cells.role.isin(["cohort", "rainfed"])]
    years = sorted(pd.read_parquet(f"{big}/limits_cell_year.parquet", columns=["year"]).year.unique())
    th = pd.read_parquet(f"{big}/thickness_cell_year.parquet", columns=["cell_id", "year", "A_poor"])
    th = th[th.year.isin(years)].merge(cells, on="cell_id")
    ctrl, full = PB.design(sample, require_y=False), PB.design(sample)
    rows = []
    for g in ("cohort", "rainfed"):
        irr = 1.0 if g == "cohort" else 0.0
        steps = [("cohort/rainfed cell-years in the panel years", int((cells.role == g).sum()) * len(years)),
                 ("with a thickness estimate", int((th.role == g).sum())),
                 ("thickness usable (not poor, D25)", int(((th.role == g) & ~th.A_poor.astype(bool)).sum())),
                 ("with deficit, limit and all controls", int((ctrl.irr == irr).sum())),
                 ("with valid whole-cell July-August ET (W)", int((full.irr == irr).sum()))]
        rows += [dict(sample=sample, group=g, step=i + 1, filter=s, cell_years=n,
                      dropped=(steps[i - 1][1] - n) if i else 0) for i, (s, n) in enumerate(steps)]
    return rows


def support(sample, d):
    """Per group and per group x county: cells, cell-years, dry county-years, thickness and its uncertainty."""
    import pandas as pd
    from .. import config as C
    wy = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/weather_county_year.parquet")
    wy["county"] = wy.county.astype(str)
    d = d.merge(wy[["county", "year", "dry_season"]], on=["county", "year"], how="left")
    d["group"] = np.where(d.irr > 0, "cohort", "rainfed")
    d["thk_se"] = np.sqrt(d.wse ** 2 + d.bse ** 2)

    def summ(g):
        c = g.drop_duplicates("cell_id")
        q = np.quantile(c.A_raw, [.1, .5, .9])
        s = np.quantile(c.thk_se, [.1, .5, .9])
        return pd.Series(dict(cells=len(c), cell_years=len(g),
                              dry_county_years=int(g[g.dry_season.astype(bool)].groupby(["county", "year"]).ngroups),
                              thk_p10=q[0], thk_p50=q[1], thk_p90=q[2], se_p10=s[0], se_p50=s[1], se_p90=s[2],
                              below_30m=int((c.A_raw < 30).sum()), above_50m=int((c.A_raw > 50).sum())))
    by = d.groupby("group").apply(summ).reset_index().assign(sample=sample)
    byc = d.groupby(["group", "county"]).apply(summ).reset_index().assign(sample=sample)
    return by, byc


def fit_all(sample, d, rs):
    """Models a-d, uncorrected and corrected; c and d on identical rows. Returns (rows, model info, mats)."""
    rows, info, mats = [], [], []
    parts = {"a": d[d.irr > 0].reset_index(drop=True), "b": d[d.irr == 0].reset_index(drop=True), "c": d, "d": d}
    fits = {m: fit_model(p, m) for m, p in parts.items()}
    rc, rd = (np.asarray(fits[m][0]["rows"]) for m in ("c", "d"))
    if len(rc) != len(rd) or (rc != rd).any():                       # identical effective rows for c and d
        both = np.intersect1d(rc, rd)
        parts["c"] = parts["d"] = d.iloc[both].reset_index(drop=True)
        fits["c"], fits["d"] = fit_model(parts["c"], "c"), fit_model(parts["d"], "d")
    for m, (f, X, kept, fe, keep, dropped) in fits.items():
        p = parts[m]
        info.append(dict(sample=sample, model=m, n=f["n"], cells=int(p.cell_id.nunique()), counties=f["n_clusters"],
                         columns=" ".join(kept), absorbed_dropped=" ".join(dropped) or "none"))
        rows += contrasts(f, kept, m, sample, "uncorrected")
        if m == "b":
            continue
        T = p.deficit_season_mm.to_numpy(float)[:, None] if m == "a" else None
        for share, indep in SHARES:
            if not PB.CORRECT[sample] and indep:
                continue
            ver = f"corrected ({'independent errors, ' if indep else ''}share {share})"
            fc, extra = PB.corrected(sample, p, f, X, fe, share, rs, T=T, independent=indep, mats=mats)
            if fc is None or not PB.CORRECT[sample]:
                rows.append(dict(sample=sample, model=m, version=ver, **extra,
                                 note="S - G not positive definite" if fc is None else
                                 "not reported: projected error share above 0.9 (plan section 7)"))
            else:
                rows += contrasts(fc, kept, m, sample, ver, extra)
    return rows, info, mats


def w_vs_a(sample):
    """Model a on identical valid cohort rows: whole-cell W against baseline-irrigated-pixel A."""
    from .. import config as C
    E = C.ET_ENSEMBLE
    d = PB.design(sample, et_cols=[f"{E}_irr_julaug"])
    co = d[(d.irr > 0) & np.isfinite(d[f"{E}_irr_julaug"])].reset_index(drop=True)
    out = []
    for name, y in (("whole cell (W)", co.y), ("baseline-irrigated pixels (A)", co[f"{E}_irr_julaug"])):
        f, X, kept, *_ = fit_model(co.assign(y=y.to_numpy(float)), "a")
        out += [dict(r, outcome=name) for r in contrasts(f, kept, "a", sample, "uncorrected")]
    return out


def pool(res):
    """Inverse-variance pool of the confirmatory samples (uncorrected, fixest SE), regional weights, LORO."""
    import pandas as pd
    rows = []
    u = res[(res.version == "uncorrected") & (res.se_type == "fixest") & res["sample"].isin(CONF)]
    for (m, e), g in u.groupby(["model", "effect"]):
        g = g.set_index("sample")
        for left in [None] + list(g.index):
            s = g.drop(index=left) if left else g
            w = 1 / s.se_mm ** 2
            mu, se = float((w * s.contrast_mm).sum() / w.sum()), float(np.sqrt(1 / w.sum()))
            rows.append(dict(model=m, effect=e, left_out=left or "none", contrast_mm=mu, se_mm=se,
                             lo_mm=mu - 1.959964 * se, hi_mm=mu + 1.959964 * se,
                             **{f"weight_{k}": float(w[k] / w.sum()) for k in s.index}))
    return pd.DataFrame(rows)


def manifest(samples):
    import subprocess
    from .. import config as C
    from ..core.provenance import sampled_md5
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    git = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True).stdout.strip()
    files = {}
    for s in samples:
        big = f"{C.LOCAL_OUT}/_main/replication/{s}"
        for n in ("cells", "thickness_cell_year", "limits_cell_year", "weather_county_year", "et_cell_year"):
            p = f"{big}/{n}.parquet"
            files[p] = dict(md5_sampled=sampled_md5(p), bytes=os.path.getsize(p))
    return dict(commit=git("rev-parse", "HEAD"), dirty=bool(git("status", "--porcelain", "--", "pilot")),
                et_versions={"kansas_2011_2015": "OpenET v2.0", "sw_nebraska": "OpenET v2.1",
                             "texas_high_plains": "OpenET v2.1", "kansas_2016_2024": "OpenET v2.1"},
                files=files)


WILD_MAX_G = 12     # enumeration only for the small western-edge samples (analysis_plan s10, 2026-11-30 decision 3)


def wild_enum(d, model, effect_col):
    """Wild cluster bootstrap-t with the null imposed, every Rademacher sign pattern over the county clusters
    enumerated (2^G fits; only for small G). Returns (p two-sided, patterns, smallest attainable p)."""
    import itertools
    from ..common import stats
    f, X, kept, fe, keep, _ = fit_model(d, model)
    j = kept.index(effect_col)
    t0 = f["beta"][j] / f["se"][j]
    Xr = np.delete(X, j, axis=1)
    y = d.y.to_numpy(float)
    fr = stats.fe_ols(y, Xr, fe=fe, cluster=d.county.to_numpy())
    r0 = fr["resid"]
    f0 = y - r0
    cl = np.unique(d.county.to_numpy(), return_inverse=True)[1]
    G = cl.max() + 1
    if G > WILD_MAX_G:          # 2^G refits: Nebraska's 32 clusters would need 4.3e9; t(G-1) inference applies there
        return float("nan"), 2 ** G, float("nan")
    ts = []
    for s in itertools.product((-1.0, 1.0), repeat=G):
        fs = stats.fe_ols(f0 + r0 * np.asarray(s)[cl], X, fe=fe, cluster=d.county.to_numpy())
        ts.append(fs["beta"][j] / fs["se"][j])
    ts = np.abs(np.asarray(ts))
    return float(np.mean(ts >= abs(t0) - 1e-12)), 2 ** G, 2.0 / 2 ** G


def selftest():
    """Model d absorbs D x Irr; c does not."""
    import pandas as pd
    rng = np.random.default_rng(1)
    n = 400
    d = pd.DataFrame(dict(cell_id=np.repeat(np.arange(40), 10).astype(str), year=np.tile(np.arange(10), 40),
                          irr=np.repeat(np.arange(40) % 2, 10).astype(float)))
    d["county"] = (d.cell_id.astype(int) // 8).astype(str)
    d["deficit_season_mm"] = rng.normal(400, 100, n).round()
    d["deficit_season_mm"] = d.groupby(["county", "year"]).deficit_season_mm.transform("first")
    for c in ("Abar", "rzws_mm", "corn_years"):
        d[c] = np.repeat(rng.uniform(10, 70, 40), 10)
    d["limit"] = 0.0
    d["y"] = rng.normal(size=n)
    assert "D_Irr" in fit_model(d, "d")[5] and "D_Irr" not in fit_model(d, "c")[5]


def main():
    import pandas as pd
    from .. import config as C
    from .. import decisions as Dd
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    selftest()
    os.makedirs(OUT, exist_ok=True)
    seed = Dd.value("D28")["seed"]
    led, sup, supc, res, inf, wa, mats = [], [], [], [], [], [], []
    for i, sample in enumerate(SAMPLES):
        d = PB.design(sample)
        led += ledger(sample)
        a, b = support(sample, d)
        sup.append(a)
        supc.append(b)
        r, info, m = fit_all(sample, d, np.random.default_rng([seed, i]))
        res += r
        inf += info
        mats += m
        wa += w_vs_a(sample)
        print(sample, "done", flush=True)
    res = pd.DataFrame(res)
    for name, t in (("ledger", pd.DataFrame(led)), ("support", pd.concat(sup)), ("support_county", pd.concat(supc)),
                    ("models", res), ("model_info", pd.DataFrame(inf)), ("w_vs_a", pd.DataFrame(wa)),
                    ("pool", pool(res))):
        t.to_csv(f"{OUT}/{name}.csv", index=False)
    np.savez_compressed(f"{OUT}/correction_matrices.npz", **{
        f"{m['sample']}__{m['errors']}_share{m['share']}__{k}__{j}": m[k] for j, m in enumerate(mats) for k in ("S", "G")})
    with open(f"{OUT}/manifest.json", "w") as fh:
        json.dump(manifest(SAMPLES), fh, indent=1)
    with open(f"{OUT}/formulas.md", "w", encoding="utf-8") as fh:
        fh.write("# Task 1 formulas and filters\n\n" + __doc__ + "\n\nPanel filters: primary_b.design (see its "
                 "docstring); thickness cap R10 70 m; usable thickness D25; ET validity >= 80% valid pixels in both "
                 "months (rep_et); county clusters; fixest factor = df_resid / (n - k).\n")
    u = res[(res.version == "uncorrected") & (res.se_type == "fixest")]
    print(u[["sample", "model", "effect", "contrast_mm", "lo_mm", "hi_mm", "n", "counties"]].round(2).to_string(index=False))
    print(pd.DataFrame(inf).to_string(index=False))


def support_ext(samples):
    """task1_ext/support.csv and support_county.csv for the extension samples (same support() as Task 1)."""
    import pandas as pd
    out = OUT.replace("task1", "task1_ext")
    sup, supc = [], []
    for sample in samples:
        a, b = support(sample, PB.design(sample))
        sup.append(a)
        supc.append(b)
    pd.concat(sup).to_csv(f"{out}/support.csv", index=False)
    pd.concat(supc).to_csv(f"{out}/support_county.csv", index=False)
    print(pd.concat(sup).round(1).to_string(index=False))


def main_ext(samples, tag=""):
    """Extension samples (descriptive): models a-d as Task 1, plus enumerated wild-cluster p-values; own folder
    (task1_ext<tag>, e.g. tag "_lim0" for the Nebraska zero-limit sensitivity)."""
    import pandas as pd
    from .. import config as C
    from .. import decisions as Dd
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = OUT.replace("task1", "task1_ext" + tag)
    os.makedirs(out, exist_ok=True)
    seed = Dd.value("D28")["seed"]
    res, inf, led, wild = [], [], [], []
    for i, sample in enumerate(samples):
        # section 7 rule, as Texas: projected diag(G)/diag(S) above 0.9 -> uncorrected test only (from support_sheet)
        from .rep_cells import RES
        sh = pd.read_csv(os.path.join(RES, sample, "support_sheet.csv")).set_index("item").value
        PB.CORRECT[sample] = float(sh["projected reliability diag(G)/diag(S), Option B"]) <= 0.9
        print(sample, "corrected versions reported:", PB.CORRECT[sample], flush=True)
        d = PB.design(sample)
        led += ledger(sample)
        r, info, _ = fit_all(sample, d, np.random.default_rng([seed, 100 + i]))
        res += r
        inf += info
        parts = {"a": d[d.irr > 0], "b": d[d.irr == 0], "c": d, "d": d}
        for m, col in (("a", "Abar_D"), ("b", "Abar_D"), ("c", "Abar_D_Irr"), ("d", "Abar_D_Irr")):
            p, n, pmin = wild_enum(parts[m].reset_index(drop=True), m, col)
            wild.append(dict(sample=sample, model=m, coefficient=col, wild_p=p, sign_patterns=n, smallest_p=pmin))
    for name, t in (("models", pd.DataFrame(res)), ("model_info", pd.DataFrame(inf)), ("ledger", pd.DataFrame(led)),
                    ("wild_cluster", pd.DataFrame(wild))):
        t.to_csv(f"{out}/{name}.csv", index=False)
    u = pd.DataFrame(res)
    u = u[(u.version == "uncorrected") & (u.se_type == "fixest")]
    print(u[["sample", "model", "effect", "contrast_mm", "lo_mm", "hi_mm", "n", "counties"]].round(2).to_string(index=False))
    print(pd.DataFrame(wild).round(3).to_string(index=False))


if __name__ == "__main__":
    import sys
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    tag = next((x[6:] for x in sys.argv[1:] if x.startswith("--tag=")), "")
    if "--support" in sys.argv:
        support_ext(a)                    # support counts only (Table 1, Figure 2), no model fits
    elif a:
        main_ext(a, tag)                  # extension samples by name, e.g. colorado_ext; --tag=_lim0
    else:
        main()
