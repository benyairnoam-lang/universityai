import unittest

from courses.computational_models.tools.generated.build_nfa_to_dfa_step_by_step_subset import build_nfa_to_dfa_step_by_step_subset


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_nfa_to_dfa_step_by_step_subset("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
