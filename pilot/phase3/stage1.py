"""Round 2, Stage 1 (Next steps.docx): Kansas 2016-2024, correct the uncertainty. EXPLORATORY (the Kansas result
was seen on 17 November); the frozen run and its folders are not changed.

  1  The thickness x seasonal-deficit term already fitted (main_estimates.csv), every ET output, as thin minus thick
     between the 90th-percentile and the median seasonal deficit.
  2  Thickness: each cell's mean A over the sample years in every interaction; no A main effect (the year-to-year
     change at a cell is as small as its year-to-year error).
  3  Thickness error drawn once per cell; spatial correlograms of the held-out water-table errors and of the USGS
     minus KGS base difference at 0-2, 2-5, 5-10, 10-20, 20-40 km; an exponential with nugget fitted to each; errors
     drawn with that correlation, county by county (Cholesky).
  4  Every corrected fit reports diag(G)/diag(S) and the smallest eigenvalue of S - G (S = observed moment matrix,
     G = expected-error matrix); when it is not positive only the uncorrected estimate is reported.
  5  Versions: uncorrected (the test); independent per-cell errors; spatially correlated errors with the KGS share of
     the base-error variance at 0.5 (D24), 0.25 and 1.0 (the size of the effect).
  6  Standard errors: current (absorbed effects in the small-sample factor) and fixest / Stata xtreg (left out, as
     they are nested in the county clusters).
  7  Leave one county out, then one year out, for the two main contrasts; the yearly thin-to-thick gap against that
     year's deficit; each county's thickness range and cells under 30 m and over 50 m.
  8  Figure 1 with t-quantile bars and no group of fewer than 3 counties; descriptive deficit curves relabelled.
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.stage1
"""
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "complete_round_2026_11", "stage1")
BINS = [0, 2, 5, 10, 20, 40]
R_DRAWS = 50
LEAVES_OUT = ("Intervals leave out: the differences between ET models (shown model by model, not combined) and "
              "the error in S (soil-moisture state); thickness error enters only where corrected.")


# ------------------------------------------------------------------------------------------- correlograms
def correlogram(xy, v, max_pairs=400000, seed=0, groups=None):
    """Correlation of v between point pairs by distance bin (km); pairs only within the same group (e.g. year)."""
    from scipy.spatial import cKDTree
    rs = np.random.default_rng(seed)
    v = np.asarray(v, float) - np.nanmean(v)
    groups = np.zeros(len(v), int) if groups is None else np.asarray(groups)
    I, J = [], []
    for g in np.unique(groups):
        ix = np.where(groups == g)[0]
        pr = cKDTree(xy[ix]).query_pairs(BINS[-1] * 1000.0, output_type="ndarray")
        I.append(ix[pr[:, 0]])
        J.append(ix[pr[:, 1]])
    I, J = np.concatenate(I), np.concatenate(J)
    if len(I) > max_pairs:
        k = rs.choice(len(I), max_pairs, replace=False)
        I, J = I[k], J[k]
    h = np.hypot(*(xy[I] - xy[J]).T) / 1000.0
    ok = np.isfinite(v[I]) & np.isfinite(v[J])
    rows = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        m = ok & (h >= lo) & (h < hi)
        rows.append(dict(lo_km=lo, hi_km=hi, mid_km=(lo + hi) / 2, pairs=int(m.sum()),
                         corr=float(np.corrcoef(v[I][m], v[J][m])[0, 1]) if m.sum() > 30 else np.nan))
    return rows


def fit_rho(rows):
    """rho(h) = c * exp(-h / r) for h > 0, rho(0) = 1 (nugget 1 - c): positive definite for 0 <= c <= 1."""
    from scipy.optimize import least_squares
    r = [x for x in rows if np.isfinite(x["corr"])]
    h, y, w = (np.array([x[k] for x in r], float) for k in ("mid_km", "corr", "pairs"))
    f = least_squares(lambda p: np.sqrt(w) * (p[0] * np.exp(-h / p[1]) - y), [min(max(y[0], 0.1), 1.0), 10.0],
                      bounds=([0.0, 0.1], [1.0, 500.0]))
    return dict(c=float(f.x[0]), range_km=float(f.x[1]))


