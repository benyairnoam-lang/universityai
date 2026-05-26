import unittest

from courses.operating_systems.tools.auto_pipeline.tool_spec_generator import generate_specs as os_generate
from courses.advanced_programming.tools.auto_pipeline.tool_spec_generator import generate_specs as ap_generate
from courses.regression.tools.auto_pipeline.tool_spec_generator import generate_specs as rg_generate


class TestOtherCourseAutoPipelines(unittest.TestCase):
    def test_os_specs(self) -> None:
        specs = os_generate({"topics": {"scheduling": 2}, "exercise_patterns": {"round_robin": 1}})
        self.assertGreaterEqual(len(specs), 1)

    def test_ap_specs(self) -> None:
        specs = ap_generate({"topics": {"testing": 3}, "exercise_patterns": {"debugging": 2}})
        self.assertGreaterEqual(len(specs), 1)

    def test_rg_specs(self) -> None:
        specs = rg_generate({"topics": {"anova": 4}, "exercise_patterns": {"hypothesis_test": 1}})
        self.assertGreaterEqual(len(specs), 1)


if __name__ == "__main__":
    unittest.main()
