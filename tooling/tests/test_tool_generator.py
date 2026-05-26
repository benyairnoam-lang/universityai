import tempfile
import unittest
from pathlib import Path

from tooling.tool_generator import generate_tool


class TestToolGenerator(unittest.TestCase):
    def test_generate_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "courses/operating_systems/tools").mkdir(parents=True, exist_ok=True)
            (root / "tests").mkdir(parents=True, exist_ok=True)

            out = generate_tool(
                course_id="operating_systems",
                prompt="Build waiting time helper",
                project_root=root,
            )
            self.assertTrue(Path(out["tool_file"]).exists())
            self.assertTrue(Path(out["schema_file"]).exists())
            self.assertTrue(Path(out["test_file"]).exists())


if __name__ == "__main__":
    unittest.main()
