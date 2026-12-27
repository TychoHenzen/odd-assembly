# ruff: noqa: F401,F811
from test_checks_shared import ENDLESS, Rule, Slot, Solver, need, unittest


class SolverTestPart1(unittest.TestCase):
    def test_finite_supply_limits_what_it_can_make(self):
        rules = [
            Rule("wall", [Slot(("rock",), 4, True)], [("wall", 1)]),
            Rule("tower", [Slot(("wall",), 3, True)], [("tower", 1)]),
        ]
        solver = Solver(rules, {"rock": 10})
        self.assertEqual(solver.supply["wall"], 2)
        self.assertFalse(solver.reaches("tower"))
        self.assertTrue(Solver(rules, {"rock": 12}).reaches("tower"))

    def test_a_loop_that_makes_more_than_it_uses_is_endless(self):
        solver = Solver([Rule("farm", [Slot(("seed",), 1, True)], [("seed", 2)])], {"seed": 1})
        self.assertEqual(solver.supply["seed"], ENDLESS)

    def test_a_tool_is_not_used_up(self):
        rules = [Rule("crush", [need("hammer"), Slot(("rock",), 1, True)], [("gravel", 1)])]
        self.assertEqual(Solver(rules, {"hammer": 1, "rock": ENDLESS}).supply["gravel"], ENDLESS)

    def test_banning_a_gate_takes_away_what_is_behind_it(self):
        rules = [Rule("open", [need("gate", "bypass")], [("prize", 1)])]
        self.assertFalse(Solver(rules, {"gate": 1}, banned=["gate"]).reaches("prize"))
        self.assertTrue(Solver(rules, {"gate": 1, "bypass": 1}, banned=["gate"]).reaches("prize"))

    def test_missing_ingredient_is_not_the_thing_itself_in_another_shape(self):
        rules = [
            Rule("pack", [Slot(("nugget",), 9, True)], [("ingot", 1)]),
            Rule("split", [Slot(("ingot",), 1, True)], [("nugget", 9)]),
            Rule("smelt", [Slot(("ore",), 1, True)], [("ingot", 1)]),
        ]
        self.assertEqual(Solver(rules, {}).missing_for("ingot"), (["ore"], ["ore"]))
