"""Option B, the PRIMARY TEST (analysis_plan.md sections 4, 5, 8): irrigated minus rainfed. Confirmatory samples:
Kansas 2011-2015 (OpenET v2.0), SW Nebraska and Texas High Plains (v2.1, 2016-2024); each reported alone, then
the inverse-variance pool of the uncorrected contrasts (Kansas 2011-15 admitted by the version check, R11).

Rows: cohort and rainfed cell-years with a usable mean thickness (D25 15 m, R09; poor cell-years left out).
Outcome W: July + August ensemble ET over the whole cell (mm; >= 80% valid pixels in both months; rep_et).
Model: cell effects and county-by-year effects;
   Abar x D x Irr (target), Abar x D, rzws x D, rzws x D x Irr, corn years x D, corn years x D x Irr,
   limit, limit x D, limit x Irr, limit x D x Irr                  (D = seasonal deficit, Irr = cohort)
Columns left with no variation after the fixed effects (a limit constant within every cell) are dropped and
listed. Errors clustered by county; t with G - 1 df below 50 counties; current and fixest small-sample factors.
Contrast: beta[Abar x D x Irr] x (20 - 70) x 200 mm. Expected sign negative. Evidence: 95% interval of the
uncorrected contrast excluding zero with a negative sign.
Corrected for thickness error (the size, not the test): per-cell errors drawn with the sample's own correlograms,
through the 70 m cap (R10), base-error share 0.5 (and 0.25, 1.0); reported only when the smallest eigenvalue of
S - G is positive, with diag(G)/diag(S). Texas: uncorrected only (projected reliability > 0.9, section 7).
Robustness: leave one county out, leave one year out (uncorrected).
Writes pilot/results/complete_round_2026_11/replication/primary_B/{results.csv,loo.csv,pool.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.primary_b
"""
import os

import numpy as np

A_LO, A_HI, PER_MM, CAP = 20.0, 70.0, 200.0, 70.0
K = (A_LO - A_HI) * PER_MM
SAMPLES = ["kansas_2011_2015", "sw_nebraska", "texas_high_plains"]
# REP_SAMPLES=kansas_2016_2024: run that exploratory sample alone (never pooled); outputs get a _<sample> suffix
ONLY = os.environ.get("REP_SAMPLES", "")
if ONLY:
    SAMPLES = ONLY.split(",")
CORRECT = {"kansas_2011_2015": True, "sw_nebraska": True, "texas_high_plains": False, "kansas_2016_2024": True}
NAMES = ["Abar_D_Irr", "Abar_D", "rzws_D", "rzws_D_Irr", "corn_D", "corn_D_Irr", "limit", "limit_D", "limit_Irr",
         "limit_D_Irr"]
# REP_DXIRR=1: the completed model, adding D x Irr (the lower-order term the registered list omits; plan section 10,
# 2026-11-25, after the results). Appended last so the thickness columns stay 0 and 1 for the correction.
DXIRR = os.environ.get("REP_DXIRR") == "1"
if DXIRR:
    NAMES = NAMES + ["D_Irr"]
# REP_NECSD=1: Nebraska thickness rebuilt with UNL-CSD wells added (thickness_cell_year_necsd.parquet; plan section
# 10, 2026-11-25, after the results). Kansas and Texas are unchanged. The error correction keeps the registered
# Nebraska correlograms (shortcut: not re-derived from the NECSD validation; upgrade if the NECSD run is adopted).
NECSD = os.environ.get("REP_NECSD") == "1"
SUFFIX = ("_dxirr" if DXIRR else "") + ("_necsd" if NECSD else "")


