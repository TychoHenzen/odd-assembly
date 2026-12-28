"""Tests of how a form of crafting is taken out of the pack and what that costs a player."""
import contextlib
import io
import unittest
from unittest import mock

import check_pack
from checks import forms
from checks.rules import Rule, Slot, need
from form_fixtures import GATES, MACHINE_GATES, STATION_GATES, FakeReach


class FormMechanismTest(unittest.TestCase):
    def test_taking_out_a_form_removes_exactly_its_recipes(self):
        reach = FakeReach()
        left = forms.rules_without(reach, "hammer")
        self.assertEqual([rule.name for rule in left], ["t:anvil/sheet", "t:pump", "t:plain"])
        self.assertEqual(len(forms.rules_without(reach, "falling anvil")), 3)

    def test_a_player_without_the_form_loses_what_only_it_makes(self):
        lost = forms.lost_quest_items(FakeReach(), "hammer", ["t:wool", "t:pump", "t:window", "t:sheet"])
        self.assertEqual(lost, ["t:wool", "t:pump"])
        self.assertEqual(forms.lost_quest_items(FakeReach(), "hammer", ["t:never_reached"]), [])

    def test_a_form_that_gates_nothing_loses_nothing(self):
        reach = FakeReach()
        reach.rules.append(Rule("t:bypass", [need("t:glass")], [("t:wool", 1)]))
        reach.kinds["t:bypass"] = "minecraft:crafting_shaped"
        self.assertEqual(forms.lost_quest_items(reach, "hammer", ["t:wool", "t:pump"]), [])

    def test_the_crafts_of_a_form_add_up_over_its_recipes_only(self):
        crafts = {"t:hammer/wool": 12.5, "t:pump": 30, "t:anvil/sheet": 11}
        self.assertEqual(forms.crafts_of(FakeReach(), "hammer", crafts), 12.5)
        self.assertEqual(forms.crafts_of(FakeReach(), "falling anvil", crafts), 11)

    def test_a_form_that_only_gives_chances_counts_what_the_factory_uses_up_of_it(self):
        reach = FakeReach()
        reach.kinds["t:hammer/wool"] = "botania:marimorphosis"
        reach.rules.append(Rule("t:hull", [Slot(("t:wool",), 1, True)], [("t:hull", 1)]))
        self.assertEqual(forms.crafts_of(reach, "botania marimorphosis", {"t:hull": 66, "t:pump": 30}), 66)

    def test_every_form_has_recipe_types_and_none_repeats_another(self):
        seen = set()
        for kinds in {**forms.FORMS, **forms.GATES_TODAY}.values():
            self.assertTrue(kinds)
            self.assertFalse(seen & kinds)
            seen |= kinds
        self.assertEqual(set(forms.FORMS), {gate[0] for gate in GATES + MACHINE_GATES + STATION_GATES})

    def test_the_report_lists_every_quest_item_that_the_form_takes_with_it(self):
        # quest_tasks yields once, so a report that reads it twice lists nothing the second time.
        quests = iter([("mv", "Wool", "t:wool"), ("mv", "Window", "t:window"), ("mv", "Pump", "t:pump")])
        out = io.StringIO()
        with mock.patch.object(check_pack, "quest_tasks", return_value=quests), \
                mock.patch.object(check_pack, "read_quests"), contextlib.redirect_stdout(out):
            status = check_pack.form_report(FakeReach(), "hammer")
        lines = ["Without hammer, a player loses 2 quest items:", "  mv / Wool: t:wool", "  mv / Pump: t:pump"]
        self.assertEqual((status, out.getvalue().splitlines()), (0, lines))

    def problems_of(self, reach, form):
        keys, crafts = ["t:wool", "t:pump", "t:window", "t:sheet"], {"t:hammer/wool": 12, "t:anvil/sheet": 9}
        return [text for text in forms.form_problems(reach, crafts, keys) if form in text]

    def test_a_form_that_the_factory_takes_too_few_crafts_of_is_a_problem_of_the_pack(self):
        self.assertEqual(self.problems_of(FakeReach(), "falling anvil"),
                         ["the MV factory takes 9 crafts of the form falling anvil, and a gate needs 10"])
        self.assertEqual(self.problems_of(FakeReach(), "hammer"), [])

    def test_a_machine_gate_uses_its_own_recipe_types_and_factory_count(self):
        reach = FakeReach()
        reach.kinds["t:hammer/wool"] = "gtceu:forge_hammer"
        with mock.patch.dict(forms.GREGTECH_MACHINES,
                             {"steam forge hammer": {"gtceu:forge_hammer"}}, clear=True):
            self.assertEqual(list(forms.machine_gate_problems(
                reach, {"t:hammer/wool": 12}, ["t:wool", "t:pump"])), [])

    def test_a_form_with_a_way_around_it_is_a_problem_of_the_pack(self):
        reach = FakeReach()
        reach.rules.append(Rule("t:bypass", [need("t:glass")], [("t:wool", 1)]))
        reach.kinds["t:bypass"] = "minecraft:crafting_shaped"
        self.assertEqual(self.problems_of(reach, "hammer"),
                         ["the form hammer gates no quest item, because a player reaches them all without its recipes"])

    def test_an_existing_form_that_only_gates_an_unrelated_quest_item_is_a_problem(self):
        reach = FakeReach()
        reach.rules.append(Rule("t:pool/unrelated", [need("t:glass")], [("t:unrelated", 1)]))
        reach.kinds["t:pool/unrelated"] = "lychee:item_inside"
        with mock.patch.object(forms, "FACTORY_ITEMS", {"t:window"}):
            problems = list(forms.form_problems(reach, {}, ["t:unrelated"]))
        self.assertIn(
            "the form pools gates no MV factory item, because a player reaches them all without its recipes",
            problems,
        )

    def test_the_check_of_the_pack_reports_the_problems_of_its_forms(self):
        gates = {"smoker": ["a:machine"]}
        with mock.patch.object(check_pack.prices, "cheapest", return_value=()), \
                mock.patch.object(check_pack, "factory_demand", return_value=(None, {"x": 1})), \
                mock.patch.object(check_pack, "station_gates", return_value=gates), \
                mock.patch.object(check_pack, "station_problems", return_value=["a station"]) as stations, \
                mock.patch.object(check_pack, "form_problems", return_value=iter(["a form"])) as problems, \
                mock.patch.object(check_pack, "machine_gate_problems", return_value=iter(["a machine gate"])) as machine, \
                mock.patch.object(check_pack, "casing_line_problems",
                                  return_value=iter(["a casing line"])) as casings:
            found = check_pack.station_findings(mock.Mock(), FakeReach(), {"k"})
        self.assertEqual(found, (gates, ["a station", "a form", "a machine gate", "a casing line"]))
        self.assertEqual(stations.call_args.args[2], {"x": 1})
        self.assertEqual(problems.call_args.args[1:], ({"x": 1}, {"k"}))
        self.assertEqual(machine.call_args.args[1:], ({"x": 1}, {"k"}))
        self.assertEqual(casings.call_args.args[1:], ({"x": 1}, {*check_pack.MACHINES, *check_pack.REST}))
