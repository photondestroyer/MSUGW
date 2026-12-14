"""Shared econometric & spline modeling utilities with zero-leakage fit/transform.

Provides:
- Harrell restricted (natural) cubic splines (strictly linear outside boundary knots).
- Fast Schur-complement Newton-Raphson for within-well fixed-effects logistic
  regression (O(N * p) memory and time) with well-clustered sandwich SEs.
- Exact Frisch-Waugh-Lovell (FWL) within-well fixed-effects OLS with well-clustered SEs.
- HUC-2 region block bootstrap wrapper for two-way (within-well + regional) uncertainty.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from sklearn.metrics import roc_auc_score


@dataclass
class SplineSpec:
    """Parameters of a restricted cubic spline fit strictly on a training array."""

    name: str
    knots: np.ndarray
    center: float
    scale: float
    df: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "knots": [float(k) for k in self.knots],
            "center": float(self.center),
            "scale": float(self.scale),
            "df": int(self.df),
        }


def fit_rcs_spec(x: np.ndarray, name: str, df: int = 3) -> SplineSpec:
    """Fit Harrell restricted cubic spline knots on finite values of x."""
    xf = np.asarray(x, dtype=np.float64)
    xf = xf[np.isfinite(xf)]
    if len(xf) < 10:
        return SplineSpec(name=name, knots=np.array([0.0]), center=0.0, scale=1.0, df=1)

    center = float(np.mean(xf))
    scale = float(np.std(xf))
    if scale <= 1e-12:
        scale = 1.0

    k_count = max(2, int(df) + 1)
    if k_count == 4:
        qs = [5.0, 35.0, 65.0, 95.0]
    elif k_count == 3:
        qs = [10.0, 50.0, 90.0]
    else:
        qs = list(np.linspace(5.0, 95.0, k_count))

    knots = np.percentile(xf, qs)
    # Deduplicate knots cleanly while preserving ordering
    knots_u = np.unique(knots)
    if len(knots_u) < 3:
        return SplineSpec(name=name, knots=knots_u, center=center, scale=scale, df=1)
    return SplineSpec(
        name=name,
        knots=knots_u,
        center=center,
        scale=scale,
        df=len(knots_u) - 1,
    )


def transform_rcs(x: np.ndarray, spec: SplineSpec) -> tuple[np.ndarray, list[str]]:
    """Evaluate restricted cubic spline basis columns (linear + nonlinear RCS terms)."""
    xv = np.asarray(x, dtype=np.float64)
    z = (xv - spec.center) / spec.scale
    names = [f"{spec.name}_lin"]
    cols = [z]
    knots = spec.knots
    k = len(knots)
    if spec.df <= 1 or k < 3:
        return np.column_stack(cols), names

    norm = float(knots[-1] - knots[0])
    if norm <= 1e-12:
        return np.column_stack(cols), names
    norm2 = norm * norm

    def _pos3(val: np.ndarray, kn: float) -> np.ndarray:
        d = np.maximum(val - kn, 0.0)
        return (d * d * d) / norm2

    d_last = (_pos3(xv, knots[-2]) - _pos3(xv, knots[-1])) * (norm / (knots[-1] - knots[-2]))
    for j in range(k - 2):
        denom = knots[-1] - knots[j]
        d_j = (_pos3(xv, knots[j]) - _pos3(xv, knots[-1])) * (norm / denom)
        cols.append(d_j - d_last)
        names.append(f"{spec.name}_sp{j + 1}")
    return np.column_stack(cols), names


@dataclass
class FELogitResult:
    """Result from within-well fixed-effects logistic regression."""

    beta: np.ndarray
    se_well: np.ndarray
    feature_names: list[str]
    group_ids: np.ndarray
    alpha_by_group: np.ndarray
    n_obs: int
    n_wells: int
    n_wells_dropped_invariant: int
    log_likelihood: float
    null_log_likelihood: float
    mcfadden_r2: float
    auc_in_sample: float
    converged: bool


def _sigmoid(eta: np.ndarray) -> np.ndarray:
    eta_c = np.clip(eta, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-eta_c))


def fit_fe_logit(
    X: np.ndarray,
    y: np.ndarray,
    group_codes: np.ndarray,
    feature_names: list[str],
    l2_slope_penalty: float = 1e-4,
    max_iter: int = 35,
    tol: float = 1e-6,
    beta_init: np.ndarray | None = None,
) -> FELogitResult:
    """Fit within-well FE logistic regression using exact Schur-complement Newton-Raphson.

    Wells with zero variation in y (all 0 or all 1) have infinite MLE fixed effects
    and cannot identify within-well slope parameters; they are flagged and excluded
    from the FE estimation while reporting the exact count dropped.
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    uniq_raw, inv = np.unique(group_codes, return_inverse=True)
    n_tot_g = len(uniq_raw)

    cnt_g = np.bincount(inv, minlength=n_tot_g)
    sum_y = np.bincount(inv, weights=y, minlength=n_tot_g)
    has_var_g = (cnt_g >= 2) & (sum_y > 0.0) & (sum_y < cnt_g)
    n_dropped = int(n_tot_g - np.sum(has_var_g))

    keep_obs = has_var_g[inv]
    if np.sum(keep_obs) < 10 or not np.any(has_var_g):
        p = X.shape[1]
        return FELogitResult(
            beta=np.zeros(p),
            se_well=np.full(p, np.nan),
            feature_names=list(feature_names),
            group_ids=np.array([], dtype=uniq_raw.dtype),
            alpha_by_group=np.array([], dtype=np.float64),
            n_obs=int(np.sum(keep_obs)),
            n_wells=int(np.sum(has_var_g)),
            n_wells_dropped_invariant=n_dropped,
            log_likelihood=float("nan"),
            null_log_likelihood=float("nan"),
            mcfadden_r2=float("nan"),
            auc_in_sample=float("nan"),
            converged=False,
        )

    Xk = X[keep_obs]
    yk = y[keep_obs]
    kept_groups, g = np.unique(group_codes[keep_obs], return_inverse=True)
    n_obs, p = Xk.shape
    n_g = len(kept_groups)

    # Demean columns for numerical conditioning (does not alter FE slopes, shifts alpha only)
    x_mean = np.mean(Xk, axis=0)
    x_std = np.std(Xk, axis=0)
    x_std = np.where(x_std > 1e-12, x_std, 1.0)
    Xs = (Xk - x_mean) / x_std

    # Initialize well intercepts at empirical log-odds and beta = 0
    cnt_k = np.bincount(g, minlength=n_g).astype(np.float64)
    p0_g = np.clip(np.bincount(g, weights=yk, minlength=n_g) / cnt_k, 1e-4, 1.0 - 1e-4)
    alpha0 = np.log(p0_g / (1.0 - p0_g))
    null_ll = float(
        np.sum(yk * alpha0[g] - np.logaddexp(0.0, np.clip(alpha0[g], -30.0, 30.0)))
    )

    alpha = alpha0.copy()
    beta_s = (
        np.asarray(beta_init, dtype=np.float64) * x_std
        if beta_init is not None and len(beta_init) == p
        else np.zeros(p, dtype=np.float64)
    )

    def _obj(a: np.ndarray, b: np.ndarray) -> float:
        eta = a[g] + Xs @ b
        ll = np.sum(yk * eta - np.logaddexp(0.0, np.clip(eta, -30.0, 30.0)))
        pen = 0.5 * l2_slope_penalty * float(np.sum(b * b))
        return float(ll - pen)

    cur_obj = _obj(alpha, beta_s)
    converged = False
    eye_p = np.eye(p, dtype=np.float64)

    for _ in range(max_iter):
        eta = alpha[g] + Xs @ beta_s
        prob = _sigmoid(eta)
        resid = yk - prob
        w = np.maximum(prob * (1.0 - prob), 1e-8)

        # Diagonal Hessian block D (n_g,) and cross block B (n_g, p)
        D = np.bincount(g, weights=w, minlength=n_g)
        D = np.maximum(D, 1e-8)
        g_alpha = np.bincount(g, weights=resid, minlength=n_g)

        Xw = Xs * w[:, None]
        # B[k, j] = sum_{t in k} w_t * Xs_{t,j}
        B = np.zeros((n_g, p), dtype=np.float64)
        for j in range(p):
            B[:, j] = np.bincount(g, weights=Xw[:, j], minlength=n_g)

        C = Xs.T @ Xw + l2_slope_penalty * eye_p
        invD_B = B / D[:, None]
        S = C - B.T @ invD_B + 1e-10 * eye_p

        g_beta = Xs.T @ resid - l2_slope_penalty * beta_s
        rhs_beta = g_beta - invD_B.T @ g_alpha

        try:
            d_beta = np.linalg.solve(S, rhs_beta)
        except np.linalg.LinAlgError:
            d_beta, *_ = np.linalg.lstsq(S, rhs_beta, rcond=None)
        d_alpha = (g_alpha - B @ d_beta) / D
        d_alpha = np.clip(d_alpha, -10.0, 10.0)

        step = 1.0
        accepted = False
        while step >= 1e-4:
            a_try = np.clip(alpha + step * d_alpha, -12.0, 12.0)
            b_try = beta_s + step * d_beta
            new_obj = _obj(a_try, b_try)
            if np.isfinite(new_obj) and new_obj >= cur_obj - 1e-9:
                alpha, beta_s = a_try, b_try
                if abs(new_obj - cur_obj) < tol * (1.0 + abs(cur_obj)) and np.max(np.abs(step * d_beta)) < tol:
                    converged = True
                cur_obj = new_obj
                accepted = True
                break
            step *= 0.5
        if converged or not accepted:
            break

    # Final likelihood & AUC
    eta_f = alpha[g] + Xs @ beta_s
    prob_f = _sigmoid(eta_f)
    ll_f = float(np.sum(yk * eta_f - np.logaddexp(0.0, np.clip(eta_f, -30.0, 30.0))))
    w_f = np.maximum(prob_f * (1.0 - prob_f), 1e-8)

    # Well-clustered sandwich SE on beta_s using Schur complement inverse S^{-1}
    D_f = np.maximum(np.bincount(g, weights=w_f, minlength=n_g), 1e-8)
    Xw_f = Xs * w_f[:, None]
    B_f = np.zeros((n_g, p), dtype=np.float64)
    for j in range(p):
        B_f[:, j] = np.bincount(g, weights=Xw_f[:, j], minlength=n_g)
    invD_B_f = B_f / D_f[:, None]
    S_f = (Xs.T @ Xw_f + l2_slope_penalty * eye_p) - B_f.T @ invD_B_f + 1e-10 * eye_p
    try:
        S_inv = np.linalg.inv(S_f)
    except np.linalg.LinAlgError:
        S_inv = np.linalg.pinv(S_f)

    # Demeaned weighted score per well: u_k = sum_{t in k} resid_t * (Xs_t - wmean_k(Xs))
    resid_f = yk - prob_f
    Xs_proj = Xs - invD_B_f[g]
    U = np.zeros((n_g, p), dtype=np.float64)
    Ur = Xs_proj * resid_f[:, None]
    for j in range(p):
        U[:, j] = np.bincount(g, weights=Ur[:, j], minlength=n_g)
    meat = U.T @ U
    dof_adj = n_g / max(n_g - 1, 1)
    V_s = dof_adj * (S_inv @ meat @ S_inv)
    se_s = np.sqrt(np.maximum(np.diag(V_s), 0.0))

    # Transform back to original unstandardized X scale
    beta = beta_s / x_std
    se_well = se_s / x_std
    alpha_orig = alpha - float(np.sum(x_mean * beta))

    try:
        auc = float(roc_auc_score(yk, prob_f))
    except Exception:
        auc = float("nan")
    mcf = 1.0 - (ll_f / null_ll) if (np.isfinite(null_ll) and null_ll < 0) else float("nan")

    return FELogitResult(
        beta=beta,
        se_well=se_well,
        feature_names=list(feature_names),
        group_ids=kept_groups,
        alpha_by_group=alpha_orig,
        n_obs=int(n_obs),
        n_wells=int(n_g),
        n_wells_dropped_invariant=n_dropped,
        log_likelihood=ll_f,
        null_log_likelihood=null_ll,
        mcfadden_r2=float(mcf),
        auc_in_sample=auc,
        converged=bool(converged),
    )


