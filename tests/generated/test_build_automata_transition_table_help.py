import unittest

from courses.computational_models.tools.generated.build_automata_transition_table_help import build_automata_transition_table_help


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_automata_transition_table_help("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
