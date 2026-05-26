import unittest

from courses.computational_models.tools.generated.build_cfg_derivation_checker_and_par import build_cfg_derivation_checker_and_par


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_cfg_derivation_checker_and_par("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
