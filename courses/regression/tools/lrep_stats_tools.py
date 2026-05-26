"""
lrep_stats_tools.py

Python tools for the course "Linear Regression and Design of Experiments".
Built to be used either directly in notebooks/scripts or as callable tools inside an AI agent.

Main topics covered:
- Simple linear regression
- Multiple linear regression
- Regression confidence/prediction intervals
- Regression ANOVA tables and F/t tests
- Correlation test
- Regression diagnostics: Durbin-Watson, VIF, residual normality, Breusch-Pagan
- One-way ANOVA, LSD, Duncan
- Randomized block ANOVA
- Latin square ANOVA
- Two-way fixed-effect ANOVA with interaction
- Experimental design randomization helpers

Dependencies:
    pip install numpy scipy pandas

All returned outputs are plain dictionaries/lists so they can be serialized to JSON by an agent.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import isfinite, sqrt
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union
import random

import numpy as np

try:
    from scipy import stats
except Exception:  # pragma: no cover
    stats = None


Number = Union[int, float, np.number]
ArrayLike = Union[Sequence[Number], np.ndarray]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _require_scipy() -> None:
    if stats is None:
        raise ImportError("This tool requires scipy. Install it with: pip install scipy")


def _to_1d(values: ArrayLike, name: str = "values") -> np.ndarray:
    arr = np.asarray(values, dtype=float).reshape(-1)
    if arr.size == 0:
        raise ValueError(f"{name} cannot be empty")
    if np.any(~np.isfinite(arr)):
        raise ValueError(f"{name} contains non-finite values")
    return arr


def _to_2d(values: Any, name: str = "values") -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    if arr.ndim != 2:
        raise ValueError(f"{name} must be a 2D array")
    if arr.size == 0:
        raise ValueError(f"{name} cannot be empty")
    if np.any(~np.isfinite(arr)):
        raise ValueError(f"{name} contains non-finite values")
    return arr


def _json_float(x: Any) -> Optional[float]:
    try:
        val = float(x)
    except Exception:
        return None
    if not isfinite(val):
        return None
    return val


def _json_list(arr: Any, ndigits: Optional[int] = None) -> List[Any]:
    out = np.asarray(arr).tolist()
    if ndigits is None:
        return out

    def round_recursive(v: Any) -> Any:
        if isinstance(v, list):
            return [round_recursive(item) for item in v]
        try:
            f = float(v)
            return round(f, ndigits) if isfinite(f) else None
        except Exception:
            return v

    return round_recursive(out)


def _decision(p_value: float, alpha: float) -> str:
    return "reject H0" if p_value < alpha else "do not reject H0"


def _validate_alpha(alpha: float) -> None:
    if not (0 < alpha < 1):
        raise ValueError("alpha must be between 0 and 1")


def _format_anova_row(source: str, ss: float, df: int, ms: Optional[float], f: Optional[float], p: Optional[float]) -> Dict[str, Any]:
    return {
        "source": source,
        "SS": _json_float(ss),
        "df": int(df),
        "MS": _json_float(ms),
        "F": _json_float(f),
        "p_value": _json_float(p),
    }


def _as_group_dict(groups: Union[Mapping[str, ArrayLike], Sequence[ArrayLike]]) -> Dict[str, np.ndarray]:
    if isinstance(groups, Mapping):
        out = {str(k): _to_1d(v, f"group {k}") for k, v in groups.items()}
    else:
        out = {f"group_{i+1}": _to_1d(v, f"group_{i+1}") for i, v in enumerate(groups)}
    if len(out) < 2:
        raise ValueError("At least two groups are required")
    for name, vals in out.items():
        if vals.size < 2:
            raise ValueError(f"{name} must contain at least two observations")
    return out


# ---------------------------------------------------------------------------
# Regression tools
# ---------------------------------------------------------------------------

def simple_linear_regression(
    x: ArrayLike,
    y: ArrayLike,
    alpha: float = 0.05,
    xh: Optional[Union[Number, Sequence[Number]]] = None,
) -> Dict[str, Any]:
    """
    Fit simple linear regression: y = b0 + b1*x + error.

    Returns coefficients, residuals, SSE/SSR/SSTO, MSE/MSR, F test, t tests,
    confidence intervals for beta0/beta1, and optional confidence/prediction
    intervals for one or more xh values.
    """
    _require_scipy()
    _validate_alpha(alpha)

    x_arr = _to_1d(x, "x")
    y_arr = _to_1d(y, "y")
    if x_arr.size != y_arr.size:
        raise ValueError("x and y must have the same length")
    n = x_arr.size
    if n < 3:
        raise ValueError("Simple regression requires at least 3 observations")

    x_bar = float(np.mean(x_arr))
    y_bar = float(np.mean(y_arr))
    sxx = float(np.sum((x_arr - x_bar) ** 2))
    syy = float(np.sum((y_arr - y_bar) ** 2))
    sxy = float(np.sum((x_arr - x_bar) * (y_arr - y_bar)))
    if sxx == 0:
        raise ValueError("Sxx is zero; x has no variation")

    b1 = sxy / sxx
    b0 = y_bar - b1 * x_bar
    y_hat = b0 + b1 * x_arr
    residuals = y_arr - y_hat

    sse = float(np.sum(residuals ** 2))
    ssto = syy
    ssr = ssto - sse
    df_error = n - 2
    mse = sse / df_error
    msr = ssr / 1
    f_stat = msr / mse if mse > 0 else np.inf
    f_p = float(stats.f.sf(f_stat, 1, df_error))

    r = sxy / sqrt(sxx * syy) if syy > 0 else np.nan
    r2 = ssr / ssto if ssto > 0 else np.nan
    adjusted_r2 = 1 - (mse / (ssto / (n - 1))) if ssto > 0 else np.nan

    se_b1 = sqrt(mse / sxx)
    se_b0 = sqrt(mse * (1 / n + (x_bar ** 2) / sxx))
    tcrit = float(stats.t.ppf(1 - alpha / 2, df_error))

    t_b1 = b1 / se_b1 if se_b1 > 0 else np.inf
    t_b0 = b0 / se_b0 if se_b0 > 0 else np.inf
    p_b1 = float(2 * stats.t.sf(abs(t_b1), df_error))
    p_b0 = float(2 * stats.t.sf(abs(t_b0), df_error))

    result: Dict[str, Any] = {
        "model": "simple_linear_regression",
        "alpha": alpha,
        "n": n,
        "equation": f"y_hat = {b0:.10g} + {b1:.10g} * x",
        "coefficients": {
            "b0_intercept": b0,
            "b1_slope": b1,
        },
        "means": {"x_bar": x_bar, "y_bar": y_bar},
        "sums": {"Sxx": sxx, "Syy_SSTO": syy, "Sxy": sxy},
        "fit": {
            "SSE": sse,
            "SSR": ssr,
            "SSTO": ssto,
            "MSE": mse,
            "MSR": msr,
            "RMSE": sqrt(mse),
            "r": _json_float(r),
            "r_squared": _json_float(r2),
            "adjusted_r_squared": _json_float(adjusted_r2),
        },
        "anova_table": [
            _format_anova_row("Regression", ssr, 1, msr, f_stat, f_p),
            _format_anova_row("Error", sse, df_error, mse, None, None),
            _format_anova_row("Total", ssto, n - 1, None, None, None),
        ],
        "model_f_test": {
            "H0": "beta1 = 0",
            "H1": "beta1 != 0",
            "F": f_stat,
            "df1": 1,
            "df2": df_error,
            "p_value": f_p,
            "decision": _decision(f_p, alpha),
        },
        "coefficient_tests": {
            "b0_intercept": {
                "estimate": b0,
                "standard_error": se_b0,
                "t": t_b0,
                "df": df_error,
                "p_value": p_b0,
                "confidence_interval": [b0 - tcrit * se_b0, b0 + tcrit * se_b0],
            },
            "b1_slope": {
                "estimate": b1,
                "standard_error": se_b1,
                "t": t_b1,
                "df": df_error,
                "p_value": p_b1,
                "confidence_interval": [b1 - tcrit * se_b1, b1 + tcrit * se_b1],
            },
        },
        "y_hat": _json_list(y_hat),
        "residuals": _json_list(residuals),
    }

    if xh is not None:
        xh_arr = np.asarray([xh] if np.isscalar(xh) else xh, dtype=float).reshape(-1)
        predictions: List[Dict[str, Any]] = []
        for value in xh_arr:
            yh = float(b0 + b1 * value)
            se_mean = sqrt(mse * (1 / n + ((value - x_bar) ** 2) / sxx))
            se_prediction = sqrt(mse * (1 + 1 / n + ((value - x_bar) ** 2) / sxx))
            predictions.append(
                {
                    "x_h": float(value),
                    "y_hat_h": yh,
                    "confidence_interval_E_yh": [yh - tcrit * se_mean, yh + tcrit * se_mean],
                    "prediction_interval_yh": [yh - tcrit * se_prediction, yh + tcrit * se_prediction],
                    "S_y_hat_h": se_mean,
                    "S_prediction": se_prediction,
                }
            )
        result["predictions"] = predictions

    return result


def multiple_linear_regression(
    X: Any,
    y: ArrayLike,
    alpha: float = 0.05,
    xh: Optional[Any] = None,
    add_intercept: bool = True,
    feature_names: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """
    Fit multiple linear regression using the normal-equation matrix form.

    Model: Y = X*beta + error.
    If add_intercept=True, X should not include the intercept column.
    """
    _require_scipy()
    _validate_alpha(alpha)

    X_raw = _to_2d(X, "X")
    y_arr = _to_1d(y, "y")
    n = y_arr.size
    if X_raw.shape[0] != n:
        raise ValueError("X rows must match y length")

    if add_intercept:
        X_design = np.column_stack([np.ones(n), X_raw])
        if feature_names is None:
            names = ["intercept"] + [f"x{i+1}" for i in range(X_raw.shape[1])]
        else:
            if len(feature_names) != X_raw.shape[1]:
                raise ValueError("feature_names length must match number of X columns")
            names = ["intercept"] + list(feature_names)
    else:
        X_design = X_raw
        if feature_names is None:
            names = [f"b{i}" for i in range(X_raw.shape[1])]
        else:
            if len(feature_names) != X_raw.shape[1]:
                raise ValueError("feature_names length must match number of X columns")
            names = list(feature_names)

    p = X_design.shape[1]
    k = p - 1 if add_intercept else p
    df_error = n - p
    df_regression = p - 1 if add_intercept else p
    if df_error <= 0:
        raise ValueError("Not enough observations for this number of coefficients")
    if df_regression <= 0:
        raise ValueError("At least one explanatory variable is required")

    xtx = X_design.T @ X_design
    rank = int(np.linalg.matrix_rank(xtx))
    xtx_inv = np.linalg.pinv(xtx)
    b = xtx_inv @ X_design.T @ y_arr
    y_hat = X_design @ b
    residuals = y_arr - y_hat

    sse = float(residuals.T @ residuals)
    ssto = float(np.sum((y_arr - np.mean(y_arr)) ** 2))
    ssr = ssto - sse
    mse = sse / df_error
    msr = ssr / df_regression
    f_stat = msr / mse if mse > 0 else np.inf
    f_p = float(stats.f.sf(f_stat, df_regression, df_error))
    r2 = ssr / ssto if ssto > 0 else np.nan
    adjusted_r2 = 1 - (mse / (ssto / (n - 1))) if ssto > 0 else np.nan

    cov_b = mse * xtx_inv
    se = np.sqrt(np.maximum(np.diag(cov_b), 0.0))
    tcrit = float(stats.t.ppf(1 - alpha / 2, df_error))
    t_stats = np.divide(b, se, out=np.full_like(b, np.inf, dtype=float), where=se > 0)
    p_values = 2 * stats.t.sf(np.abs(t_stats), df_error)

    coefficient_rows: List[Dict[str, Any]] = []
    for idx, name in enumerate(names):
        coefficient_rows.append(
            {
                "name": name,
                "estimate": float(b[idx]),
                "standard_error": float(se[idx]),
                "t": float(t_stats[idx]),
                "df": df_error,
                "p_value": float(p_values[idx]),
                "confidence_interval": [
                    float(b[idx] - tcrit * se[idx]),
                    float(b[idx] + tcrit * se[idx]),
                ],
            }
        )

    result: Dict[str, Any] = {
        "model": "multiple_linear_regression",
        "alpha": alpha,
        "n": n,
        "k_explanatory_variables": k,
        "rank_XtX": rank,
        "warning": None if rank == p else "X'X is not full rank; pseudo-inverse was used. Check multicollinearity.",
        "coefficients": coefficient_rows,
        "fit": {
            "SSE": sse,
            "SSR": ssr,
            "SSTO": ssto,
            "MSE": mse,
            "MSR": msr,
            "RMSE": sqrt(mse),
            "r_squared": _json_float(r2),
            "adjusted_r_squared": _json_float(adjusted_r2),
        },
        "anova_table": [
            _format_anova_row("Regression", ssr, df_regression, msr, f_stat, f_p),
            _format_anova_row("Error", sse, df_error, mse, None, None),
            _format_anova_row("Total", ssto, n - 1, None, None, None),
        ],
        "model_f_test": {
            "H0": "all non-intercept beta coefficients equal 0",
            "H1": "at least one non-intercept beta is not 0",
            "F": f_stat,
            "df1": df_regression,
            "df2": df_error,
            "p_value": f_p,
            "decision": _decision(f_p, alpha),
        },
        "covariance_matrix_b": _json_list(cov_b),
        "y_hat": _json_list(y_hat),
        "residuals": _json_list(residuals),
    }

    if xh is not None:
        xh_arr = np.asarray(xh, dtype=float)
        if xh_arr.ndim == 1:
            xh_arr = xh_arr.reshape(1, -1)
        if add_intercept and xh_arr.shape[1] == X_raw.shape[1]:
            Xh = np.column_stack([np.ones(xh_arr.shape[0]), xh_arr])
        elif xh_arr.shape[1] == p:
            Xh = xh_arr
        else:
            raise ValueError("xh must have either k columns without intercept or k+1 columns with intercept")

        predictions: List[Dict[str, Any]] = []
        for row in Xh:
            yh = float(row @ b)
            leverage = float(row @ xtx_inv @ row.T)
            se_mean = sqrt(max(mse * leverage, 0.0))
            se_prediction = sqrt(max(mse * (1 + leverage), 0.0))
            predictions.append(
                {
                    "x_h_design_row": _json_list(row),
                    "y_hat_h": yh,
                    "leverage_h": leverage,
                    "confidence_interval_E_yh": [yh - tcrit * se_mean, yh + tcrit * se_mean],
                    "prediction_interval_yh": [yh - tcrit * se_prediction, yh + tcrit * se_prediction],
                    "S_y_hat_h": se_mean,
                    "S_prediction": se_prediction,
                }
            )
        result["predictions"] = predictions

    return result


def correlation_test(x: ArrayLike, y: ArrayLike, alpha: float = 0.05) -> Dict[str, Any]:
    """Test H0: rho = 0 for the correlation between x and y."""
    _require_scipy()
    _validate_alpha(alpha)
    x_arr = _to_1d(x, "x")
    y_arr = _to_1d(y, "y")
    if x_arr.size != y_arr.size:
        raise ValueError("x and y must have the same length")
    n = x_arr.size
    if n < 3:
        raise ValueError("Correlation test requires at least 3 observations")
    r = float(np.corrcoef(x_arr, y_arr)[0, 1])
    t_stat = r * sqrt((n - 2) / (1 - r ** 2)) if abs(r) < 1 else np.inf
    p_value = float(2 * stats.t.sf(abs(t_stat), n - 2))
    return {
        "test": "correlation_test_rho_equals_zero",
        "H0": "rho = 0",
        "H1": "rho != 0",
        "n": n,
        "r": r,
        "r_squared": r ** 2,
        "t": t_stat,
        "df": n - 2,
        "p_value": p_value,
        "decision": _decision(p_value, alpha),
    }


def regression_assumption_checks(
    X: Any,
    y: ArrayLike,
    alpha: float = 0.05,
    add_intercept: bool = True,
) -> Dict[str, Any]:
    """
    Run common regression diagnostic calculations:
    - Durbin-Watson for residual independence patterns
    - Standardized and internally studentized residuals
    - VIF for multicollinearity
    - Normality checks: Shapiro, Kolmogorov-Smirnov, chi-square goodness-of-fit
    - Breusch-Pagan style heteroscedasticity check
    """
    _require_scipy()
    _validate_alpha(alpha)
    reg = multiple_linear_regression(X, y, alpha=alpha, add_intercept=add_intercept)
    residuals = _to_1d(reg["residuals"], "residuals")
    y_arr = _to_1d(y, "y")
    X_raw = _to_2d(X, "X")
    n = y_arr.size

    if add_intercept:
        X_design = np.column_stack([np.ones(n), X_raw])
    else:
        X_design = X_raw

    xtx_inv = np.linalg.pinv(X_design.T @ X_design)
    hat = X_design @ xtx_inv @ X_design.T
    leverage = np.diag(hat)
    mse = float(reg["fit"]["MSE"])
    sse = float(reg["fit"]["SSE"])

    durbin_watson = float(np.sum(np.diff(residuals) ** 2) / sse) if sse > 0 else np.nan
    standardized = residuals / np.std(residuals, ddof=1)
    internally_studentized = residuals / np.sqrt(np.maximum(mse * (1 - leverage), 1e-15))

    # VIF: regress each X column on all other X columns.
    vif_rows: List[Dict[str, Any]] = []
    if X_raw.shape[1] >= 2:
        for j in range(X_raw.shape[1]):
            target = X_raw[:, j]
            others = np.delete(X_raw, j, axis=1)
            aux = multiple_linear_regression(others, target, alpha=alpha, add_intercept=True)
            r2_j = aux["fit"]["r_squared"]
            vif = float("inf") if r2_j is not None and r2_j >= 1 else 1 / (1 - float(r2_j))
            vif_rows.append({"variable_index": j, "R2_against_other_X": r2_j, "VIF": vif})

    # Normality checks.
    shapiro = None
    if 3 <= n <= 5000:
        shapiro_stat, shapiro_p = stats.shapiro(residuals)
        shapiro = {"statistic": float(shapiro_stat), "p_value": float(shapiro_p), "decision": _decision(float(shapiro_p), alpha)}

    ks_stat, ks_p = stats.kstest(standardized, "norm")
    ks = {"statistic": float(ks_stat), "p_value": float(ks_p), "decision": _decision(float(ks_p), alpha)}
    chi_square = chi_square_normality_for_residuals(residuals, alpha=alpha)

    # Breusch-Pagan approximation: regress e^2 on X and use LM = n*R2 ~ chi-square(k).
    try:
        bp_aux = multiple_linear_regression(X_raw, residuals ** 2, alpha=alpha, add_intercept=True)
        bp_lm = n * float(bp_aux["fit"]["r_squared"])
        bp_df = X_raw.shape[1]
        bp_p = float(stats.chi2.sf(bp_lm, bp_df))
        breusch_pagan = {
            "H0": "homoscedasticity: constant error variance",
            "LM": bp_lm,
            "df": bp_df,
            "p_value": bp_p,
            "decision": _decision(bp_p, alpha),
        }
    except Exception as exc:  # pragma: no cover
        breusch_pagan = {"error": str(exc)}

    return {
        "diagnostics": "regression_assumption_checks",
        "alpha": alpha,
        "durbin_watson": durbin_watson,
        "durbin_watson_hint": "around 2 = no strong autocorrelation; close to 0 = positive autocorrelation; close to 4 = negative autocorrelation",
        "leverage": _json_list(leverage),
        "standardized_residuals": _json_list(standardized),
        "internally_studentized_residuals": _json_list(internally_studentized),
        "vif": vif_rows,
        "normality": {
            "shapiro": shapiro,
            "kolmogorov_smirnov": ks,
            "chi_square_goodness_of_fit": chi_square,
        },
        "heteroscedasticity": {"breusch_pagan": breusch_pagan},
    }


def chi_square_normality_for_residuals(
    residuals: ArrayLike,
    alpha: float = 0.05,
    bins: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """
    Chi-square goodness-of-fit normality check for residuals.

    The default bins follow the lecture style: (-inf,-2.5], [-2.5,-2], ...,
    [2,2.5], [2.5,inf). Degrees of freedom are k-3 for normality because
    mean, standard deviation, and n are estimated/used from data.
    """
    _require_scipy()
    _validate_alpha(alpha)
    e = _to_1d(residuals, "residuals")
    n = e.size
    if n < 5:
        raise ValueError("At least 5 residuals are recommended for this test")

    if bins is None:
        bins_arr = np.array([-np.inf, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, np.inf], dtype=float)
    else:
        bins_arr = np.asarray(bins, dtype=float)
        if bins_arr[0] != -np.inf or bins_arr[-1] != np.inf:
            raise ValueError("bins must start with -inf and end with inf")

    z = (e - np.mean(e)) / np.std(e, ddof=1)
    observed, _ = np.histogram(z, bins=bins_arr)
    probs = np.diff(stats.norm.cdf(bins_arr))
    expected = probs * n
    valid = expected > 0
    chi2_stat = float(np.sum(((observed[valid] - expected[valid]) ** 2) / expected[valid]))
    k_bins = int(np.sum(valid))
    df = max(k_bins - 3, 1)
    p_value = float(stats.chi2.sf(chi2_stat, df))

    intervals = []
    for i in range(len(bins_arr) - 1):
        intervals.append(
            {
                "interval": [float(bins_arr[i]) if np.isfinite(bins_arr[i]) else str(bins_arr[i]),
                             float(bins_arr[i + 1]) if np.isfinite(bins_arr[i + 1]) else str(bins_arr[i + 1])],
                "observed": int(observed[i]),
                "expected": float(expected[i]),
                "probability": float(probs[i]),
            }
        )

    return {
        "test": "chi_square_goodness_of_fit_normal_residuals",
        "H0": "residuals are normally distributed",
        "H1": "residuals are not normally distributed",
        "n": n,
        "chi_square": chi2_stat,
        "df": df,
        "p_value": p_value,
        "decision": _decision(p_value, alpha),
        "warning": "Some expected counts are below 5; consider merging intervals or using KS/Shapiro." if np.any(expected < 5) else None,
        "interval_table": intervals,
    }


def variance_f_test(group1: ArrayLike, group2: ArrayLike, alpha: float = 0.05) -> Dict[str, Any]:
    """Two-sided F test for equality of two variances."""
    _require_scipy()
    _validate_alpha(alpha)
    g1 = _to_1d(group1, "group1")
    g2 = _to_1d(group2, "group2")
    if g1.size < 2 or g2.size < 2:
        raise ValueError("Each group must contain at least two observations")
    s1 = float(np.var(g1, ddof=1))
    s2 = float(np.var(g2, ddof=1))
    if s1 == 0 or s2 == 0:
        raise ValueError("Both sample variances must be positive")
    f = s1 / s2
    df1, df2 = g1.size - 1, g2.size - 1
    p_lower = stats.f.cdf(f, df1, df2)
    p_upper = stats.f.sf(f, df1, df2)
    p_two_sided = float(2 * min(p_lower, p_upper))
    p_two_sided = min(p_two_sided, 1.0)
    return {
        "test": "two_sample_variance_f_test",
        "H0": "sigma1^2 = sigma2^2",
        "H1": "sigma1^2 != sigma2^2",
        "variance_group1": s1,
        "variance_group2": s2,
        "F": f,
        "df1": df1,
        "df2": df2,
        "p_value": p_two_sided,
        "decision": _decision(p_two_sided, alpha),
    }


# ---------------------------------------------------------------------------
# ANOVA tools
# ---------------------------------------------------------------------------

def one_way_anova(groups: Union[Mapping[str, ArrayLike], Sequence[ArrayLike]], alpha: float = 0.05) -> Dict[str, Any]:
    """
    One-way ANOVA for k groups, equal or unequal group sizes.
    Tests H0: all group means are equal.
    """
    _require_scipy()
    _validate_alpha(alpha)
    group_dict = _as_group_dict(groups)

    k = len(group_dict)
    all_values = np.concatenate(list(group_dict.values()))
    N = all_values.size
    grand_mean = float(np.mean(all_values))

    means = {name: float(np.mean(vals)) for name, vals in group_dict.items()}
    sizes = {name: int(vals.size) for name, vals in group_dict.items()}
    variances = {name: float(np.var(vals, ddof=1)) for name, vals in group_dict.items()}

    ss_between = float(sum(vals.size * (np.mean(vals) - grand_mean) ** 2 for vals in group_dict.values()))
    ss_within = float(sum(np.sum((vals - np.mean(vals)) ** 2) for vals in group_dict.values()))
    ss_total = float(np.sum((all_values - grand_mean) ** 2))

    df_between = k - 1
    df_within = N - k
    ms_between = ss_between / df_between
    ms_within = ss_within / df_within
    f_stat = ms_between / ms_within if ms_within > 0 else np.inf
    p_value = float(stats.f.sf(f_stat, df_between, df_within))

    return {
        "test": "one_way_anova_completely_randomized",
        "alpha": alpha,
        "H0": "mu1 = mu2 = ... = muk",
        "H1": "at least one group mean differs",
        "k_groups": k,
        "N": N,
        "group_sizes": sizes,
        "group_means": means,
        "group_variances": variances,
        "grand_mean": grand_mean,
        "anova_table": [
            _format_anova_row("Between treatments", ss_between, df_between, ms_between, f_stat, p_value),
            _format_anova_row("Within/Error", ss_within, df_within, ms_within, None, None),
            _format_anova_row("Total", ss_total, N - 1, None, None, None),
        ],
        "F": f_stat,
        "p_value": p_value,
        "decision": _decision(p_value, alpha),
    }


def lsd_posthoc(
    groups: Union[Mapping[str, ArrayLike], Sequence[ArrayLike]],
    alpha: float = 0.05,
    ms_error: Optional[float] = None,
    df_error: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Least Significant Difference (LSD) pairwise comparisons.

    If ms_error and df_error are not supplied, they are taken from one-way ANOVA.
    """
    _require_scipy()
    _validate_alpha(alpha)
    group_dict = _as_group_dict(groups)

    if ms_error is None or df_error is None:
        anova = one_way_anova(group_dict, alpha=alpha)
        ms_error = float(anova["anova_table"][1]["MS"])
        df_error = int(anova["anova_table"][1]["df"])
    if ms_error <= 0 or df_error <= 0:
        raise ValueError("ms_error and df_error must be positive")

    tcrit = float(stats.t.ppf(1 - alpha / 2, df_error))
    rows: List[Dict[str, Any]] = []
    for g1, g2 in combinations(group_dict.keys(), 2):
        y1, y2 = group_dict[g1], group_dict[g2]
        mean_diff = float(np.mean(y1) - np.mean(y2))
        se = sqrt(ms_error * (1 / y1.size + 1 / y2.size))
        t_stat = mean_diff / se if se > 0 else np.inf
        p_value = float(2 * stats.t.sf(abs(t_stat), df_error))
        lsd = tcrit * se
        rows.append(
            {
                "group_1": g1,
                "group_2": g2,
                "mean_1": float(np.mean(y1)),
                "mean_2": float(np.mean(y2)),
                "difference_mean1_minus_mean2": mean_diff,
                "abs_difference": abs(mean_diff),
                "LSD_critical_difference": lsd,
                "standard_error": se,
                "t": t_stat,
                "p_value": p_value,
                "significant": abs(mean_diff) > lsd,
            }
        )

    return {
        "method": "LSD_pairwise_comparisons",
        "alpha": alpha,
        "ms_error": ms_error,
        "df_error": df_error,
        "t_critical_two_sided": tcrit,
        "comparisons": rows,
    }


