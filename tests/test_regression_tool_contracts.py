import json
import unittest
from pathlib import Path

from rag.tools.openclaw_course_tools import COURSE_TOOLSET


class TestRegressionToolContracts(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("/Applications/noam/UniversityAI")
        self.registry_path = self.root / "courses/regression/tools/tools_registry.json"

    def test_registry_exists_and_is_valid_json(self) -> None:
        self.assertTrue(self.registry_path.exists())
        data = json.loads(self.registry_path.read_text(encoding="utf-8"))
        self.assertEqual(data["course_id"], "regression")
        self.assertIn("tools", data)
        self.assertGreaterEqual(len(data["tools"]), 7)

    def test_all_runtime_tools_documented(self) -> None:
        data = json.loads(self.registry_path.read_text(encoding="utf-8"))
        documented = {t["name"] for t in data["tools"] if t.get("status") == "active"}
        runtime = set(COURSE_TOOLSET["regression"])
        self.assertEqual(documented, runtime)

    def test_each_tool_has_contract_files_and_required_fields(self) -> None:
        data = json.loads(self.registry_path.read_text(encoding="utf-8"))
        for tool in data["tools"]:
            for key in ["name", "purpose", "when_to_use", "when_not_to_use", "input_schema", "output_schema"]:
                self.assertIn(key, tool)
                self.assertTrue(str(tool[key]).strip())

            input_schema_path = self.root / tool["input_schema"]
            output_schema_path = self.root / tool["output_schema"]
            self.assertTrue(input_schema_path.exists(), msg=f"Missing input schema for {tool['name']}")
            self.assertTrue(output_schema_path.exists(), msg=f"Missing output schema for {tool['name']}")

            input_schema = json.loads(input_schema_path.read_text(encoding="utf-8"))
            output_schema = json.loads(output_schema_path.read_text(encoding="utf-8"))
            self.assertEqual(input_schema.get("type"), "object")
            self.assertEqual(output_schema.get("type"), "object")
            self.assertIn("$schema", input_schema)
            self.assertIn("$schema", output_schema)


if __name__ == "__main__":
    unittest.main()
