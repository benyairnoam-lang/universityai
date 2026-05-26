import unittest

from courses.operating_systems.tools.operating_systems_tools import scheduling_simulator, gantt_chart_builder
from courses.computational_models.tools.computational_models_tools import automata_table_builder, nfa_to_dfa_helper, regex_checker
from courses.advanced_programming.tools.advanced_programming_tools import code_explainer, code_checker, unit_test_helper
from courses.regression.tools.regression_tools import regression_calculator, anova_helper, hypothesis_test_helper


class TestCourseTools(unittest.TestCase):
    def test_operating_systems(self) -> None:
        sim = scheduling_simulator(
            [
                {"pid": "P1", "arrival": 0, "burst": 5},
                {"pid": "P2", "arrival": 1, "burst": 3},
            ],
            quantum=2,
        )
        self.assertGreater(len(sim["timeline"]), 0)
        gantt = gantt_chart_builder(sim["timeline"])
        self.assertIn("P1", gantt)

    def test_computational_models(self) -> None:
        table = automata_table_builder(["q0", "q1"], ["0", "1"], {"q0": {"0": "q1"}})
        self.assertEqual(table[0]["0"], "q1")
        dfa = nfa_to_dfa_helper(["q0", "q1"], ["a"], {"q0": {"a": ["q0", "q1"]}}, "q0")
        self.assertIn("transitions", dfa)
        chk = regex_checker(r"a+b", ["ab", "aaab", "b"])
        self.assertTrue(chk["results"][0]["matches"])

    def test_advanced_programming(self) -> None:
        code = "public class A { public static void main(String[] args) {} }"
        ex = code_explainer(code)
        self.assertIn("A", ex["classes"])
        ck = code_checker(code)
        self.assertIn("issues", ck)
        ut = unit_test_helper("x", "x")
        self.assertTrue(ut["passed"])

    def test_regression(self) -> None:
        reg = regression_calculator([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(reg["b1"], 2.0, places=6)
        an = anova_helper([[1, 2, 3], [2, 3, 4]])
        self.assertIn("F", an)
        ht = hypothesis_test_helper(10.0, 9.0, 2.0, 25)
        self.assertIn("t_stat", ht)


if __name__ == "__main__":
    unittest.main()
