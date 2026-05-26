import unittest

from courses.regression.tools.generated.build_hypothesis_testing_planner_wit import build_hypothesis_testing_planner_wit


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_hypothesis_testing_planner_wit("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
