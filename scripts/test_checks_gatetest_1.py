# ruff: noqa: F401,F811
from test_checks_shared import ENDLESS, Solver, coil, coil_rules, gate, gates, rule, solve_coil, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart1(GateTestFixture, unittest.TestCase):
    def test_finds_the_recipe_that_goes_around_a_gate(self):
        rules = [
            rule("part", ["a:dirt"], "odd:part"),
            rule("good", ["odd:part"], "a:machine"),
            rule("bypass", ["a:dirt"], "a:machine"),
            rule("idle", ["a:dirt"], "odd:idle"),
        ]
        report = gates.gate_report(rules, Solver(rules, {"a:dirt": ENDLESS}), ["odd:part", "odd:idle"])
        found = {gate: (len(makers), len(users), around) for gate, makers, users, around in report}
        self.assertEqual(found, {"odd:part": (1, 1, [("a:machine", "bypass")]), "odd:idle": (1, 0, [])})

    def test_the_coil_check_accepts_a_rod_that_only_a_strike_or_an_hv_polarizer_makes(self):
        self.assertEqual(coil.coil_problems(coil_rules(), solve_coil), [])

    def test_the_coil_check_names_every_other_way_to_make_the_rod(self):
        for cheat, wants in (("lv", ["@run:gtceu:polarizer:1", "a:rod"]), ("plate", ["a:plate"])):
            with self.subTest(cheat):
                found = coil.coil_problems(coil_rules() + [rule(f"odd:{cheat}", wants, coil.ROD)], solve_coil)
                self.assertIn(f"odd:{cheat} makes {coil.ROD}, but only a strike or an HV polarizer may", found)

    def test_the_coil_check_rejects_a_polarizer_that_an_lv_machine_can_run(self):
        # That polarizer is a way around the storm.
        rules = [entry for entry in coil_rules() if entry.name != coil.POLARIZER]
        rules.append(rule(coil.POLARIZER, ["@run:gtceu:polarizer:1", "a:rod"], coil.ROD))
        found = coil.coil_problems(rules, solve_coil)
        self.assertIn(f"{coil.POLARIZER} must need an HV polarizer or a bigger one", found)

    def test_the_coil_check_fails_when_no_strike_recipe_is_left(self):
        # Nobody can build the first coil.
        rules = [entry for entry in coil_rules() if entry.name != coil.STRIKE]
        self.assertEqual(coil.coil_problems(rules, solve_coil), [f"a player cannot reach {coil.COIL}"])
