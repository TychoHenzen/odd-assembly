"""Tests of how a form of crafting is taken out of the pack and what that costs a player."""
import contextlib
import io
import unittest
from unittest import mock

import check_pack
from checks import forms
from checks.rules import Rule, need
from form_fixtures import GATES, FakeReach


class FormMechanismTest(unittest.TestCase):
    def test_taking_out_a_form_removes_exactly_its_recipes(self):
        reach = FakeReach()
        left = forms.rules_without(reach, "hammer")
        self.assertEqual([rule.name for rule in left], ["t:anvil/sheet", "t:pump", "t:plain"])
        self.assertEqual(len(forms.rules_without(reach, "falling anvil")), 3)

    def test_a_player_without_the_form_loses_what_only_it_makes(self):
        lost = forms.lost_quest_items(FakeReach(), "hammer", ["t:wool", "t:pump", "t:window", "t:sheet"])
        self.assertEqual(lost, ["t:wool", "t:pump"])

    def test_a_form_that_gates_nothing_loses_nothing(self):
        reach = FakeReach()
        reach.rules.append(Rule("t:bypass", [need("t:glass")], [("t:wool", 1)]))
        reach.kinds["t:bypass"] = "minecraft:crafting_shaped"
        self.assertEqual(forms.lost_quest_items(reach, "hammer", ["t:wool", "t:pump"]), [])

    def test_the_crafts_of_a_form_add_up_over_its_recipes_only(self):
        crafts = {"t:hammer/wool": 12.5, "t:pump": 30, "t:anvil/sheet": 11}
        self.assertEqual(forms.crafts_of(FakeReach(), "hammer", crafts), 12.5)
        self.assertEqual(forms.crafts_of(FakeReach(), "falling anvil", crafts), 11)

    def test_every_form_has_recipe_types_and_none_repeats_another(self):
        seen = set()
        for kinds in {**forms.FORMS, **forms.GATES_TODAY}.values():
            self.assertTrue(kinds)
            self.assertFalse(seen & kinds)
            seen |= kinds
        self.assertEqual(set(forms.FORMS), {gate[0] for gate in GATES})

    def test_the_report_lists_every_quest_item_that_the_form_takes_with_it(self):
        # quest_tasks yields once, so a report that reads it twice lists nothing the second time.
        quests = iter([("mv", "Wool", "t:wool"), ("mv", "Window", "t:window"), ("mv", "Pump", "t:pump")])
        out = io.StringIO()
        with mock.patch.object(check_pack, "quest_tasks", return_value=quests), \
                mock.patch.object(check_pack, "read_quests"), contextlib.redirect_stdout(out):
            status = check_pack.form_report(FakeReach(), "hammer")
        lines = ["Without hammer, a player loses 2 quest items:", "  mv / Wool: t:wool", "  mv / Pump: t:pump"]
        self.assertEqual((status, out.getvalue().splitlines()), (0, lines))
