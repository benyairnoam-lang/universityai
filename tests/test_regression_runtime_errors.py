import unittest

from rag.tools.openclaw_course_tools import OpenClawCourseTools


class TestRegressionRuntimeErrors(unittest.TestCase):
    def test_regression_calculator_invalid_input_returns_structured_error(self) -> None:
        rt = OpenClawCourseTools()
        out = rt.run_domain_tool(
            "regression-lecturer",
            "regression_calculator",
            {
                "x": [1, 1, 1],
                "y": [2, 3, 4],
            },
        )
        self.assertFalse(out.get("ok", True))
        self.assertEqual(out.get("tool_name"), "regression_calculator")
        self.assertIn("error", out)

    def test_anova_invalid_input_returns_structured_error(self) -> None:
        rt = OpenClawCourseTools()
        out = rt.run_domain_tool(
            "regression-lecturer",
            "anova_helper",
            {
                "groups": [[1], [2]],
            },
        )
        self.assertFalse(out.get("ok", True))
        self.assertEqual(out.get("tool_name"), "anova_helper")


if __name__ == "__main__":
    unittest.main()
