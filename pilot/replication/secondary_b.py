"""Option A and the SECONDARY TESTS (analysis_plan.md section 6), labelled as such; confirmatory samples Kansas
2011-2015, SW Nebraska, Texas High Plains. Each changes one thing relative to the primary (primary_b):
  Option A               cohort only; outcome A (July + August ensemble over baseline-irrigated pixels); Abar x D,
                         rzws x D, corn x D, limit, limit x D; contrast beta[Abar x D] x (20 - 70) x 200 mm;
                         corrected (share 0.5) for Kansas 2011-15 and Nebraska
  whole cell, cohort     Option A form, outcome W
  model <m>, thermal     Option B form, July + August of each OpenET model / mean of eeMETRIC, geeSEBAL, SSEBop,
                         DisALEXI (all four valid)
  peak month             Option B form, ET (whole cell) of the county-year's peak month: the June-August month with
                         the largest deficit (gridMET reference ET minus rain, weather only)
  uncapped               Option B form, Abar without the 70 m cap
  rainfed placebo        rainfed cells only, Option A form, outcome W: no effect expected
  without limit cells    Option B form, cells ever under a pumping limit dropped (sample lost reported)
  crop class (Texas)     Option B form per crop class of 2013-2015 (R04)
  NOT RUN: the soil-moisture contrast (SMAP S per cell-month not processed for Texas / Nebraska; no SMAP for
  Kansas 2011-2015).
Non-pre-registered sensitivities (labelled): random-effects (DerSimonian-Laird) pool of the primary contrasts;
wild cluster bootstrap p-value of each primary contrast (restricted, Webb six-point weights, 999 draws).
Writes pilot/results/complete_round_2026_11/replication/secondary_B/{results.csv,sensitivity.csv,README.md}.
Run:  PILOT_RUN_MODE=main PILOT_LOCAL_DRIVE=H:/MSU_GWB/drive_local/MSUGWB python -m pilot.replication.secondary_b
"""
import os

import numpy as np

from . import primary_b as PB

THERMAL = ["eemetric", "geesebal", "ssebop", "disalexi"]


