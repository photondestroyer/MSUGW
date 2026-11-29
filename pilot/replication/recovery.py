"""Task 2 of 06_Aquifer Thickness and Evapotranspiration_Nov27.docx: recovery simulation, as pilot/recovery_plan.md
(committed before any draw). Models a-d of replication/models_ad.py on their observed effective rows.

Per sample, error case (none; base shares 0.25, 0.5, 1.0) and draw r (500, paired):
  baseline  y0 = fitted + residual x Rademacher sign per county (model d without its two thickness terms)
  planted   y(C, P) = y0 + C Z1 + P Z2,  Z1 = I (70 - Tc)/50 D/200,  Z2 = (70 - Tc)/50 D/200,  Tc = min(T, 70),
            T = estimated uncapped cell-mean thickness (assumed reference), C in {0,-5,-10,-20,-30}, P in {0,-5}
  error     one correlated error per cell (water-table SE + base SE x sqrt(share/0.5), sample correlograms) added
            before capping: measured A = T + e, Abar = min(A, 70)
  fits      a, b, c, d uncorrected; a, c, d corrected with the generating share (G = 0 without error), S - G
            recomputed from the measured A only (primary_b.corrected, 50 internal draws)
Ten scenarios from three fits (baseline, Z1, Z2): coefficients and residuals combined, the CR1 covariance rebuilt
from the combined cluster scores (never from standard errors); checked against direct fits on the first 5 draws.
Steps:  python -m pilot.replication.recovery check      exactness check (no baseline, noise or error)
        python -m pilot.replication.recovery run        draws (parallel, resumable parts; PILOT_WORKERS)
        python -m pilot.replication.recovery summary    tables (recovery_plan.md section 7)
Writes parts to pilot_out/_main/nov27_task2/parts/; tables to pilot/results/nov27_plan/task2/.
"""
import os
import sys

import numpy as np

from . import models_ad as MA
from . import primary_b as PB

SEED = 20261114                                    # registered decision D28 (recovery_plan.md section 6)
SAMPLES = MA.SAMPLES
CASES = [("none", 0.0), ("share 0.25", 0.25), ("share 0.5", 0.5), ("share 1.0", 1.0)]
CS, PS = (0.0, -5.0, -10.0, -20.0, -30.0), (0.0, -5.0)
SCEN = [(c, p) for c in CS for p in PS]
N_DRAWS = int(os.environ.get("REP_DRAWS", "500"))
CHUNK = 10
TARGET_COL = {"a": "Abar_D", "b": "Abar_D", "c": "Abar_D_Irr", "d": "Abar_D_Irr"}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "nov27_plan", "task2")


def target(model, C, P):
    return {"a": C + P, "b": P, "c": C, "d": C}[model]


def parts_dir():
    from .. import config as C
    d = f"{C.LOCAL_OUT}/_main/nov27_task2/parts"
    os.makedirs(d, exist_ok=True)
    return d


_CTX = {}


def setup(sample):
    """Everything fixed across draws for one sample (cached per process)."""
    if sample in _CTX:
        return _CTX[sample]
    import pandas as pd
    from ..common import stats
    from ..phase3.stage1 import fit_rho
    from .rep_cells import RES
    d = PB.design(sample)
    rows = {"a": np.flatnonzero(d.irr.to_numpy() > 0), "b": np.flatnonzero(d.irr.to_numpy() == 0),
            "c": np.arange(len(d)), "d": np.arange(len(d))}
    keep = {}
    for m in "abcd":
        f, X, kept, fe, k, _ = MA.fit_model(d.iloc[rows[m]].reset_index(drop=True), m)
        assert f["n"] == len(rows[m]), (sample, m)                 # the observed effective rows (all finite)
        keep[m] = (k, kept)
    # baseline: model d without Abar x D x I and Abar x D
    kd = keep["d"][0].copy()
    kd[:2] = False
    fb = stats.fe_ols(d.y.to_numpy(float), MA.X_cd(d)[:, kd], fe=MA.effects(d, "d"), cluster=d.county.to_numpy())
    resid = fb["resid"]
    fitted = d.y.to_numpy(float) - resid
    T = d.A_raw.to_numpy(float)
    Tc = np.minimum(T, PB.CAP)
    D_, I = d.deficit_season_mm.to_numpy(float), d.irr.to_numpy(float)
    g = (PB.CAP - Tc) / 50 * D_ / 200
    Z = np.column_stack([I * g, g])
    cu = d.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070", "wse", "bse"]].reset_index(drop=True)
    code = d.cell_id.map({c: i for i, c in enumerate(cu.cell_id)}).to_numpy()
    if sample.startswith("kansas"):
        cg = pd.read_csv(os.path.join(os.path.dirname(RES), "stage1", "correlograms.csv"))
    else:
        cg = pd.read_csv(f"{RES}/{sample}/correlograms.csv")
    rho_w = fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
    rho_b = fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
    county = pd.factorize(d.county)[0]
    fes = {m: MA.effects(d.iloc[rows[m]].reset_index(drop=True), m) for m in "abcd"}
    Zw = {m: stats.within(Z[rows[m]], fes[m]) for m in "abcd"}       # the planted columns do not change
    ctx = dict(d=d, rows=rows, keep=keep, fes=fes, Zw=Zw, fitted=fitted, resid=resid, T=T, Z=Z, cu=cu, code=code,
               rho_w=rho_w, rho_b=rho_b, county=county, n_county=int(county.max()) + 1, Xw_none={})
    _CTX[sample] = ctx
    return ctx


