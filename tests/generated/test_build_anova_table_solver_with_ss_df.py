import unittest

from courses.regression.tools.generated.build_anova_table_solver_with_ss_df import build_anova_table_solver_with_ss_df


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_anova_table_solver_with_ss_df("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
