"""Domain tools for Regression course."""

from __future__ import annotations

from math import sqrt


def regression_calculator(x: list[float], y: list[float]) -> dict:
    if len(x) != len(y) or len(x) < 2:
        raise ValueError("x and y must have same length >= 2")
    n = len(x)
    x_mean = sum(x) / n
    y_mean = sum(y) / n
    sxx = sum((xi - x_mean) ** 2 for xi in x)
    if sxx == 0:
        raise ValueError("all x values are identical; cannot fit linear regression slope")

    sxy = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
    b1 = sxy / sxx
    b0 = y_mean - b1 * x_mean
    yhat = [b0 + b1 * xi for xi in x]
    sse = sum((yi - yh) ** 2 for yi, yh in zip(y, yhat))
    ssr = sum((yh - y_mean) ** 2 for yh in yhat)
    sst = sum((yi - y_mean) ** 2 for yi in y)
    r2 = ssr / sst if sst else 0.0
    return {"b0": b0, "b1": b1, "SSE": sse, "SSR": ssr, "SST": sst, "R2": r2}


def anova_helper(groups: list[list[float]]) -> dict:
    if len(groups) < 2:
        raise ValueError("need at least two groups")
    if any(len(g) == 0 for g in groups):
        raise ValueError("all groups must contain at least one value")

    all_values = [v for g in groups for v in g]
    grand = sum(all_values) / len(all_values)
    ss_between = 0.0
    ss_within = 0.0
    for g in groups:
        gm = sum(g) / len(g)
        ss_between += len(g) * (gm - grand) ** 2
        ss_within += sum((v - gm) ** 2 for v in g)
    df_between = len(groups) - 1
    df_within = len(all_values) - len(groups)
    if df_within <= 0:
        raise ValueError("insufficient degrees of freedom within groups")

    ms_between = ss_between / df_between
    ms_within = ss_within / df_within
    f_stat = ms_between / ms_within if ms_within else float("inf")
    return {
        "SS_between": ss_between,
        "SS_within": ss_within,
        "df_between": df_between,
        "df_within": df_within,
        "MS_between": ms_between,
        "MS_within": ms_within,
        "F": f_stat,
    }


def hypothesis_test_helper(sample_mean: float, mu0: float, sample_std: float, n: int) -> dict:
    if n <= 1 or sample_std <= 0:
        raise ValueError("invalid sample parameters")
    se = sample_std / sqrt(n)
    t_stat = (sample_mean - mu0) / se
    return {
        "given": {"sample_mean": sample_mean, "mu0": mu0, "sample_std": sample_std, "n": n},
        "formula": "t = (x_bar - mu0) / (s / sqrt(n))",
        "t_stat": t_stat,
        "conclusion": "Compare |t| with critical value from t-table based on alpha and df=n-1.",
    }
