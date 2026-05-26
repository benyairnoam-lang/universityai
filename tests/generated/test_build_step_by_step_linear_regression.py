import unittest

from courses.regression.tools.generated.build_step_by_step_linear_regression import build_step_by_step_linear_regression


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_step_by_step_linear_regression("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
