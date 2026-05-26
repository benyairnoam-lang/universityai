import unittest

from rag.tools.openclaw_course_tools import OpenClawCourseTools


class TestLrepIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self.rt = OpenClawCourseTools()

    def test_simple_linear_regression_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "simple_linear_regression",
            {
                "x": [30, 20, 60, 80, 40, 50, 60, 30, 70, 60],
                "y": [73, 50, 128, 170, 87, 108, 135, 69, 148, 132],
                "alpha": 0.05,
                "xh": 40,
            },
        )
        self.assertIn("model", out)
        self.assertEqual(out["model"], "simple_linear_regression")
        self.assertIn("coefficients", out)

    def test_multiple_linear_regression_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "multiple_linear_regression",
            {
                "X": [[200, 2400], [250, 2600], [180, 2200], [300, 3000], [210, 2500]],
                "y": [125, 140, 115, 160, 130],
                "alpha": 0.05,
                "xh": [[200, 2400]],
            },
        )
        self.assertIn("model", out)
        self.assertEqual(out["model"], "multiple_linear_regression")

    def test_correlation_test_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "correlation_test",
            {
                "x": [1, 2, 3, 4, 5],
                "y": [2, 4, 6, 8, 10],
                "alpha": 0.05,
            },
        )
        self.assertIn("test", out)
        self.assertEqual(out["test"], "correlation_test_rho_equals_zero")
        self.assertIn("decision", out)

    def test_one_way_anova_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "one_way_anova",
            {
                "groups": {
                    "A": [9, 8, 11, 12, 10, 11],
                    "B": [18, 19, 21, 20, 17, 18],
                    "C": [23, 27, 24, 24, 26, 25],
                },
                "alpha": 0.05,
            },
        )
        self.assertIn("test", out)
        self.assertEqual(out["test"], "one_way_anova_completely_randomized")
        self.assertIn("anova_table", out)

    def test_regression_assumption_checks_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "regression_assumption_checks",
            {
                "X": [[1, 5], [2, 6], [3, 7], [4, 9], [5, 10], [6, 12]],
                "y": [2, 3, 5, 7, 8, 10],
                "alpha": 0.05,
            },
        )
        self.assertIn("diagnostics", out)
        self.assertEqual(out["diagnostics"], "regression_assumption_checks")

    def test_lsd_posthoc_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "lsd_posthoc",
            {
                "groups": {
                    "A": [9, 8, 11, 12, 10, 11],
                    "B": [18, 19, 21, 20, 17, 18],
                    "C": [23, 27, 24, 24, 26, 25],
                },
                "alpha": 0.05,
            },
        )
        self.assertIn("method", out)
        self.assertIn("comparisons", out)

    def test_randomized_block_anova_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "randomized_block_anova",
            {
                "data": [
                    [8, 11, 13],
                    [7, 10, 14],
                    [9, 12, 15],
                    [8, 11, 14],
                ],
                "alpha": 0.05,
            },
        )
        self.assertIn("test", out)
        self.assertEqual(out["test"], "randomized_block_anova")
        self.assertIn("anova_table", out)

    def test_two_way_anova_fixed_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "two_way_anova_fixed",
            {
                "data": {
                    "A1": {"B1": [10, 11], "B2": [13, 14]},
                    "A2": {"B1": [12, 13], "B2": [15, 16]},
                },
                "alpha": 0.05,
            },
        )
        self.assertIn("test", out)
        self.assertEqual(out["test"], "two_way_anova_fixed_balanced")
        self.assertIn("interaction_decision", out)

    def test_generated_hypothesis_planner_tool(self) -> None:
        out = self.rt.run_domain_tool(
            "regression-lecturer",
            "build_hypothesis_testing_planner_wit",
            {
                "question": "Build a hypothesis testing plan for checking whether beta1 equals zero.",
                "context": "Use H0/H1, test statistic, p-value and decision flow.",
            },
        )
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
