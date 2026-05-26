"""Unified OpenClaw tools facade: shared RAG + course-specific tools."""

from __future__ import annotations

from typing import Any, Callable

from rag.tools.openclaw_rag_tools import OpenClawRagTools, AGENT_SCOPES, AuthorizationError
from courses.operating_systems.tools.operating_systems_tools import scheduling_simulator, gantt_chart_builder
from courses.computational_models.tools.computational_models_tools import (
    automata_table_builder,
    nfa_to_dfa_helper,
    regex_checker,
)
from courses.advanced_programming.tools.advanced_programming_tools import (
    code_explainer,
    code_checker,
    unit_test_helper,
)
from courses.regression.tools.regression_tools import (
    regression_calculator,
    anova_helper,
    hypothesis_test_helper,
)
from courses.regression.tools.lrep_stats_tools import (
    simple_linear_regression,
    multiple_linear_regression,
    correlation_test,
    one_way_anova,
    regression_assumption_checks,
    lsd_posthoc,
    randomized_block_anova,
    two_way_anova_fixed,
)
from courses.regression.tools.generated.build_hypothesis_testing_planner_wit import (
    build_hypothesis_testing_planner_wit,
)


COURSE_TOOLSET = {
    "operating_systems": {"scheduling_simulator", "gantt_chart_builder"},
    "computational_models": {"automata_table_builder", "nfa_to_dfa_helper", "regex_checker"},
    "advanced_programming": {"code_explainer", "code_checker", "unit_test_helper"},
    "regression": {
        "regression_calculator",
        "anova_helper",
        "hypothesis_test_helper",
        "simple_linear_regression",
        "multiple_linear_regression",
        "correlation_test",
        "one_way_anova",
        "regression_assumption_checks",
        "lsd_posthoc",
        "randomized_block_anova",
        "two_way_anova_fixed",
        "build_hypothesis_testing_planner_wit",
    },
}


class OpenClawCourseTools:
    def __init__(self) -> None:
        self.rag_tools = OpenClawRagTools()

    def ingest_course_pdf(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.rag_tools.ingest_course_pdf(agent_name, payload)

    def ask_course_rag(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.rag_tools.ask_course_rag(agent_name, payload)

    def upload_and_ingest_pdf(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.rag_tools.upload_and_ingest_pdf(agent_name, payload)

    def list_course_sources(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.rag_tools.list_course_sources(agent_name, payload)

    def delete_course_source(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.rag_tools.delete_course_source(agent_name, payload)

    def health_check_rag(self, agent_name: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.rag_tools.health_check_rag(agent_name, payload or {})

    @staticmethod
    def _safe_tool_call(tool_name: str, fn: Callable[[], dict[str, Any] | Any]) -> dict[str, Any]:
        try:
            out = fn()
            if isinstance(out, dict):
                return out
            return {"ok": True, "tool_name": tool_name, "result": out}
        except Exception as exc:  # noqa: BLE001
            return {
                "ok": False,
                "tool_name": tool_name,
                "error": str(exc),
                "error_type": type(exc).__name__,
            }

    def run_domain_tool(self, agent_name: str, tool_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        scope = AGENT_SCOPES.get(agent_name)
        if scope is None:
            raise AuthorizationError("unknown agent scope")
        allowed = COURSE_TOOLSET[scope.course_id]
        if tool_name not in allowed:
            raise AuthorizationError("tool is not allowed for this course")

        if tool_name == "scheduling_simulator":
            return self._safe_tool_call(tool_name, lambda: scheduling_simulator(payload["processes"], int(payload["quantum"])))
        if tool_name == "gantt_chart_builder":
            return self._safe_tool_call(tool_name, lambda: {"gantt": gantt_chart_builder(payload["timeline"])})
        if tool_name == "automata_table_builder":
            return self._safe_tool_call(tool_name, lambda: {"table": automata_table_builder(payload["states"], payload["alphabet"], payload["transitions"])})
        if tool_name == "nfa_to_dfa_helper":
            return self._safe_tool_call(tool_name, lambda: nfa_to_dfa_helper(payload["states"], payload["alphabet"], payload["transitions"], payload["start_state"]))
        if tool_name == "regex_checker":
            return self._safe_tool_call(tool_name, lambda: regex_checker(payload["pattern"], payload["samples"]))
        if tool_name == "code_explainer":
            return self._safe_tool_call(tool_name, lambda: code_explainer(payload["code"]))
        if tool_name == "code_checker":
            return self._safe_tool_call(tool_name, lambda: code_checker(payload["code"]))
        if tool_name == "unit_test_helper":
            return self._safe_tool_call(tool_name, lambda: unit_test_helper(payload["expected"], payload["actual"]))
        if tool_name == "regression_calculator":
            return self._safe_tool_call(tool_name, lambda: regression_calculator(payload["x"], payload["y"]))
        if tool_name == "anova_helper":
            return self._safe_tool_call(tool_name, lambda: anova_helper(payload["groups"]))
        if tool_name == "hypothesis_test_helper":
            return self._safe_tool_call(
                tool_name,
                lambda: hypothesis_test_helper(
                    float(payload["sample_mean"]),
                    float(payload["mu0"]),
                    float(payload["sample_std"]),
                    int(payload["n"]),
                ),
            )

        if tool_name == "simple_linear_regression":
            return self._safe_tool_call(
                tool_name,
                lambda: simple_linear_regression(
                    payload["x"],
                    payload["y"],
                    float(payload.get("alpha", 0.05)),
                    payload.get("xh"),
                ),
            )
        if tool_name == "multiple_linear_regression":
            return self._safe_tool_call(
                tool_name,
                lambda: multiple_linear_regression(
                    payload["X"],
                    payload["y"],
                    float(payload.get("alpha", 0.05)),
                    payload.get("xh"),
                ),
            )
        if tool_name == "correlation_test":
            return self._safe_tool_call(
                tool_name,
                lambda: correlation_test(
                    payload["x"],
                    payload["y"],
                    float(payload.get("alpha", 0.05)),
                ),
            )
        if tool_name == "one_way_anova":
            return self._safe_tool_call(
                tool_name,
                lambda: one_way_anova(
                    payload["groups"],
                    float(payload.get("alpha", 0.05)),
                ),
            )
        if tool_name == "regression_assumption_checks":
            return self._safe_tool_call(
                tool_name,
                lambda: regression_assumption_checks(
                    payload["X"],
                    payload["y"],
                    float(payload.get("alpha", 0.05)),
                    bool(payload.get("add_intercept", True)),
                ),
            )
        if tool_name == "lsd_posthoc":
            return self._safe_tool_call(
                tool_name,
                lambda: lsd_posthoc(
                    payload["groups"],
                    float(payload.get("alpha", 0.05)),
                    payload.get("ms_error"),
                    payload.get("df_error"),
                ),
            )
        if tool_name == "randomized_block_anova":
            return self._safe_tool_call(
                tool_name,
                lambda: randomized_block_anova(
                    payload["data"],
                    float(payload.get("alpha", 0.05)),
                    payload.get("block_names"),
                    payload.get("treatment_names"),
                ),
            )
        if tool_name == "two_way_anova_fixed":
            return self._safe_tool_call(
                tool_name,
                lambda: two_way_anova_fixed(
                    payload["data"],
                    float(payload.get("alpha", 0.05)),
                ),
            )
        if tool_name == "build_hypothesis_testing_planner_wit":
            return self._safe_tool_call(
                tool_name,
                lambda: build_hypothesis_testing_planner_wit(
                    payload["question"],
                    payload["context"],
                ),
            )

        raise ValueError("unknown tool")