def design(sample, et_cols=(), require_y=True):
    """Cell-years with outcome W (y), Abar (mean A of usable cell-years, capped), D, controls, limit, Irr.
    et_cols: further et_cell_year columns to carry (secondary tests); require_y=False keeps rows without W."""
    import pandas as pd
    from .. import config as C
    big = f"{C.LOCAL_OUT}/_main/replication/{sample}"
    E = C.ET_ENSEMBLE
    cells = pd.read_parquet(f"{big}/cells.parquet", columns=["cell_id", "county", "role", "rzws_mm", "corn_years",
                                                             "x5070", "y5070", "crop_class"])
    cells = cells[cells.role.isin(["cohort", "rainfed"])].copy()
    cells["county"] = cells.county.astype(str)
    lim = pd.read_parquet(f"{big}/limits_cell_year.parquet", columns=["cell_id", "year", "limit"])
    years = sorted(lim.year.unique())
    th = pd.read_parquet(f"{big}/thickness_cell_year{'_necsd' if NECSD and sample == 'sw_nebraska' else ''}.parquet")
    th = th[th.year.isin(years) & ~th.A_poor.astype(bool)]
    cq = th.groupby("cell_id").agg(A_raw=("A_m", "mean"), wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                   bse=("base_se_m", "first")).reset_index()
    cq["Abar"] = cq.A_raw.clip(upper=CAP)
    w = pd.read_parquet(f"{big}/weather_county_year.parquet")[["county", "year", "deficit_season_mm"]]
    w["county"] = w.county.astype(str)
    et = pd.read_parquet(f"{big}/et_cell_year.parquet",
                         columns=["cell_id", "year", f"{E}_all_julaug", *[c for c in et_cols if c != f"{E}_all_julaug"]])
    d = (th[["cell_id", "year"]].merge(cells, on="cell_id").merge(cq, on="cell_id")
           .merge(w, on=["county", "year"]).merge(lim, on=["cell_id", "year"]).merge(et, on=["cell_id", "year"]))
    d = d.rename(columns={f"{E}_all_julaug": "y"})
    d["irr"] = (d.role == "cohort").astype(float)
    d["limit"] = d.limit.astype(float)
    need = ["Abar", "rzws_mm", "corn_years", "deficit_season_mm"] + (["y"] if require_y else [])
    keep = np.isfinite(d[need].to_numpy(float)).all(1)
    return d[keep].reset_index(drop=True)


def X_of(d):
    D_, I = d.deficit_season_mm.to_numpy(float), d.irr.to_numpy(float)
    A, rz, cn, L = (d[c].to_numpy(float) for c in ("Abar", "rzws_mm", "corn_years", "limit"))
    cols = [A * D_ * I, A * D_, rz * D_, rz * D_ * I, cn * D_, cn * D_ * I, L, L * D_, L * I, L * D_ * I]
    return np.column_stack(cols + ([D_ * I] if DXIRR else []))


def fit(d, fe_keep=None):
    """Uncorrected fit; returns (fit dict, X of kept columns, kept names, fe list, keep mask)."""
    from ..common import stats
    X = X_of(d)
    fe = [d.cell_id.to_numpy(), (d.county + "_" + d.year.astype(str)).to_numpy()]
    if fe_keep is None:
        Xw = stats.within(X, fe)
        keep = Xw.std(axis=0) > 1e-9 * np.maximum(X.std(axis=0), 1e-12)
    else:
        keep = fe_keep.copy()
    keep[0] = keep[1] = True                                       # the thickness terms are never dropped
    f = stats.fe_ols(d.y.to_numpy(float), X[:, keep], fe=fe, cluster=d.county.to_numpy())
    return f, X[:, keep], [n for n, k in zip(NAMES, keep) if k], fe, keep


def contrast_rows(f, sample, version, extra=None):
    from ..common import stats
    fx = f["df_resid"] / max(f["n"] - len(f["beta"]), 1)
    out = []
    for se_t, sc in (("current", 1.0), ("fixest", fx)):
        se = float(np.sqrt(max(f["cov"][0, 0] * sc, 0))) * abs(K)
        lo, hi = stats.ci95(float(f["beta"][0] * K), se, f["n_clusters"])
        out.append(dict(sample=sample, version=version, se_type=se_t, contrast_mm=float(f["beta"][0] * K),
                        se_mm=se, lo_mm=float(lo), hi_mm=float(hi), **(extra or {})))
    return out


HEAD_SE = "fixest"     # Next stpes.docx item 6: fixest/xtreg small-sample factor first, current beside it (2026-11-26)