def builder(m):
    return MA.X_a if m in ("a", "b") else MA.X_cd


def ols_parts(Xw, Yw, cl):
    """bread, B (k x 3) and the cluster scores (3 x G x k) of the three within-transformed outcomes."""
    bread = np.linalg.pinv(Xw.T @ Xw)
    B = bread @ (Xw.T @ Yw)
    E = Yw - Xw @ B
    G = cl.max() + 1
    S = np.stack([np.stack([np.bincount(cl, weights=Xw[:, j] * E[:, s], minlength=G) for j in range(Xw.shape[1])], 1)
                  for s in range(Yw.shape[1])])
    return bread, B, S


def combos(bread, B, S, n, k, n_fe, G):
    """Coefficients and CR1 covariances (as stats.fe_ols) of every scenario from the three-fit parts."""
    dof = max(n - k - n_fe, 1)
    fac = (G / max(G - 1, 1)) * ((n - 1) / dof)
    out = []
    for C, P in SCEN:
        w = np.array([1.0, C, P])
        Sc = np.tensordot(w, S, axes=1)
        out.append((C, P, B @ w, bread @ (Sc.T @ Sc) @ bread * fac))
    return out, dof


def contrast(b, cov, j, dof, n, k, G):
    """Contrast, fixest-type SE and t(G - 1) interval of coefficient j (models_ad.contrasts form)."""
    from ..common import stats
    fx = dof / max(n - k, 1)
    est = float(b[j]) * MA.K
    se = float(np.sqrt(max(cov[j, j] * fx, 0))) * abs(MA.K)
    lo, hi = stats.ci95(est, se, G)
    return est, se, float(lo), float(hi)