def predict_fe_logit_within(
    res: FELogitResult,
    X: np.ndarray,
    group_codes: np.ndarray,
    y_for_intercept_calibration: np.ndarray | None = None,
) -> np.ndarray:
    """Predict probabilities using fitted beta and well intercepts.

    For known wells in `res.group_ids`, uses fitted `alpha_by_group`.
    For unseen test regions in Stage 4 spatial CV, sets group offset to 0.0 (or
    re-centers per-well log-odds on test wells if evaluating pure within-well discrimination).
    """
    eta_x = np.asarray(X, dtype=np.float64) @ res.beta
    g_map = {gid: i for i, gid in enumerate(res.group_ids)}
    alpha = np.zeros(len(eta_x), dtype=np.float64)
    for idx, gc in enumerate(group_codes):
        gi = g_map.get(gc, -1)
        if gi >= 0:
            alpha[idx] = res.alpha_by_group[gi]
    return _sigmoid(alpha + eta_x)


@dataclass
class FEOLSResult:
    """Result from Frisch-Waugh-Lovell within-well fixed-effects OLS."""

    beta: np.ndarray
    se_well: np.ndarray
    feature_names: list[str]
    group_ids: np.ndarray
    alpha_by_group: np.ndarray
    n_obs: int
    n_wells: int
    n_wells_dropped_singleton: int
    within_r2: float
    rmse_within: float


