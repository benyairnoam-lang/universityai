from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ToolSpec:
    tool_name: str
    prompt: str


def generate_specs(analysis: dict[str, Any], max_tools: int = 4) -> list[ToolSpec]:
    topics = analysis.get("topics", {})
    patterns = analysis.get("exercise_patterns", {})
    specs: list[ToolSpec] = []

    if topics.get("pumping_lemma", 0) > 0 or patterns.get("prove_non_regular", 0) > 0:
        specs.append(ToolSpec("pumping_lemma_planner", "Build pumping lemma proof planner for non-regular language exercises"))

    if topics.get("nfa", 0) > 0 or patterns.get("convert_nfa_to_dfa", 0) > 0:
        specs.append(ToolSpec("nfa_to_dfa_step_builder", "Build NFA to DFA step-by-step subset construction helper"))

    if topics.get("dfa", 0) > 0 or patterns.get("build_transition_table", 0) > 0:
        specs.append(ToolSpec("automata_transition_table_helper", "Build automata transition table helper"))

    if topics.get("cfg", 0) > 0 or patterns.get("cfg_derivation", 0) > 0:
        specs.append(ToolSpec("cfg_derivation_checker", "Build CFG derivation checker and parse-trace helper"))

    if not specs:
        specs.append(ToolSpec("formal_language_exercise_helper", "Build generic formal language exercise helper"))

    return specs[:max_tools]


def to_dict(specs: list[ToolSpec]) -> list[dict[str, str]]:
    return [{"tool_name": s.tool_name, "prompt": s.prompt} for s in specs]
