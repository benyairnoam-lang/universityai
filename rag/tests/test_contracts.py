import json
from pathlib import Path
import unittest


class TestContracts(unittest.TestCase):
    def test_all_contracts_are_valid_json(self) -> None:
        contracts_dir = Path("rag/contracts")
        files = sorted(contracts_dir.glob("*.schema.json"))
        self.assertGreaterEqual(len(files), 5)
        for file_path in files:
            with file_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIn("$schema", data)
            self.assertIn("type", data)
            self.assertEqual(data["type"], "object")


if __name__ == "__main__":
    unittest.main()