def corrected(sample, d, f, X, fe, share, rs, T=None, independent=False, mats=None):
    """Errors-in-variables correction of the thickness columns (the first T.shape[1] columns of X; T = their factors
    of Abar, Option B's [D x Irr, D] by default); (None, info) when S - G is not positive. independent=True draws the
    per-cell errors without spatial correlation (Next stpes.docx item 5); mats (a list) collects S and G (item 4)."""
    import pandas as pd
    from ..common import stats
    from ..phase3.stage1 import correlated_draws, fit_rho, gram
    from .rep_cells import RES
    if sample.startswith("kansas"):                       # Kansas Stage 1 correlograms (both Kansas samples)
        cg = pd.read_csv(os.path.join(os.path.dirname(RES), "stage1", "correlograms.csv"))
    else:
        cg = pd.read_csv(f"{RES}/{sample}/correlograms.csv")
    rho_w = fit_rho(cg[cg.field.str.startswith("water")].to_dict("records"))
    rho_b = fit_rho(cg[cg.field.str.startswith("aquifer")].to_dict("records"))
    cu = d.drop_duplicates("cell_id")[["cell_id", "county", "x5070", "y5070", "wse", "bse", "A_raw"]]
    cu = cu.reset_index(drop=True)
    sb = cu.bse.to_numpy() * np.sqrt(share / 0.5)
    u = (rs.normal(size=(50, len(cu))) * np.sqrt(cu.wse.to_numpy() ** 2 + sb ** 2) if independent
         else correlated_draws(cu, cu.wse.to_numpy(), sb, rho_w, rho_b, 50, rs))
    a = cu.A_raw.to_numpy()
    draws = np.minimum(a, CAP)[None, :] - np.minimum(a[None, :] - u, CAP)          # R10
    code = d.cell_id.map({c: i for i, c in enumerate(cu.cell_id)}).to_numpy()
    if T is None:
        D_, I = d.deficit_season_mm.to_numpy(float), d.irr.to_numpy(float)
        T = np.column_stack([D_ * I, D_])                           # the factors of Abar in columns 0 and 1
    Xw = stats.within(X, fe)
    S = Xw.T @ Xw
    G = gram(T, fe, draws[:, code], X.shape[1] - T.shape[1])
    M = S - G
    lam = float(np.linalg.eigvalsh((M + M.T) / 2).min())
    extra = dict(min_eig_S_minus_G=lam, diagG_over_S=float(G[0, 0] / S[0, 0]), base_share=share,
                 errors="independent" if independent else "spatial",
                 **{f"diagG_over_S_col{j}": float(G[j, j] / S[j, j]) for j in range(1, T.shape[1])})
    if mats is not None:
        mats.append(dict(sample=sample, share=share, errors=extra["errors"], S=S, G=G))
    if lam <= 0:
        return None, extra
    Li = np.linalg.pinv(np.linalg.pinv(S) @ M)
    return dict(f, beta=Li @ f["beta"], cov=Li @ f["cov"] @ Li.T), extra


