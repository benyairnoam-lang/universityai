import unittest

from courses.computational_models.tools.generated.build_pumping_lemma_proof_planner_fo import build_pumping_lemma_proof_planner_fo


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_pumping_lemma_proof_planner_fo("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
