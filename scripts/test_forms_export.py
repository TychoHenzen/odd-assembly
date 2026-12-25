"""Tests of the six forms against the recipes that the last server boot exported.

They run only when that boot left its export behind.
"""
import os
import unittest

from checks import exports, forms
from checks.factory import factory_demand
from checks.reach import Reach
from checks.references import quest_tasks, read_quests
from form_fixtures import GATES, ROOT


@unittest.skipUnless(os.path.exists(os.path.join(ROOT, exports.EXPORT_DIR, "recipes.json")),
                     "needs the export of a test server boot")
class FormExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exports = exports.load_exports(ROOT)
        cls.exports.load_recipes()
        cls.reach = Reach(cls.exports)
        cls.quests = list(quest_tasks(read_quests(os.path.join(ROOT, "config", "ftbquests"))))
        cls.keys = [key for _, _, key in cls.quests]

    def lost(self, form):
        return forms.lost_quest_items(self.reach, form, self.keys)

    def test_without_each_form_a_player_cannot_reach_its_part_or_what_the_part_makes(self):
        # E1: removing every recipe of the form leaves a quest item out of reach.
        for form, part, _, _, _, thing in GATES:
            self.assertIn(part, self.lost(form), form)
            self.assertFalse(self.reach.solver(forms.rules_without(self.reach, form)).reaches(thing), form)

    def test_each_form_takes_at_least_ten_crafts_in_the_mv_factory(self):
        # E1: the factory of the tier that the form gates takes at least 10 crafts of it.
        from prices import cheapest
        _, crafts = factory_demand(*cheapest(self.exports, self.reach))
        for form in forms.FORMS:
            self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS, form)

    def test_every_form_that_gated_the_mv_factory_before_still_gates_it(self):
        # Keeps: every form of crafting that a player needs for the MV factory today.
        for form in forms.GATES_TODAY:
            self.assertTrue(self.lost(form), form)