def correlated_draws(cells, sw, sb, rho_w, rho_b, R, rs):
    """Per-cell errors (R x n): water-table part sd sw and base part sd sb, each spatially correlated by its fitted
    rho within the cell's county (independent between counties)."""
    from scipy.spatial.distance import cdist
    out = np.zeros((R, len(cells)))
    for _, ix in cells.groupby("county").indices.items():
        xy = cells[["x5070", "y5070"]].to_numpy()[ix] / 1000.0
        D = cdist(xy, xy)
        S = np.zeros_like(D)
        for sd, rho in ((sw[ix], rho_w), (sb[ix], rho_b)):
            Rm = rho["c"] * np.exp(-D / rho["range_km"])
            np.fill_diagonal(Rm, 1.0)
            S += sd[:, None] * Rm * sd[None, :]
        Lc = np.linalg.cholesky(S + 1e-9 * np.eye(len(ix)))
        out[:, ix] = rs.normal(size=(R, len(ix))) @ Lc.T
    return out


# ------------------------------------------------------------------------------------------- the model
def design(d, drought):
    """X = [Abar x (seasonal deficit, drought...), rzws x same, corn years x same]; T = the factor of Abar."""
    T = np.column_stack([d.deficit_season_mm.to_numpy(float)] + [d[c].to_numpy(float) for c in drought])
    Z = d[["rzws_mm", "corn_years"]].to_numpy(float)
    X = np.column_stack([d.Abar.to_numpy(float)[:, None] * T, (Z[:, :, None] * T[:, None, :]).reshape(len(d), -1)])
    lab = ["D_season"] + [{"S": "S", "deficit_peak_mm": "D_peak"}[c] for c in drought]
    names = [f"A:{x}" for x in lab] + [f"{z}:{x}" for z in ("rzws", "corn_years") for x in lab]
    return X, T, names


def gram(T, fe, draws_rows, k_ctrl):
    """E[Uw'Uw] over the draws: U = a x T for the A columns, zeros for the controls; all draws swept at once."""
    from ..common import stats
    R, n, p = draws_rows.shape[0], T.shape[0], T.shape[1]
    W = stats.within((draws_rows.T[:, :, None] * T[:, None, :]).reshape(n, R * p), fe).reshape(n, R, p)
    G = np.einsum("nrp,nrq->pq", W, W) / R
    out = np.zeros((p + k_ctrl, p + k_ctrl))
    out[:p, :p] = G
    return out


