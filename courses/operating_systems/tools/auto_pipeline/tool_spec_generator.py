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

    if t.get("scheduling", 0) > 0 or p.get("round_robin", 0) > 0:
        specs.append(ToolSpec("round_robin_solver", "Build round robin scheduling solver with timeline and waiting-time metrics"))
    if p.get("scheduling_metrics", 0) > 0:
        specs.append(ToolSpec("scheduling_metrics_calculator", "Build scheduling metrics calculator for waiting and turnaround time"))
    if t.get("deadlocks", 0) > 0 or p.get("deadlock_detection", 0) > 0:
        specs.append(ToolSpec("deadlock_analysis_helper", "Build deadlock detection and safe-state analysis helper"))
    if t.get("synchronization", 0) > 0 or p.get("sync_problem", 0) > 0:
        specs.append(ToolSpec("sync_solution_planner", "Build semaphore and mutex solution planner for synchronization exercises"))

    if not specs:
        specs.append(ToolSpec("os_exercise_helper", "Build generic operating systems exercise helper"))
    return specs[:max_tools]


def to_dict(specs: list[ToolSpec]) -> list[dict[str, str]]:
    return [{"tool_name": s.tool_name, "prompt": s.prompt} for s in specs]