def duncan_posthoc_equal_n(
    groups: Union[Mapping[str, ArrayLike], Sequence[ArrayLike]],
    alpha: float = 0.05,
    ms_error: Optional[float] = None,
    df_error: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Duncan's multiple range test for equal group sizes.

    Uses scipy.stats.studentized_range for critical range values.
    """
    _require_scipy()
    _validate_alpha(alpha)
    if not hasattr(stats, "studentized_range"):
        raise ImportError("scipy.stats.studentized_range is required. Upgrade scipy.")

    group_dict = _as_group_dict(groups)
    sizes = {name: vals.size for name, vals in group_dict.items()}
    unique_sizes = set(sizes.values())
    if len(unique_sizes) != 1:
        raise ValueError("Duncan test here supports equal group sizes only")
    n_per_group = unique_sizes.pop()

    if ms_error is None or df_error is None:
        anova = one_way_anova(group_dict, alpha=alpha)
        ms_error = float(anova["anova_table"][1]["MS"])
        df_error = int(anova["anova_table"][1]["df"])
    if ms_error <= 0 or df_error <= 0:
        raise ValueError("ms_error and df_error must be positive")

    sorted_items = sorted(((name, float(np.mean(vals))) for name, vals in group_dict.items()), key=lambda item: item[1])
    comparisons: List[Dict[str, Any]] = []
    for i in range(len(sorted_items)):
        for j in range(i + 1, len(sorted_items)):
            low_name, low_mean = sorted_items[i]
            high_name, high_mean = sorted_items[j]
            p_range = j - i + 1
            qcrit = float(stats.studentized_range.ppf(1 - alpha, p_range, df_error))
            critical_difference = qcrit * sqrt(ms_error / n_per_group)
            diff = high_mean - low_mean
            comparisons.append(
                {
                    "low_group": low_name,
                    "high_group": high_name,
                    "range_p": p_range,
                    "low_mean": low_mean,
                    "high_mean": high_mean,
                    "difference": diff,
                    "q_critical": qcrit,
                    "critical_difference": critical_difference,
                    "significant": diff > critical_difference,
                }
            )

    return {
        "method": "Duncan_multiple_range_test_equal_n",
        "alpha": alpha,
        "n_per_group": n_per_group,
        "ms_error": ms_error,
        "df_error": df_error,
        "sorted_group_means": [{"group": name, "mean": mean} for name, mean in sorted_items],
        "comparisons": comparisons,
    }


def randomized_block_anova(
    data: Any,
    alpha: float = 0.05,
    block_names: Optional[Sequence[str]] = None,
    treatment_names: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """
    Randomized complete block design ANOVA.

    data must be a matrix with rows=blocks and columns=treatments.
    Each treatment appears once in each block.
    """
    _require_scipy()
    _validate_alpha(alpha)
    Y = _to_2d(data, "data")
    n_blocks, k_treatments = Y.shape
    if n_blocks < 2 or k_treatments < 2:
        raise ValueError("Need at least 2 blocks and 2 treatments")

    grand = float(np.mean(Y))
    block_means = np.mean(Y, axis=1)
    treatment_means = np.mean(Y, axis=0)

    sst = float(np.sum((Y - grand) ** 2))
    ss_treat = float(n_blocks * np.sum((treatment_means - grand) ** 2))
    ss_block = float(k_treatments * np.sum((block_means - grand) ** 2))
    ss_error = sst - ss_treat - ss_block

    df_treat = k_treatments - 1
    df_block = n_blocks - 1
    df_error = df_treat * df_block
    df_total = n_blocks * k_treatments - 1

    ms_treat = ss_treat / df_treat
    ms_block = ss_block / df_block
    ms_error = ss_error / df_error
    f_treat = ms_treat / ms_error if ms_error > 0 else np.inf
    f_block = ms_block / ms_error if ms_error > 0 else np.inf
    p_treat = float(stats.f.sf(f_treat, df_treat, df_error))
    p_block = float(stats.f.sf(f_block, df_block, df_error))

    return {
        "test": "randomized_block_anova",
        "alpha": alpha,
        "n_blocks": n_blocks,
        "k_treatments": k_treatments,
        "block_names": list(block_names) if block_names is not None else [f"block_{i+1}" for i in range(n_blocks)],
        "treatment_names": list(treatment_names) if treatment_names is not None else [f"treatment_{j+1}" for j in range(k_treatments)],
        "grand_mean": grand,
        "block_means": _json_list(block_means),
        "treatment_means": _json_list(treatment_means),
        "anova_table": [
            _format_anova_row("Treatments", ss_treat, df_treat, ms_treat, f_treat, p_treat),
            _format_anova_row("Blocks", ss_block, df_block, ms_block, f_block, p_block),
            _format_anova_row("Error", ss_error, df_error, ms_error, None, None),
            _format_anova_row("Total", sst, df_total, None, None, None),
        ],
        "treatment_decision": _decision(p_treat, alpha),
        "block_decision": _decision(p_block, alpha),
    }


def latin_square_anova(
    values: Any,
    treatments: Sequence[Sequence[Any]],
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """
    Latin square ANOVA.

    values: numeric n x n matrix.
    treatments: n x n labels matrix. Each treatment must appear exactly n times.
    """
    _require_scipy()
    _validate_alpha(alpha)
    Y = _to_2d(values, "values")
    trt = np.asarray(treatments, dtype=object)
    if Y.shape[0] != Y.shape[1]:
        raise ValueError("Latin square values must be n x n")
    if trt.shape != Y.shape:
        raise ValueError("treatments labels matrix must match values shape")
    n = Y.shape[0]
    if n < 3:
        raise ValueError("Latin square ANOVA requires n >= 3")

    labels, counts = np.unique(trt, return_counts=True)
    if len(labels) != n or any(count != n for count in counts):
        raise ValueError("There must be exactly n treatments, each appearing exactly n times")

    grand = float(np.mean(Y))
    row_means = np.mean(Y, axis=1)
    col_means = np.mean(Y, axis=0)
    treatment_means = {str(label): float(np.mean(Y[trt == label])) for label in labels}

    sst = float(np.sum((Y - grand) ** 2))
    ss_row = float(n * np.sum((row_means - grand) ** 2))
    ss_col = float(n * np.sum((col_means - grand) ** 2))
    ss_treat = float(n * sum((mean - grand) ** 2 for mean in treatment_means.values()))
    ss_error = sst - ss_row - ss_col - ss_treat

    df = n - 1
    df_error = (n - 1) * (n - 2)
    df_total = n * n - 1
    ms_row = ss_row / df
    ms_col = ss_col / df
    ms_treat = ss_treat / df
    ms_error = ss_error / df_error

    f_row = ms_row / ms_error if ms_error > 0 else np.inf
    f_col = ms_col / ms_error if ms_error > 0 else np.inf
    f_treat = ms_treat / ms_error if ms_error > 0 else np.inf
    p_row = float(stats.f.sf(f_row, df, df_error))
    p_col = float(stats.f.sf(f_col, df, df_error))
    p_treat = float(stats.f.sf(f_treat, df, df_error))

    return {
        "test": "latin_square_anova",
        "alpha": alpha,
        "n": n,
        "grand_mean": grand,
        "row_means": _json_list(row_means),
        "column_means": _json_list(col_means),
        "treatment_means": treatment_means,
        "anova_table": [
            _format_anova_row("Rows", ss_row, df, ms_row, f_row, p_row),
            _format_anova_row("Columns", ss_col, df, ms_col, f_col, p_col),
            _format_anova_row("Treatments", ss_treat, df, ms_treat, f_treat, p_treat),
            _format_anova_row("Error", ss_error, df_error, ms_error, None, None),
            _format_anova_row("Total", sst, df_total, None, None, None),
        ],
        "row_decision": _decision(p_row, alpha),
        "column_decision": _decision(p_col, alpha),
        "treatment_decision": _decision(p_treat, alpha),
    }


def _nested_from_two_way_data(data: Any) -> Dict[str, Dict[str, np.ndarray]]:
    """Convert supported two-way inputs to nested dict {A: {B: values}}."""
    if isinstance(data, Mapping):
        nested: Dict[str, Dict[str, np.ndarray]] = {}
        for a_level, sub in data.items():
            if not isinstance(sub, Mapping):
                raise ValueError("Nested mapping must be {A_level: {B_level: [values]}}")
            nested[str(a_level)] = {str(b_level): _to_1d(vals, f"cell {a_level},{b_level}") for b_level, vals in sub.items()}
        return nested

    if isinstance(data, Sequence):
        nested = {}
        for row in data:
            if not isinstance(row, Mapping):
                raise ValueError("List input must contain dict rows with keys: a, b, y")
            if not {"a", "b", "y"}.issubset(row.keys()):
                raise ValueError("Each row must contain keys: a, b, y")
            a = str(row["a"])
            b = str(row["b"])
            y = float(row["y"])
            nested.setdefault(a, {}).setdefault(b, []).append(y)
        return {a: {b: _to_1d(vals, f"cell {a},{b}") for b, vals in sub.items()} for a, sub in nested.items()}

    raise ValueError("Unsupported data format")


def two_way_anova_fixed(data: Any, alpha: float = 0.05) -> Dict[str, Any]:
    """
    Balanced two-way fixed-effect ANOVA with interaction.

    Supported inputs:
    1) Nested dict: {"A1": {"B1": [..], "B2": [..]}, "A2": {...}}
    2) List of rows: [{"a": "A1", "b": "B1", "y": 4.2}, ...]

    The lecture-style model assumes equal number of repeats n in each cell.
    """
    _require_scipy()
    _validate_alpha(alpha)
    nested = _nested_from_two_way_data(data)

    a_levels = list(nested.keys())
    b_levels = sorted(set().union(*(sub.keys() for sub in nested.values())))
    a = len(a_levels)
    b = len(b_levels)
    if a < 2 or b < 2:
        raise ValueError("Need at least 2 levels for each factor")

    cell_sizes = []
    for a_level in a_levels:
        if set(nested[a_level].keys()) != set(b_levels):
            raise ValueError("Every A level must contain every B level")
        for b_level in b_levels:
            cell_sizes.append(nested[a_level][b_level].size)
    if len(set(cell_sizes)) != 1:
        raise ValueError("Balanced two-way ANOVA requires equal number of observations in every cell")
    n = cell_sizes[0]
    if n < 2:
        raise ValueError("Need at least 2 observations per cell to estimate within-cell error")

    Y = np.zeros((a, b, n), dtype=float)
    for i, a_level in enumerate(a_levels):
        for j, b_level in enumerate(b_levels):
            Y[i, j, :] = nested[a_level][b_level]

    grand = float(np.mean(Y))
    a_means = np.mean(Y, axis=(1, 2))
    b_means = np.mean(Y, axis=(0, 2))
    cell_means = np.mean(Y, axis=2)

    sst = float(np.sum((Y - grand) ** 2))
    ss_a = float(b * n * np.sum((a_means - grand) ** 2))
    ss_b = float(a * n * np.sum((b_means - grand) ** 2))
    ss_cells = float(n * np.sum((cell_means - grand) ** 2))
    ss_ab = ss_cells - ss_a - ss_b
    ss_error = float(np.sum((Y - cell_means[:, :, None]) ** 2))

    df_a = a - 1
    df_b = b - 1
    df_ab = (a - 1) * (b - 1)
    df_error = a * b * (n - 1)
    df_total = a * b * n - 1

    ms_a = ss_a / df_a
    ms_b = ss_b / df_b
    ms_ab = ss_ab / df_ab
    ms_error = ss_error / df_error

    f_a = ms_a / ms_error if ms_error > 0 else np.inf
    f_b = ms_b / ms_error if ms_error > 0 else np.inf
    f_ab = ms_ab / ms_error if ms_error > 0 else np.inf

    p_a = float(stats.f.sf(f_a, df_a, df_error))
    p_b = float(stats.f.sf(f_b, df_b, df_error))
    p_ab = float(stats.f.sf(f_ab, df_ab, df_error))

    interaction_note = (
        "Interaction is significant; interpret simple effects/slices rather than main effects alone."
        if p_ab < alpha
        else "Interaction is not significant; main effects A and B can be interpreted."
    )

    return {
        "test": "two_way_anova_fixed_balanced",
        "alpha": alpha,
        "factor_A_levels": a_levels,
        "factor_B_levels": b_levels,
        "n_per_cell": int(n),
        "grand_mean": grand,
        "A_means": {a_levels[i]: float(a_means[i]) for i in range(a)},
        "B_means": {b_levels[j]: float(b_means[j]) for j in range(b)},
        "cell_means": {
            a_levels[i]: {b_levels[j]: float(cell_means[i, j]) for j in range(b)} for i in range(a)
        },
        "anova_table": [
            _format_anova_row("Factor A", ss_a, df_a, ms_a, f_a, p_a),
            _format_anova_row("Factor B", ss_b, df_b, ms_b, f_b, p_b),
            _format_anova_row("Interaction A*B", ss_ab, df_ab, ms_ab, f_ab, p_ab),
            _format_anova_row("Error", ss_error, df_error, ms_error, None, None),
            _format_anova_row("Total", sst, df_total, None, None, None),
        ],
        "interaction_decision": _decision(p_ab, alpha),
        "A_decision": _decision(p_a, alpha),
        "B_decision": _decision(p_b, alpha),
        "interpretation_note": interaction_note,
    }


# ---------------------------------------------------------------------------
# Experimental design helpers
# ---------------------------------------------------------------------------

def completely_randomized_design(
    treatments: Sequence[Any],
    replications: Union[int, Mapping[Any, int]],
    seed: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Create randomized assignments for a completely randomized design."""
    rng = random.Random(seed)
    assignments: List[Any] = []
    if isinstance(replications, Mapping):
        for treatment in treatments:
            reps = int(replications[treatment])
            assignments.extend([treatment] * reps)
    else:
        reps = int(replications)
        assignments = [treatment for treatment in treatments for _ in range(reps)]
    rng.shuffle(assignments)
    return [{"unit": i + 1, "treatment": assignments[i]} for i in range(len(assignments))]