def fit(d, outcome, drought, draws, cellcode, mats=None):
    """One model on one sample: uncorrected + every error version, both SE versions, diagnostics, contrasts.
    mats (a list, optional): collects S and G of every corrected version (Next stpes.docx item 4)."""
    from ..common import stats
    X, T, names = design(d, drought)
    y = d[outcome].to_numpy(float)
    fe = [d.cell_id.to_numpy(), (d.county.astype(str) + "_" + d.year.astype(str)).to_numpy()]
    f = stats.fe_ols(y, X, fe=fe, cluster=d.county.to_numpy())
    k = X.shape[1]
    fx = f["df_resid"] / max(f["n"] - k, 1)             # fixest / xtreg: absorbed effects nested in the clusters
    Xw = stats.within(X, fe)
    S = Xw.T @ Xw
    one = d.drop_duplicates("cell_id")
    a_thin, a_thick = (float(one.Abar[one.A_third == g].mean()) for g in ("thin", "thick"))
    evals = {"D_season": ("deficit_season_mm", 0.9)}
    evals.update({{"S": "S", "deficit_peak_mm": "D_peak"}[c]: (c, 0.1 if c == "S" else 0.9) for c in drought})
    rows = []
    for vname, dr in [("uncorrected", None)] + list(draws.items()):
        diag = {}
        if dr is None:
            b, V = f["beta"], f["cov"]
        else:
            G = gram(T, fe, dr[:, cellcode], k - T.shape[1])
            if mats is not None:
                mats.append(dict(outcome=outcome, version=vname, names=names, S=S, G=G))
            M = S - G
            lam = float(np.linalg.eigvalsh((M + M.T) / 2).min())
            ratio = np.diag(G)[:T.shape[1]] / np.diag(S)[:T.shape[1]]
            diag = dict(min_eig_S_minus_G=lam, **{f"diagG_over_S_{names[j]}": float(ratio[j]) for j in range(len(ratio))})
            if lam <= 0:
                rows.append(dict(version=vname, note="S - G not positive definite: corrected estimate not reported",
                                 **diag))
                continue
            Li = np.linalg.pinv(np.linalg.pinv(S) @ M)
            b, V = Li @ f["beta"], Li @ f["cov"] @ Li.T
        for term, (col, q) in evals.items():
            j = names.index(f"A:{term}")
            ev, med = np.quantile(d[col].to_numpy(float), [q, 0.5])
            kf = (a_thin - a_thick) * (ev - med)
            for se_name, scale in (("current", 1.0), ("fixest", fx)):
                se = float(np.sqrt(max(V[j, j] * scale, 0))) * abs(kf)
                lo, hi = stats.ci95(float(b[j] * kf), se, f["n_clusters"])
                rows.append(dict(version=vname, se_type=se_name, term=f"A:{term}", eval_q=q, eval_point=float(ev),
                                 median=float(med), A_thin_m=a_thin, A_thick_m=a_thick, contrast_mm=float(b[j] * kf),
                                 se_mm=se, lo_mm=float(lo), hi_mm=float(hi), **diag))
    dry = d.loc[d.dry_season.astype(bool), ["county", "year"]].drop_duplicates().shape[0]
    meta = dict(outcome=outcome, n=int(f["n"]), cells=int(d.cell_id.nunique()), counties=int(d.county.nunique()),
                years=f"{d.year.min()}-{d.year.max()}", dry_county_years=int(dry), clusters=int(f["n_clusters"]))
    return [dict(meta, **r) for r in rows]


