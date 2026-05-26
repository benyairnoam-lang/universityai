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

    if p.get("code_reading", 0) > 0 or t.get("oop", 0) > 0:
        specs.append(ToolSpec("java_code_flow_explainer", "Build Java code flow explainer with classes methods and call trace"))
    if p.get("debugging", 0) > 0:
        specs.append(ToolSpec("bug_pattern_detector", "Build Java bug pattern detector for common mistakes and fixes"))
    if p.get("testing_task", 0) > 0 or t.get("testing", 0) > 0:
        specs.append(ToolSpec("unit_test_case_builder", "Build unit test case builder and expectation checker"))
    if p.get("refactor", 0) > 0 or t.get("solid", 0) > 0:
        specs.append(ToolSpec("solid_refactor_helper", "Build SOLID refactor helper with before and after recommendations"))

    if not specs:
        specs.append(ToolSpec("advanced_programming_exercise_helper", "Build generic advanced programming exercise helper"))
    return specs[:max_tools]


def to_dict(specs: list[ToolSpec]) -> list[dict[str, str]]:
    return [{"tool_name": s.tool_name, "prompt": s.prompt} for s in specs]