def randomized_block_design(
    treatments: Sequence[Any],
    blocks: Sequence[Any],
    seed: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Create randomized complete block design assignments."""
    rng = random.Random(seed)
    rows: List[Dict[str, Any]] = []
    for block in blocks:
        shuffled = list(treatments)
        rng.shuffle(shuffled)
        for position, treatment in enumerate(shuffled, start=1):
            rows.append({"block": block, "position_in_block": position, "treatment": treatment})
    return rows


def latin_square_design(treatments: Sequence[Any], seed: Optional[int] = None) -> List[List[Any]]:
    """Generate a randomized Latin square where each treatment appears once per row and column."""
    rng = random.Random(seed)
    treatments_list = list(treatments)
    n = len(treatments_list)
    if n < 2:
        raise ValueError("At least two treatments are required")

    base = [[treatments_list[(i + j) % n] for j in range(n)] for i in range(n)]
    row_order = list(range(n))
    col_order = list(range(n))
    rng.shuffle(row_order)
    rng.shuffle(col_order)
    symbol_order = list(treatments_list)
    rng.shuffle(symbol_order)
    symbol_map = {old: new for old, new in zip(treatments_list, symbol_order)}

    randomized_square = [[symbol_map[base[i][j]] for j in col_order] for i in row_order]
    return randomized_square


# ---------------------------------------------------------------------------
# Agent registry
# ---------------------------------------------------------------------------

TOOL_REGISTRY: Dict[str, Dict[str, Any]] = {
    "simple_linear_regression": {
        "callable": simple_linear_regression,
        "description": "Fit simple linear regression, compute SSE/SSR/SSTO, ANOVA F test, t tests, CIs, and prediction intervals.",
    },
    "multiple_linear_regression": {
        "callable": multiple_linear_regression,
        "description": "Fit multiple linear regression using matrix formulas and compute model ANOVA, coefficient t tests, CIs, R^2 and adjusted R^2.",
    },
    "regression_assumption_checks": {
        "callable": regression_assumption_checks,
        "description": "Check regression assumptions: residual independence, normality, homoscedasticity, and multicollinearity.",
    },
    "correlation_test": {
        "callable": correlation_test,
        "description": "Test whether population correlation rho equals zero.",
    },
    "one_way_anova": {
        "callable": one_way_anova,
        "description": "Run one-way ANOVA for equal or unequal group sizes.",
    },
    "lsd_posthoc": {
        "callable": lsd_posthoc,
        "description": "Run LSD post-hoc pairwise comparisons after ANOVA.",
    },
    "duncan_posthoc_equal_n": {
        "callable": duncan_posthoc_equal_n,
        "description": "Run Duncan multiple range test for equal-sized groups.",
    },
    "randomized_block_anova": {
        "callable": randomized_block_anova,
        "description": "Run ANOVA for randomized complete block design.",
    },
    "latin_square_anova": {
        "callable": latin_square_anova,
        "description": "Run ANOVA for Latin square design.",
    },
    "two_way_anova_fixed": {
        "callable": two_way_anova_fixed,
        "description": "Run balanced two-way fixed-effect ANOVA with interaction.",
    },
    "completely_randomized_design": {
        "callable": completely_randomized_design,
        "description": "Generate randomized assignments for completely randomized design.",
    },
    "randomized_block_design": {
        "callable": randomized_block_design,
        "description": "Generate randomized complete block assignments.",
    },
    "latin_square_design": {
        "callable": latin_square_design,
        "description": "Generate a randomized Latin square design.",
    },
}


def list_tools() -> List[Dict[str, str]]:
    """Return a compact list of available tool names and descriptions."""
    return [{"name": name, "description": meta["description"]} for name, meta in TOOL_REGISTRY.items()]


def call_tool(name: str, **kwargs: Any) -> Any:
    """Generic dispatcher for simple agent integrations."""
    if name not in TOOL_REGISTRY:
        available = ", ".join(TOOL_REGISTRY.keys())
        raise KeyError(f"Unknown tool '{name}'. Available tools: {available}")
    return TOOL_REGISTRY[name]["callable"](**kwargs)


if __name__ == "__main__":
    # Tiny smoke test / demo
    x_demo = [30, 20, 60, 80, 40, 50, 60, 30, 70, 60]
    y_demo = [73, 50, 128, 170, 87, 108, 135, 69, 148, 132]
    print(simple_linear_regression(x_demo, y_demo, xh=40)["equation"])
    print(one_way_anova({"A": [9, 8, 11, 12, 10, 11], "B": [18, 19, 21, 20, 17], "C": [23, 27, 24, 24, 26, 25], "D": [28, 27, 29, 25]})["anova_table"])