# ------------------------------------------------------------------------------------------- run
def main():
    import shutil
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from ..common import report, stats
    from ..core.errors import PipelineStop
    from ..phase0 import t0_2_cells as T02
    from . import main_models as MM
    from .explore_t1_by_month import _Ctx
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen main-mode outputs: run with PILOT_RUN_MODE=main")
    os.makedirs(OUT, exist_ok=True)
    ctx = _Ctx()
    rs = np.random.default_rng(D.value("D28")["seed"])
    E = C.ET_ENSEMBLE

    def log(*a):
        print(*a, flush=True)

    # ══════ STEP S1-1  the existing tables, and the A x seasonal-deficit term already fitted ══════
    mm, c24 = ctx.dep("m_models"), ctx.dep("c2_4")
    for f in ("main_estimates.csv", "main_contrasts.csv"):
        shutil.copy2(f"{mm}/{f}", f"{OUT}/{f}")
    shutil.copy2(f"{c24}/comparison.csv", f"{OUT}/c2_4_comparison.csv")
    d, ets = MM.assemble(ctx)
    pk = d[d.is_peak.astype(bool) & (d.mask_sm | d.mask_peak).astype(bool)].copy()
    est = pd.read_csv(f"{mm}/main_estimates.csv")
    con = pd.read_csv(f"{mm}/main_contrasts.csv")
    old = []
    for (model, sample), sub in est[(est.term == "A:D_season") & (est.base_error == "cell")].groupby(["model", "sample"]):
        msk = {"sm": "mask_sm", "peak": "mask_peak", "common": "mask_common"}.get(sample.split(",")[0])
        if msk is None:
            continue
        x = pk.loc[pk[msk].astype(bool), "deficit_season_mm"].to_numpy(float)
        q90, q50 = np.nanquantile(x, [0.9, 0.5])
        for _, r in sub.iterrows():
            cc = con[(con.model == model) & (con["sample"] == sample) & (con.outcome == r.outcome)].iloc[0]
            kf = (cc.A_thin_m - cc.A_thick_m) * (q90 - q50)
            for tag, b, s in (("corrected", r.beta_corrected, r.se_corrected), ("uncorrected", r.beta, r.se)):
                lo, hi = stats.ci95(b * kf, abs(s * kf), int(r.clusters))
                old.append(dict(model=model, sample=sample, outcome=r.outcome, version=tag, contrast_mm=b * kf,
                                lo_mm=lo, hi_mm=hi, n=int(r.n), cells=int(r.cells), counties=int(r.counties),
                                deficit_q90_mm=q90, deficit_median_mm=q50))
    old = pd.DataFrame(old)
    old.to_csv(f"{OUT}/A_x_Dseason_existing.csv", index=False)
    log("S1-1 existing A x seasonal-deficit contrasts:", len(old))

    # ══════ STEP S1-2  cell-mean thickness and per-cell error sds ══════
    cellq = pk.groupby("cell_id").agg(Abar=("A_m", "mean"), wse=("wte_se_m", lambda s: float(np.sqrt(np.mean(s ** 2)))),
                                      bse=("base_se_m", "first"), county=("county", "first"), x5070=("x5070", "first"),
                                      y5070=("y5070", "first")).reset_index()
    pk = pk.merge(cellq[["cell_id", "Abar"]], on="cell_id")
    cellcode_map = {c: i for i, c in enumerate(cellq.cell_id)}

    # ══════ STEP S1-3  spatial correlograms; error draws per cell ══════
    loc = pd.read_csv(f"{c24}/validation_location.csv")
    wy = report.read(ctx.dep("t1_5"), "well_year")[["well_id", "year", "x5070", "y5070"]]
    loc = loc.merge(wy.drop_duplicates(["well_id", "year"]), on=["well_id", "year"])
    cw = correlogram(loc[["x5070", "y5070"]].to_numpy(), loc.err.to_numpy(), groups=loc.year.to_numpy())
    cl = T02.load(ctx.dep("t0_2"), columns=["x5070", "y5070", "usgs_bottom_ft", "kgs_hpa_bedrock", "gmd"])
    cl = cl[np.isfinite(cl.usgs_bottom_ft) & np.isfinite(cl.kgs_hpa_bedrock)].sample(40000, random_state=0)
    diff = (cl.usgs_bottom_ft - cl.kgs_hpa_bedrock) * 0.3048
    diff = diff - diff.groupby(cl.gmd.fillna(0)).transform("median")          # D24 centres the spread by district
    cb = correlogram(cl[["x5070", "y5070"]].to_numpy(), diff.to_numpy())
    rho_w, rho_b = fit_rho(cw), fit_rho(cb)
    cg = pd.DataFrame([dict(r, field="water table (held-out wells)") for r in cw] +
                      [dict(r, field="aquifer base (USGS - KGS)") for r in cb])
    cg.to_csv(f"{OUT}/correlograms.csv", index=False)
    log("S1-3 rho water table", rho_w, "rho base", rho_b)
    sw, sb = cellq.wse.to_numpy(), cellq.bse.to_numpy()
    draws = {"independent (share 0.5)": rs.normal(size=(R_DRAWS, len(cellq))) * np.sqrt(sw ** 2 + sb ** 2)}
    for share in (0.5, 0.25, 1.0):
        draws[f"spatial (share {share})"] = correlated_draws(cellq, sw, sb * np.sqrt(share / 0.5), rho_w, rho_b,
                                                            R_DRAWS, rs)

    # ══════ STEP S1-4/5/6  fits: C1, P1, J1, every ET output, every version, both SEs ══════
    rows = []
    for model, msk, drought in (("C1", "mask_sm", ["S"]), ("P1", "mask_peak", ["deficit_peak_mm"]),
                                ("J1", "mask_common", ["S", "deficit_peak_mm"])):
        s = pk[pk[msk].astype(bool)]
        for outcome in ets:
            need = ["Abar", "deficit_season_mm", outcome, "rzws_mm", "corn_years", *drought]
            ss = s[np.isfinite(s[need].to_numpy(float)).all(axis=1)].reset_index(drop=True)
            rows += [dict(model=model, sample=msk, **r)
                     for r in fit(ss, outcome, drought, draws, ss.cell_id.map(cellcode_map).to_numpy())]
        log("S1-4", model, "done")
    res = pd.DataFrame(rows)
    res.to_csv(f"{OUT}/stage1_contrasts.csv", index=False)

    # ══════ STEP S1-7  leave one county / one year out (ensemble, main contrasts) ══════
    loo = []
    keep = {"spatial (share 0.5)": draws["spatial (share 0.5)"]}
    for model, msk, drought in (("C1", "mask_sm", ["S"]), ("P1", "mask_peak", ["deficit_peak_mm"])):
        s = pk[pk[msk].astype(bool)]
        s = s[np.isfinite(s[["Abar", "deficit_season_mm", E, "rzws_mm", "corn_years", *drought]].to_numpy(float))
              .all(axis=1)].reset_index(drop=True)
        term = "A:S" if model == "C1" else "A:D_peak"
        for kind in ("county", "year"):
            for v in sorted(s[kind].unique()):
                ss = s[s[kind] != v].reset_index(drop=True)
                for r in fit(ss, E, drought, keep, ss.cell_id.map(cellcode_map).to_numpy()):
                    if r.get("term") == term and r.get("se_type") == "current":
                        loo.append(dict(model=model, left_out=kind, value=v, version=r["version"],
                                        contrast_mm=r["contrast_mm"], lo_mm=r["lo_mm"], hi_mm=r["hi_mm"]))
            log("S1-7", model, kind, "done")
    loo = pd.DataFrame(loo)
    loo.to_csv(f"{OUT}/leave_one_out.csv", index=False)

    # ══════ STEP S1-7b  yearly thin-to-thick gap; county thickness table ══════
    s = pk[np.isfinite(pk[E])].copy()
    s["anom"] = s[E] - s.groupby("cell_id")[E].transform("mean")
    gap = []
    for yv, g in s[s.A_third.isin(["thin", "thick"])].groupby("year"):
        f = stats.fe_ols(g.anom.to_numpy(), (g.A_third == "thin").to_numpy(float), cluster=g.county.to_numpy())
        lo, hi = stats.ci95(f["beta"][0], f["se"][0], f["n_clusters"])
        gap.append(dict(year=int(yv), gap_mm=float(f["beta"][0]), lo_mm=float(lo), hi_mm=float(hi),
                        deficit_mm=float(g.drop_duplicates("county").deficit_season_mm.mean()),
                        counties=int(f["n_clusters"]), cells=int(g.cell_id.nunique())))
    gap = pd.DataFrame(gap)
    gap.to_csv(f"{OUT}/yearly_gap.csv", index=False)
    ctab = cellq.groupby("county").agg(cells=("Abar", "size"), A_min=("Abar", "min"), A_median=("Abar", "median"),
                                       A_max=("Abar", "max"), cells_under_30m=("Abar", lambda a: int((a < 30).sum())),
                                       cells_over_50m=("Abar", lambda a: int((a > 50).sum()))).reset_index()
    ctab.to_csv(f"{OUT}/county_thickness.csv", index=False)

    # ══════ STEP S1-8  figures ══════
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    ax.errorbar(gap.deficit_mm, gap.gap_mm, yerr=[gap.gap_mm - gap.lo_mm, gap.hi_mm - gap.gap_mm], fmt="o",
                color="k", capsize=3)
    for _, r in gap.iterrows():
        ax.annotate(str(int(r.year)), (r.deficit_mm, r.gap_mm), textcoords="offset points", xytext=(5, 4), fontsize=8)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel("Mean seasonal deficit of the counties that year (mm)")
    ax.set_ylabel("Thin minus thick peak-month ET anomaly (mm)")
    ax.set_title("EXPLORATORY: yearly thin-to-thick gap (cell anomalies, ensemble), 95% t intervals", fontsize=9)
    fig.savefig(f"{OUT}/yearly_gap.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for (fld, g), col in zip(cg.groupby("field"), ("#c2410c", "#1d4ed8")):
        ax.plot(g.mid_km, g["corr"], "o", color=col, label=fld)
        rho = rho_w if fld.startswith("water") else rho_b
        hh = np.linspace(0.5, 40, 100)
        ax.plot(hh, rho["c"] * np.exp(-hh / rho["range_km"]), color=col, lw=1)
    ax.set_xlabel("Distance between pairs (km)")
    ax.set_ylabel("Correlation")
    ax.set_title("Spatial correlation of thickness errors, with the fitted exponential", fontsize=9)
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(f"{OUT}/correlograms.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    _figure1(ctx, pk, E, OUT)
    _descriptive(OUT)

    # ══════ STEP S1-9  summary ══════
    main_rows = res[(res.outcome == E) & res.se_type.notna()]
    tab = main_rows[((main_rows.model == "C1") & (main_rows.term == "A:S")) |
                    ((main_rows.model == "P1") & (main_rows.term == "A:D_peak"))]
    tab = tab.pivot_table(index=["model", "term", "version"], columns="se_type",
                          values=["contrast_mm", "lo_mm", "hi_mm"]).round(2)
    tab.columns = [f"{a}_{b}" for a, b in tab.columns]
    sp = loo[loo.version == "spatial (share 0.5)"]
    rng = sp.groupby(["model", "left_out"]).agg(min_mm=("contrast_mm", "min"), max_mm=("contrast_mm", "max"))
    movers = []
    for (model, kind), g in sp.groupby(["model", "left_out"]):
        base = tab.loc[(model, "A:S" if model == "C1" else "A:D_peak", "spatial (share 0.5)"), "contrast_mm_current"]
        far = g.iloc[(g.contrast_mm - base).abs().argmax()]
        movers.append(dict(model=model, left_out=kind, moves_most=far.value, contrast_without_mm=far.contrast_mm,
                           full_sample_mm=base))
    lines = ["# Stage 1 (round 2): Kansas 2016-2024, uncertainty corrected. EXPLORATORY", "",
             "The Kansas result was seen on 17 November, so every result here is exploratory. Ensemble ET, peak "
             "month, cell-mean thickness, contrasts as D31 (thin minus thick, dry minus median), mm.", "",
             f"Fitted error correlation: water table c = {rho_w['c']:.2f}, range {rho_w['range_km']:.1f} km; aquifer "
             f"base c = {rho_b['c']:.2f}, range {rho_b['range_km']:.1f} km.", "",
             "## Main contrasts by error version and SE type", "", report.md(tab.reset_index()), "", LEAVES_OUT, "",
             "## Leave one out (spatial errors, share 0.5)", "", report.md(rng.round(2).reset_index()), "",
             report.md(pd.DataFrame(movers).round(2)), "", LEAVES_OUT, "",
             "## Yearly thin-to-thick gap", "", report.md(gap.round(2)), "", LEAVES_OUT, "",
             "Full tables: stage1_contrasts.csv (every model, ET output, version and SE, with n, cells, counties, years, "
             "dry county-years and the correction diagnostics), A_x_Dseason_existing.csv, leave_one_out.csv, "
             "county_thickness.csv, correlograms.csv."]
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("written", OUT)


def _figure1(ctx, pk, E, out):
    """Figure 1 again: t-quantile bars across counties; bins with fewer than 3 counties not drawn."""
    import matplotlib.pyplot as plt
    import pandas as pd
    from scipy import stats as st
    from .. import config as C
    from ..common import report
    et = report.read(ctx.dep("et_cells"), "et_cell_month")
    mk = report.read(ctx.dep("t1_7"), "masks")
    for t in (et, mk):
        t["county"] = t["county"].astype(str)
    rf = mk[(mk.role == "rainfed") & mk.is_peak.astype(bool)].merge(
        et.rename(columns={"cell": "cell_id"})[["cell_id", "year", "month", E]], on=["cell_id", "year", "month"])
    rf["group"] = "rainfed"
    co = pk[pk.mask_sm.astype(bool)].assign(group=pk.A_third)
    f1 = pd.concat([rf[["group", "county", "S", E]], co[["group", "county", "S", E]]])
    f1 = f1[np.isfinite(f1.S) & np.isfinite(f1[E])]
    bins = np.unique(np.quantile(f1.S, np.linspace(0, 1, 11)))
    f1["bin"] = pd.cut(f1.S, bins, labels=False, include_lowest=True)
    cm = f1.groupby(["group", "bin", "county"], observed=True)[E].mean().reset_index()
    b = cm.groupby(["group", "bin"], observed=True)[E].agg(["mean", "std", "count"]).reset_index()
    b = b[b["count"] >= 3]
    b["half"] = st.t.ppf(0.975, b["count"] - 1) * b["std"] / np.sqrt(b["count"])
    b["S_mid"] = ((bins[:-1] + bins[1:]) / 2)[b.bin.astype(int)]
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    for g in ("rainfed", "thin", "thick"):
        s = b[b.group == g]
        ax.errorbar(s.S_mid, s["mean"], yerr=s.half, color=C.COLORS[g], marker="o", ms=3, capsize=2, label=g)
    ax.set_xlabel("Regional soil-moisture state S (SD from the monthly mean)")
    ax.set_ylabel("Peak-month ET (mm)")
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Figure 1 (revised): mean of county means; 95% t interval across counties; bins with < 3 "
                 "counties not drawn", fontsize=8)
    fig.savefig(f"{out}/Fig1_ET_vs_S_t.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    b.to_csv(f"{out}/Fig1_t_data.csv", index=False)


def _descriptive(out):
    """The descriptive deficit curves (Mieno-style), relabelled; no benchmark value."""
    import matplotlib.pyplot as plt
    import pandas as pd
    src = os.path.join(os.path.dirname(os.path.dirname(out)), "main_2026-11-17", "m_figs")
    c4 = pd.read_csv(f"{src}/ET_by_thickness_Fig4_data.csv")
    c5 = pd.read_csv(f"{src}/ET_by_thickness_Fig5_data.csv")
    lab = "DESCRIPTIVE: year effects only; thickness error not included"
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for a, g in c4.groupby("A_m"):
        ax.plot(g.deficit_mm, g.et_mm, label=f"{a:g} m")
    ax.set_xlabel("Seasonal water deficit, May-September (mm)")
    ax.set_ylabel("Peak-month ET relative to the sample mean (mm)")
    ax.set_title(lab, fontsize=9)
    ax.legend(title="Aquifer thickness", fontsize=8, frameon=False)
    fig.savefig(f"{out}/descriptive_Fig4.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    lv = sorted(c5.A_m.unique())
    fig, axs = plt.subplots(1, len(lv), figsize=(3.6 * len(lv), 3.6), sharey=True, squeeze=False)
    for a, v in zip(axs[0], lv):
        g = c5[c5.A_m == v]
        a.fill_between(g.deficit_mm, g.lo_mm, g.hi_mm, color="#a5b4fc", alpha=0.7, lw=0)
        a.plot(g.deficit_mm, g.et_mm, color="#dc2626")
        a.axhline(0, color="k", lw=0.8)
        a.set_title(f"{v:g} m minus {g.ref_A_m.iloc[0]:g} m", fontsize=9)
        a.set_xlabel("Seasonal water deficit (mm)")
    axs[0][0].set_ylabel("Difference in peak-month ET (mm)")
    fig.suptitle(lab, fontsize=9)
    fig.savefig(f"{out}/descriptive_Fig5.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