def peak_month(sample, d):
    """County-year peak month (June-August, largest deficit), from gridMET; cached in the sample folder."""
    import glob
    import geopandas as gpd
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from ..common import io
    from ..phase1.t1_1_weather import county_weights
    from .rep_cells import counties_of
    p = f"{C.LOCAL_OUT}/_main/replication/{sample}/peak_month.parquet"
    if os.path.exists(p):
        return pd.read_parquet(p)
    if sample == "kansas_2011_2015":
        g = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/counties/*/counties.gpkg"))[-1])
        cty = g[(g.region == "kansas") & g.study.astype(bool)][["county", "geometry"]]
    else:
        cty = counties_of(sample)[["county", "geometry"]]
    var = D.value("D01")["variable"]
    ds = io.gridmet()
    lat, lon, dates = io.gridmet_axes(ds)
    W = county_weights(cty.to_crs(4326), lat, lon)
    rows = []
    for y in sorted(d.year.unique()):
        for mo in (6, 7, 8):
            sel = np.where((dates.year == y) & (dates.month == mo))[0]
            for c, (R, Cc, w) in W.items():
                r0, r1, c0, c1 = R.min(), R.max() + 1, Cc.min(), Cc.max() + 1
                e = io.gridmet_read(ds, var, sel[0], sel[-1] + 1, r0, r1, c0, c1)[:, R - r0, Cc - c0] @ w
                pr = io.gridmet_read(ds, "pr", sel[0], sel[-1] + 1, r0, r1, c0, c1)[:, R - r0, Cc - c0] @ w
                rows.append(dict(county=str(c), year=int(y), month=mo, deficit_mm=float(np.sum(e - pr))))
    ds.close()
    m = pd.DataFrame(rows)
    pk = m.loc[m.groupby(["county", "year"]).deficit_mm.idxmax(), ["county", "year", "month"]]
    pk = pk.rename(columns={"month": "peak_month"})
    pk.to_parquet(p, index=False)
    return pk


def X_a(d):
    D_ = d.deficit_season_mm.to_numpy(float)
    A, rz, cn, L = (d[c].to_numpy(float) for c in ("Abar", "rzws_mm", "corn_years", "limit"))
    return np.column_stack([A * D_, rz * D_, cn * D_, L, L * D_])


def fit_a(d):
    """Option A form (one group); absorbed columns dropped (the thickness term never)."""
    from ..common import stats
    X = X_a(d)
    fe = [d.cell_id.to_numpy(), (d.county + "_" + d.year.astype(str)).to_numpy()]
    Xw = stats.within(X, fe)
    keep = Xw.std(axis=0) > 1e-9 * np.maximum(X.std(axis=0), 1e-12)
    keep[0] = True
    f = stats.fe_ols(d.y.to_numpy(float), X[:, keep], fe=fe, cluster=d.county.to_numpy())
    return f, X[:, keep], fe


def run_spec(sample, name, d, form, rs=None, correct=False):
    """One test on rows d (y set): uncorrected contrast rows (and corrected for Option A when asked)."""
    d = d[np.isfinite(d.y.to_numpy(float))].reset_index(drop=True)
    meta = dict(test=name, n=len(d), cells=int(d.cell_id.nunique()), counties=int(d.county.nunique()),
                cohort_cells=int(d[d.irr > 0].cell_id.nunique()), rainfed_cells=int(d[d.irr == 0].cell_id.nunique()))
    if form == "B":
        if d.irr.nunique() < 2:
            return [dict(sample=sample, **meta, note="needs cohort and rainfed cells")]
        f, X, _, fe, _ = PB.fit(d)
    else:
        f, X, fe = fit_a(d)
    rows = [dict(r, **meta) for r in PB.contrast_rows(f, sample, "uncorrected")]
    if correct:
        fc, extra = PB.corrected(sample, d, f, X, fe, 0.5, rs, T=d.deficit_season_mm.to_numpy(float)[:, None])
        rows += ([dict(r, **meta) for r in PB.contrast_rows(fc, sample, "corrected (share 0.5)", extra)]
                 if fc is not None else [dict(sample=sample, version="corrected (share 0.5)", **meta, **extra,
                                              note="S - G not positive definite")])
    return rows


def wild_p(d, B=999, seed=0, chunk=100):
    """Restricted wild cluster bootstrap p-value of the primary (Option B) thickness term; Webb weights."""
    import scipy.sparse as sp
    from ..common import stats
    f, X, _, fe, _ = PB.fit(d)
    yw, Xw = stats.within(d.y.to_numpy(float), fe), stats.within(X, fe)
    n = Xw.shape[0]
    g = np.unique(d.county.to_numpy(), return_inverse=True)[1]
    G = g.max() + 1
    Z = sp.csr_matrix((np.ones(n), (np.arange(n), g)), shape=(n, G))
    XtXi = np.linalg.pinv(Xw.T @ Xw)
    fac = (G / max(G - 1, 1)) * ((n - 1) / max(f["df_resid"], 1))

    def tstat(b, e):
        S = Z.T @ (Xw * e[:, None])
        v = (XtXi @ (S.T @ S) @ XtXi)[0, 0] * fac
        return b[0] / np.sqrt(max(v, 1e-300))
    b0 = XtXi @ (Xw.T @ yw)
    t_obs = tstat(b0, yw - Xw @ b0)
    assert np.isclose(t_obs, f["beta"][0] / f["se"][0], rtol=1e-4), "bootstrap t differs from fe_ols"
    Xr = Xw[:, 1:]
    br = np.linalg.lstsq(Xr, yw, rcond=None)[0]
    fit_r, e_r = Xr @ br, yw - Xr @ br                              # the null (no thickness x D x Irr) imposed
    webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
    rs = np.random.default_rng(seed)
    tb = []
    for s in range(0, B, chunk):
        m = min(chunk, B - s)
        Y = fit_r[:, None] + e_r[:, None] * rs.choice(webb, size=(G, m))[g]
        Bt = XtXi @ (Xw.T @ Y)
        E = Y - Xw @ Bt
        tb += [tstat(Bt[:, j], E[:, j]) for j in range(m)]
    return float(t_obs), float(np.mean(np.abs(np.array(tb)) >= abs(t_obs))), int(G)


def main():
    import pandas as pd
    from .. import config as C
    from .. import decisions as D
    from ..core.errors import PipelineStop
    from .rep_cells import RES
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    out = f"{RES}/secondary_B{PB.SUFFIX}"                      # REP_DXIRR=1: Option B-form tests use the completed model
    os.makedirs(out, exist_ok=True)
    rs = np.random.default_rng(D.value("D28")["seed"])
    E = C.ET_ENSEMBLE
    cols = ([f"{E}_irr_julaug", f"{E}_all_m6", f"{E}_all_m7", f"{E}_all_m8"]
            + [f"et_{m}_all_julaug" for m in C.ET_MODELS])
    rows, sens = [], []
    for sample in PB.SAMPLES:
        d = PB.design(sample, et_cols=cols, require_y=False)
        d = d.merge(peak_month(sample, d), on=["county", "year"], how="left")
        pm = d.peak_month.fillna(0).astype(int).to_numpy()
        d["y_peak"] = np.select([pm == 6, pm == 7, pm == 8], [d[f"{E}_all_m6"], d[f"{E}_all_m7"], d[f"{E}_all_m8"]],
                                np.nan)
        d["y_thermal"] = d[[f"et_{m}_all_julaug" for m in THERMAL]].mean(axis=1, skipna=False)
        co, rf = d[d.irr > 0], d[d.irr == 0]
        specs = [("Option A (cohort, irrigated pixels)", co.assign(y=co[f"{E}_irr_julaug"]), "A", PB.CORRECT[sample]),
                 ("whole cell, cohort only", co, "A", False),
                 ("thermal mean July+August", d.assign(y=d.y_thermal), "B", False),
                 ("peak month (whole cell)", d.assign(y=d.y_peak), "B", False),
                 ("uncapped thickness", d.assign(Abar=d.A_raw), "B", False),
                 ("rainfed placebo (whole cell)", rf, "A", False)]
        specs += [(f"model {m} July+August", d.assign(y=d[f"et_{m}_all_julaug"]), "B", False) for m in C.ET_MODELS]
        ever = set(d.loc[d.limit > 0, "cell_id"])
        specs.append(("without pumping-limit cells", d[~d.cell_id.isin(ever)], "B", False))
        if sample == "texas_high_plains":
            for cc, n in d[d.irr > 0].drop_duplicates("cell_id").crop_class.value_counts().items():
                if n >= 200:
                    specs.append((f"crop class {cc}", d[d.crop_class == cc], "B", False))
        for name, dd, form, corr in specs:
            rows += run_spec(sample, name, dd.reset_index(drop=True), form, rs, corr)
            print(f"{sample}: {name} done", flush=True)
        t, p, G = wild_p(d[np.isfinite(d.y)].reset_index(drop=True), seed=D.value("D28")["seed"])
        sens.append(dict(sample=sample, test="wild cluster bootstrap p (primary, uncorrected)", t=t, p=p, clusters=G))
    res = pd.DataFrame(rows)
    res.to_csv(f"{out}/results.csv", index=False)

    # random-effects (DerSimonian-Laird) pool of the primary uncorrected contrasts
    pr = pd.read_csv(f"{RES}/primary_B{PB.SUFFIX}/results.csv")
    u = pr[(pr.version == "uncorrected") & (pr.se_type == "current")].set_index("sample")
    v = u.se_mm ** 2
    w = 1 / v
    mu_f = (w * u.contrast_mm).sum() / w.sum()
    Q = float((w * (u.contrast_mm - mu_f) ** 2).sum())
    tau2 = max(0.0, (Q - (len(u) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    wr = 1 / (v + tau2)
    mu = float((wr * u.contrast_mm).sum() / wr.sum())
    se = float(np.sqrt(1 / wr.sum()))
    sens.append(dict(sample="pool", test="random-effects (DerSimonian-Laird) pool of the primary", contrast_mm=mu,
                     se_mm=se, lo_mm=mu - 1.959964 * se, hi_mm=mu + 1.959964 * se, tau2=tau2))
    sens = pd.DataFrame(sens)
    sens.to_csv(f"{out}/sensitivity.csv", index=False)
    show = res[res.se_type.eq("current") | res.se_type.isna()][["sample", "test", "version", "contrast_mm", "lo_mm",
                                                                 "hi_mm", "n", "cells", "counties"]]
    lines = ["# Option A and secondary tests (labelled secondary); non-pre-registered sensitivities", "", __doc__, "",
             show.round(2).to_string(index=False), "", "## Sensitivities (NOT pre-registered)", "",
             sens.round(3).to_string(index=False)]
    with open(f"{out}/README.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
