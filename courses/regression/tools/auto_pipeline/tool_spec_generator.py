from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ToolSpec:
    tool_name: str
    prompt: str


def generate_specs(analysis: dict[str, Any], max_tools: int = 4) -> list[ToolSpec]:
    t = analysis.get("topics", {})
    p = analysis.get("exercise_patterns", {})
    specs: list[ToolSpec] = []

    if t.get("linear_regression", 0) > 0 or p.get("compute_regression", 0) > 0:
        specs.append(ToolSpec("regression_step_solver", "Build step-by-step linear regression solver with formulas and substitutions"))
    if t.get("anova", 0) > 0 or p.get("anova_table", 0) > 0:
        specs.append(ToolSpec("anova_table_solver", "Build ANOVA table solver with SS DF MS and F calculations"))
    if t.get("t_test", 0) > 0 or p.get("hypothesis_test", 0) > 0:
        specs.append(ToolSpec("hypothesis_test_planner", "Build hypothesis testing planner with null alternative and test statistic steps"))
    if p.get("interpretation", 0) > 0 or t.get("r_squared", 0) > 0:
        specs.append(ToolSpec("stats_interpretation_helper", "Build statistical interpretation helper for p-value R-squared and confidence intervals"))

    if not specs:
        specs.append(ToolSpec("regression_exercise_helper", "Build generic regression exercise helper"))
    return specs[:max_tools]


def to_dict(specs: list[ToolSpec]) -> list[dict[str, str]]:
    return [{"tool_name": s.tool_name, "prompt": s.prompt} for s in specs]
