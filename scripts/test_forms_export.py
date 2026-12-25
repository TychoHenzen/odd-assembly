"""Tests of the parts of the six forms against the recipes that the last server boot exported.

They run only when that boot left its export behind. That each form gates a quest item and that the
factory takes 10 crafts of it, and that every older form still gates, is check_pack.py's job
(checks/forms.py form_problems), which CI runs against a fresh boot.
"""
import os
import unittest

from checks import exports, forms
from checks.reach import Reach
from checks.references import quest_tasks, read_quests
from form_fixtures import GATES, GATED_INSTEAD, ROOT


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
            self.assertIn(GATED_INSTEAD.get(form, part), self.lost(form), form)
            self.assertFalse(self.reach.solver(forms.rules_without(self.reach, form)).reaches(thing), form)
