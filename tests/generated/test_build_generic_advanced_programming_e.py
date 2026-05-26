import unittest

from courses.advanced_programming.tools.generated.build_generic_advanced_programming_e import build_generic_advanced_programming_e


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_generic_advanced_programming_e("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
