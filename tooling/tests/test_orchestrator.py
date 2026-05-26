import unittest
from courses.computational_models.tools.auto_pipeline.orchestrator import auto_generate_tools_from_docs


class TestOrchestrator(unittest.TestCase):
    def test_real_project_run(self) -> None:
        out = auto_generate_tools_from_docs("computational_models", "/Applications/noam/UniversityAI")
        self.assertIn("analysis", out)
        self.assertIn("generated", out)
        self.assertIn("tests", out)


if __name__ == "__main__":
    unittest.main()