def one_draw(sample, si, ci, r, verify=False):
    """All models, versions and scenarios of one draw x error case; returns (rows, diagnostics)."""
    from ..common import stats
    ctx = setup(sample)
    case, share = CASES[ci]
    # per-draw child streams (recovery_plan.md section 9, 2026-11-29): signs shared by all error cases of a draw
    rs_sign = np.random.default_rng(np.random.SeedSequence([SEED, si, 99]).spawn(N_DRAWS)[r])
    rs_err, rs_corr = np.random.default_rng(np.random.SeedSequence([SEED, si, ci]).spawn(N_DRAWS)[r]).spawn(2)
    s = rs_sign.choice([-1.0, 1.0], size=ctx["n_county"])
    y0 = ctx["fitted"] + ctx["resid"] * s[ctx["county"]]
    d = ctx["d"]
    if share > 0:
        from ..phase3.stage1 import correlated_draws
        cu = ctx["cu"]
        u = correlated_draws(cu, cu.wse.to_numpy(), cu.bse.to_numpy() * np.sqrt(share / 0.5), ctx["rho_w"],
                             ctx["rho_b"], 1, rs_err)[0]
        A = ctx["T"] + u[ctx["code"]]
        dm = d.assign(A_raw=A, Abar=np.minimum(A, PB.CAP))
        neg = int((ctx["T"][~d.cell_id.duplicated().to_numpy()] + u < 0).sum())
    else:
        dm, neg = d, 0
    rows, diag = [], dict(sample=sample, case=case, draw=r, negative_measured_cells=neg)
    for m in "abcd":
        ix = ctx["rows"][m]
        keep, kept = ctx["keep"][m]
        part = dm.iloc[ix].reset_index(drop=True)
        X = builder(m)(part)[:, keep]
        fe = ctx["fes"][m]
        if share == 0 and m in ctx["Xw_none"]:
            Xw = ctx["Xw_none"][m]
        else:
            Xw = stats.within(X, fe)
            if share == 0:
                ctx["Xw_none"][m] = Xw
        Yw = np.column_stack([stats.within(y0[ix], fe), ctx["Zw"][m]])
        cl = np.unique(part.county.to_numpy(), return_inverse=True)[1]
        n, k, G = len(ix), X.shape[1], int(cl.max()) + 1
        n_fe = sum(len(np.unique(g)) for g in fe) - (len(fe) - 1)
        bread, B, S = ols_parts(Xw, Yw, cl)
        sc, dof = combos(bread, B, S, n, k, n_fe, G)
        j = kept.index(TARGET_COL[m])
        tcols = [i for i, nm in enumerate(kept) if nm.startswith("Abar")]
        diag[f"{m}_remaining_sd"] = float(np.mean([Xw[:, i].std() for i in tcols]))
        Li = None
        if m != "b":
            if share > 0:
                T = part.deficit_season_mm.to_numpy(float)[:, None] if m == "a" else None
                fc, extra = PB.corrected(sample, part, dict(beta=np.eye(k), cov=np.eye(k)), X, fe, share, rs_corr,
                                         T=T)                       # beta = I returns the correction matrix itself
                Li = None if fc is None else fc["beta"]
                diag.update({f"{m}_{key}": v for key, v in extra.items() if key.startswith(("min_eig", "diagG"))})
            else:
                Li = np.eye(k)                                       # G = 0: corrected equals uncorrected
        for C, P, b, cov in sc:
            if verify:                                               # direct fit of this scenario
                f = stats.fe_ols(y0[ix] + C * ctx["Z"][ix, 0] + P * ctx["Z"][ix, 1], X, fe=fe, cluster=cl)
                assert np.allclose(f["beta"], b, rtol=1e-8, atol=1e-12), (sample, case, r, m, C, P, "beta")
                assert np.allclose(f["se"], np.sqrt(np.clip(np.diag(cov), 0, None)), rtol=1e-8, atol=1e-12), \
                    (sample, case, r, m, C, P, "se")
            tg = target(m, C, P)
            versions = [("uncorrected", b, cov)]
            if m != "b":
                versions.append(("corrected", None if Li is None else Li @ b, None if Li is None else Li @ cov @ Li.T))
            for ver, bb, cc in versions:
                base = dict(sample=sample, case=case, draw=r, model=m, version=ver, C=C, P=P, target=tg)
                if bb is None or not np.isfinite(bb).all() or not np.isfinite(cc).all():
                    rows.append(dict(base, failed=True))
                    continue
                est, se, lo, hi = contrast(bb, cc, j, dof, n, k, G)
                rows.append(dict(base, failed=False, est=est, se=se, lo=lo, hi=hi))
    return rows, diag


def exactness():
    """Planted effect alone, true thickness, no baseline and no noise: every target to 1e-6 mm (plan section 4)."""
    from ..common import stats
    for sample in SAMPLES:
        ctx = setup(sample)
        d = ctx["d"]
        for m in "abcd":
            ix, (keep, kept) = ctx["rows"][m], ctx["keep"][m]
            part = d.iloc[ix].reset_index(drop=True).assign(Abar=np.minimum(ctx["T"][ix], PB.CAP))
            X = builder(m)(part)[:, keep]
            cl = np.unique(part.county.to_numpy(), return_inverse=True)[1]
            for C, P in SCEN:
                f = stats.fe_ols(C * ctx["Z"][ix, 0] + P * ctx["Z"][ix, 1], X, fe=ctx["fes"][m], cluster=cl)
                est = float(f["beta"][kept.index(TARGET_COL[m])]) * MA.K
                if abs(est - target(m, C, P)) > 1e-6:
                    raise SystemExit(f"exactness FAILED: {sample} {m} C={C} P={P}: {est} vs {target(m, C, P)}")
        print(sample, "exact recovery: all models and scenarios within 1e-6 mm", flush=True)


def _job(args):
    import pandas as pd
    sample, si, ci, r0 = args
    p = f"{parts_dir()}/{sample}__{CASES[ci][0].replace(' ', '')}__{r0:04d}.parquet"
    if os.path.exists(p):
        return p
    rows, diags = [], []
    for r in range(r0, min(r0 + CHUNK, N_DRAWS)):
        a, b = one_draw(sample, si, ci, r, verify=r < 5)
        rows += a
        diags.append(b)
    pd.DataFrame(diags).to_parquet(p.replace(".parquet", "__diag.parquet"), index=False)
    pd.DataFrame(rows).to_parquet(p, index=False)                    # written last: marks the chunk done
    return p