def main():
    import pandas as pd
    from scipy import stats as st
    from .. import config as C
    from .. import decisions as D
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/primary_B{SUFFIX}" + (f"_{ONLY.replace(',', '_')}" if ONLY else "")
    os.makedirs(out, exist_ok=True)
    print("model:", "completed (+ D x Irr)" if DXIRR else "as registered", "->", out, flush=True)
    rs = np.random.default_rng(D.value("D28")["seed"])
    rows, loo, meta, mats = [], [], [], []
    for sample in SAMPLES:
        d = design(sample)
        f, X, names, fe, keep = fit(d)
        wy = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/weather_county_year.parquet")
        dry = d[["county", "year"]].drop_duplicates().merge(wy.assign(county=wy.county.astype(str)),
                                                            on=["county", "year"])
        info = dict(n=f["n"], cells=int(d.cell_id.nunique()), cohort_cells=int(d[d.irr > 0].cell_id.nunique()),
                    rainfed_cells=int(d[d.irr == 0].cell_id.nunique()), counties=f["n_clusters"],
                    years=f"{d.year.min()}-{d.year.max()}", dry_county_years=int(dry.dry_season.astype(bool).sum()),
                    columns=" ".join(names), dropped=" ".join(n for n, k in zip(NAMES, keep) if not k) or "none")
        meta.append(dict(sample=sample, **info))
        rows += contrast_rows(f, sample, "uncorrected")
        # the draws of the first three versions keep their order, so earlier results reproduce exactly;
        # Texas: diagnostics only (section 7 rule: projected error share above 0.9 -> uncorrected only)
        for share, indep in ((0.5, False), (0.25, False), (1.0, False), (0.5, True)):
            if not CORRECT[sample] and indep:
                continue
            ver = f"corrected ({'independent errors, ' if indep else ''}share {share})"
            fc, extra = corrected(sample, d, f, X, fe, share, rs, independent=indep, mats=mats)
            if fc is None or not CORRECT[sample]:
                rows.append(dict(sample=sample, version=ver, **extra,
                                 note="S - G not positive definite" if fc is None else
                                 "not reported: projected error share above 0.9 (plan section 7)"))
            else:
                rows += contrast_rows(fc, sample, ver, extra)
        for kind, col in (("county", "county"), ("year", "year")):
            for v in sorted(d[col].unique()):
                s = d[d[col] != v].reset_index(drop=True)
                fl, *_ = fit(s, fe_keep=keep)
                se_c = float(np.sqrt(max(fl["cov"][0, 0], 0))) * abs(K)
                loo.append(dict(sample=sample, left_out=f"{kind} {v}", contrast_mm=float(fl["beta"][0] * K), se_mm=se_c,
                                se_fixest_mm=se_c * np.sqrt(fl["df_resid"] / max(fl["n"] - len(fl["beta"]), 1))))
        r = [x for x in rows if x["sample"] == sample and x["version"] == "uncorrected"
             and x["se_type"] == HEAD_SE][0]
        print(f"{sample}: contrast {r['contrast_mm']:.2f} mm [{r['lo_mm']:.2f}, {r['hi_mm']:.2f}]; {info}", flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(f"{out}/results.csv", index=False)
    pd.DataFrame(loo).to_csv(f"{out}/loo.csv", index=False)
    pd.DataFrame(meta).to_csv(f"{out}/samples.csv", index=False)

    np.savez_compressed(f"{out}/correction_matrices.npz", **{
        f"{m['sample']}__{m['errors']}_share{m['share']}__{k}": m[k] for m in mats for k in ("S", "G")})
    # pools of the uncorrected contrasts, each SE type: inverse-variance (fixed effect) and DerSimonian-Laird
    prow = []
    for se_t in (HEAD_SE, "current"):
        u = res[(res.version == "uncorrected") & (res.se_type == se_t)].set_index("sample")
        w = 1 / u.se_mm ** 2
        mu = float((w * u.contrast_mm).sum() / w.sum())
        se = float(np.sqrt(1 / w.sum()))
        Q = float((w * (u.contrast_mm - mu) ** 2).sum())
        dfq = len(u) - 1
        I2 = max(0.0, (Q - dfq) / Q) if Q > 0 else 0.0
        tau2 = max(0.0, (Q - dfq) / (w.sum() - (w ** 2).sum() / w.sum())) if dfq else 0.0
        wr = 1 / (u.se_mm ** 2 + tau2)
        mr, sr = float((wr * u.contrast_mm).sum() / wr.sum()), float(np.sqrt(1 / wr.sum()))
        base = dict(samples=", ".join(u.index), se_type=se_t, Q=Q, Q_df=dfq,
                    Q_p=float(st.chi2.sf(Q, dfq)) if dfq else np.nan, I2=I2, tau2=tau2)
        prow += [dict(base, pool="fixed effect (inverse variance)", contrast_mm=mu, se_mm=se,
                      lo_mm=mu - 1.959964 * se, hi_mm=mu + 1.959964 * se),
                 dict(base, pool="random effects (DerSimonian-Laird)", contrast_mm=mr, se_mm=sr,
                      lo_mm=mr - 1.959964 * sr, hi_mm=mr + 1.959964 * sr)]
    pool = pd.DataFrame(prow)
    pool.to_csv(f"{out}/pool.csv", index=False)
    lo = pd.DataFrame(loo).groupby("sample").contrast_mm.agg(["min", "max"]).reset_index()
    title = ("# Option B, completed model: + D x Irr (departure 2026-11-25, after the results; NOT the registered model)"
             if DXIRR else "# Option B primary test (confirmatory)")
    if NECSD:
        title += " - Nebraska thickness with UNL-CSD wells (after the results)"
    lines = [title, "", __doc__, "", "## Samples", "",
             pd.DataFrame(meta).to_string(index=False), "",
             "## Contrasts (mm, 20 m vs 70 m per 200 mm deficit; irrigated minus rainfed)", "",
             res.round(3).to_string(index=False), "", "## Pools (uncorrected; fixest SE first, current SE beside)", "",
             pool.round(3).to_string(index=False), "", "## Leave-one-out range of the uncorrected contrast", "",
             lo.round(2).to_string(index=False)]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
