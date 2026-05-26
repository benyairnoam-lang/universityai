import unittest

from courses.operating_systems.tools.generated.build_generic_operating_systems_exer import build_generic_operating_systems_exer


class TestGeneratedTool(unittest.TestCase):
    def test_smoke(self) -> None:
        out = build_generic_operating_systems_exer("sample question", "sample context")
        self.assertIn("result", out)
        self.assertIn("steps", out)


if __name__ == "__main__":
    unittest.main()