def run():
    from multiprocessing import Pool
    jobs = [(s, si, ci, r0) for si, s in enumerate(SAMPLES) for ci in range(len(CASES))
            for r0 in range(0, N_DRAWS, CHUNK)]
    todo = [j for j in jobs if not os.path.exists(
        f"{parts_dir()}/{j[0]}__{CASES[j[2]][0].replace(' ', '')}__{j[3]:04d}.parquet")]
    print(f"{len(todo)} of {len(jobs)} chunks to run ({CHUNK} draws each)", flush=True)
    with Pool(int(os.environ.get("PILOT_WORKERS", "4"))) as pool:
        for i, p in enumerate(pool.imap_unordered(_job, todo), 1):
            print(f"  {i}/{len(todo)} {os.path.basename(p)}", flush=True)


def summary():
    """Performance tables of recovery_plan.md section 7."""
    import glob
    import pandas as pd
    os.makedirs(OUT, exist_ok=True)
    fs = [f for f in glob.glob(f"{parts_dir()}/*.parquet") if not f.endswith("__diag.parquet")]
    t = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    dg = pd.concat([pd.read_parquet(f) for f in glob.glob(f"{parts_dir()}/*__diag.parquet")], ignore_index=True)
    key = ["sample", "model", "version", "case", "C", "P", "target"]

    def rate(x, n):
        p = float(x.sum() / n)
        return p, float(np.sqrt(p * (1 - p) / n))

    rows = []
    for k, g in t.groupby(key):
        v = g[~g.failed]
        nv, na = len(v), len(g)
        r = dict(zip(key, k), draws=na, valid=nv, failed=na - nv)
        if nv:
            err = v.est - r["target"]
            cov = (v.lo <= r["target"]) & (r["target"] <= v.hi)
            det, rej = v.hi < 0, (v.hi < 0) | (v.lo > 0)
            r.update(bias=float(err.mean()), bias_mcse=float(err.std(ddof=1) / np.sqrt(nv)) if nv > 1 else np.nan,
                     rmse=float(np.sqrt((err ** 2).mean())))
            r["coverage"], r["coverage_mcse"] = rate(cov, nv)
            r["coverage_all"] = float(cov.sum() / na)
            r["detect"], r["detect_mcse"] = rate(det, nv)
            r["detect_all"] = float(det.sum() / na)
            if r["target"] == 0:
                r["reject_any"], r["reject_any_mcse"] = rate(rej, nv)
                r["reject_neg"], r["reject_neg_mcse"] = rate(det, nv)
            else:
                r["effect_ratio"] = float(v.est.mean() / r["target"])
        rows.append(r)
    perf = pd.DataFrame(rows)
    perf.to_csv(f"{OUT}/performance.csv", index=False)
    # detection brackets: c and d, P = 0, recorded for every run with the strict calibration rule (plan section 7)
    br = []
    for (s, m, ver, case), g in perf[perf.model.isin(["c", "d"]) & (perf.P == 0)].groupby(
            ["sample", "model", "version", "case"]):
        g = g.set_index("C")
        null = g.loc[0.0]
        band = 1.959964 * np.sqrt(0.05 * 0.95 / max(null.valid, 1))
        calibrated = bool(abs(null.get("reject_any", np.nan) - 0.05) <= band and (g.coverage >= 0.925).all())
        sizes = [c for c in CS if c != 0]
        hit = [c for c in sizes if g.loc[c, "detect_all"] >= 0.8]
        if not hit:
            bracket = "> 30 mm"
        else:
            i = sizes.index(hit[0])
            bracket = f"<= {abs(hit[0]):g} mm" if i == 0 else f"{abs(sizes[i - 1]):g}-{abs(hit[0]):g} mm"
        br.append(dict(sample=s, model=m, version=ver, case=case, bracket_80pct=bracket,
                       calibrated="pass" if calibrated else "fail", null_reject_any=null.get("reject_any"),
                       null_band=f"{0.05 - band:.3f}-{0.05 + band:.3f}", min_coverage=float(g.coverage.min()),
                       **{f"detect_all_C{abs(c):g}": float(g.loc[c, "detect_all"]) for c in sizes}))
    pd.DataFrame(br).to_csv(f"{OUT}/brackets.csv", index=False)
    q = dg.drop(columns=["draw"]).groupby(["sample", "case"]).quantile([0.05, 0.5, 0.95]).unstack()
    q.columns = [f"{a}_q{int(b * 100)}" for a, b in q.columns]
    q.reset_index().to_csv(f"{OUT}/diagnostics.csv", index=False)
    print(pd.DataFrame(br).to_string(index=False))


if __name__ == "__main__":
    from .. import config as C
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    step = sys.argv[1] if len(sys.argv) > 1 else "check"
    {"check": exactness, "run": run, "summary": summary}[step]()