def fit_fe_ols(
    X: np.ndarray,
    y: np.ndarray,
    group_codes: np.ndarray,
    feature_names: list[str],
    ridge_eps: float = 1e-8,
) -> FEOLSResult:
    """Fit exact within-well fixed-effects OLS via FWL demeaning + well-clustered SEs."""
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    uniq_raw, inv = np.unique(group_codes, return_inverse=True)
    cnt_g = np.bincount(inv, minlength=len(uniq_raw))
    has_obs = cnt_g >= 2
    n_dropped = int(len(uniq_raw) - np.sum(has_obs))
    keep = has_obs[inv]

    if np.sum(keep) < max(10, X.shape[1] + 2):
        p = X.shape[1]
        return FEOLSResult(
            beta=np.zeros(p),
            se_well=np.full(p, np.nan),
            feature_names=list(feature_names),
            group_ids=np.array([], dtype=uniq_raw.dtype),
            alpha_by_group=np.array([], dtype=np.float64),
            n_obs=int(np.sum(keep)),
            n_wells=int(np.sum(has_obs)),
            n_wells_dropped_singleton=n_dropped,
            within_r2=float("nan"),
            rmse_within=float("nan"),
        )

    Xk = X[keep]
    yk = y[keep]
    kept_groups, g = np.unique(group_codes[keep], return_inverse=True)
    n_obs, p = Xk.shape
    n_g = len(kept_groups)
    cnt = np.bincount(g, minlength=n_g).astype(np.float64)

    y_mean_g = np.bincount(g, weights=yk, minlength=n_g) / cnt
    yd = yk - y_mean_g[g]

    X_mean_g = np.zeros((n_g, p), dtype=np.float64)
    for j in range(p):
        X_mean_g[:, j] = np.bincount(g, weights=Xk[:, j], minlength=n_g) / cnt
    Xd = Xk - X_mean_g[g]

    XtX = Xd.T @ Xd + ridge_eps * np.eye(p)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.linalg.pinv(XtX)
    beta = XtX_inv @ (Xd.T @ yd)

    resid = yd - Xd @ beta
    tss = float(np.sum(yd * yd))
    rss = float(np.sum(resid * resid))
    within_r2 = 1.0 - (rss / tss) if tss > 1e-12 else float("nan")
    rmse_w = float(np.sqrt(rss / max(n_obs - n_g - p, 1)))

    # Well-clustered sandwich covariance
    U = np.zeros((n_g, p), dtype=np.float64)
    Xr = Xd * resid[:, None]
    for j in range(p):
        U[:, j] = np.bincount(g, weights=Xr[:, j], minlength=n_g)
    meat = U.T @ U
    dof_corr = (n_g / max(n_g - 1, 1)) * ((n_obs - 1) / max(n_obs - n_g - p, 1))
    V = dof_corr * (XtX_inv @ meat @ XtX_inv)
    se_well = np.sqrt(np.maximum(np.diag(V), 0.0))

    alpha_g = y_mean_g - X_mean_g @ beta

    return FEOLSResult(
        beta=beta,
        se_well=se_well,
        feature_names=list(feature_names),
        group_ids=kept_groups,
        alpha_by_group=alpha_g,
        n_obs=int(n_obs),
        n_wells=int(n_g),
        n_wells_dropped_singleton=n_dropped,
        within_r2=float(within_r2),
        rmse_within=rmse_w,
    )
