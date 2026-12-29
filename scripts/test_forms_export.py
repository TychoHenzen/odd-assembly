"""Tests of the parts of the forms against the recipes that the last server boot exported.

They run only when that boot left its export behind. That each form gates a quest item and that the
factory takes 10 crafts of it, and that every older form still gates, is check_pack.py's job
(checks/forms.py form_problems), which CI runs against a fresh boot.
"""
import os
import unittest

import prices
from checks import casing_line, exports, factory, forms
from checks.factory import factory_demand
from checks.reach import Reach
from checks.references import quest_tasks, read_quests
from form_fixtures import GATES, GATED_INSTEAD, MACHINE_GATES, ROOT, STATION_GATES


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

    def test_the_coil_still_charges_certus(self):
        recipe = "createaddition:compat/ae2/charged_certus_quartz"
        self.assertIn(recipe, {entry["id"] for entry in self.exports.recipes})
        self.assertNotIn(recipe, self.exports.removed_recipe_ids)

    def test_without_each_form_a_player_cannot_reach_its_part_or_what_the_part_makes(self):
        # E1: removing every recipe of the form leaves a quest item out of reach.
        for form, part, _, _, _, thing in GATES:
            self.assertIn(GATED_INSTEAD.get(form, part), self.lost(form), form)
            self.assertFalse(self.reach.solver(forms.rules_without(self.reach, form)).reaches(thing), form)

    def test_the_mv_factory_needs_ten_crafts_of_each_create_form(self):
        crafts = factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        forms_to_check = (
            "crushing wheels and millstone",
            "mechanical press and basin compacting",
            "mechanical mixer",
        )
        for form in forms_to_check:
            self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS, form)
            without_form = self.reach.solver(forms.rules_without(self.reach, form))
            self.assertFalse(without_form.reaches("gtceu:mv_robot_arm"), form)

    def test_the_mv_factory_uses_each_gregtech_gate_machine_at_least_ten_times(self):
        crafts = factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form in ("packer", "canner", "fluid heater"):
            with self.subTest(form):
                self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS)

    def test_without_each_casing_line_mechanic_a_player_loses_both_casings_and_the_mv_factory(self):
        crafts = factory.factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        factory_items = {*factory.MACHINES, *factory.REST}
        for mechanic, kinds in casing_line.MECHANICS.items():
            without = self.reach.solver(forms.rules_without_kinds(self.reach, kinds))
            with self.subTest(mechanic):
                self.assertFalse(without.reaches("gtceu:lv_machine_casing"))
                self.assertFalse(without.reaches("gtceu:mv_machine_casing"))
                self.assertTrue(any(not without.reaches(item) for item in factory_items))
                self.assertGreaterEqual(casing_line.crafts_of(mechanic, crafts), forms.MIN_CRAFTS)

    def test_the_existing_create_gates_still_gate_the_factory(self):
        factory_items = {*factory.MACHINES, *factory.REST}
        crafts = factory.factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form in ("sequenced assembly", "create item application"):
            without = self.reach.solver(forms.rules_without(self.reach, form))
            with self.subTest(form):
                self.assertTrue(self.lost(form), form)
                self.assertTrue(any(not without.reaches(item) for item in factory_items))
                self.assertGreater(forms.crafts_of(self.reach, form, crafts), 0)

    def test_each_gregtech_machine_gates_a_quest_item_and_ten_factory_crafts(self):
        crafts = factory.factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form, _, _, _, gated_item, _ in MACHINE_GATES:
            without = self.reach.solver(forms.rules_without(self.reach, form))
            with self.subTest(form):
                self.assertIn(gated_item, self.lost(form))
                self.assertFalse(without.reaches(gated_item))
                self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS)

    def test_each_station_gate_takes_its_machine_part_away_and_ten_factory_crafts(self):
        # The marimorphosis has no price, so its crafts are the stones that the hulls use up (factory.chance_crafts).
        crafts = factory.factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form, _, _, _, lost in STATION_GATES:
            with self.subTest(form):
                self.assertIn(lost, self.lost(form))
                self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS)

    def maker_kinds(self, casing):
        return {self.reach.kinds[rule.name] for rule in self.reach.rules if not rule.recycling
                and any(item == casing for item, _ in rule.outputs)}

    def test_only_mechanical_crafting_makes_lv_and_mv_casings(self):
        self.assertEqual(self.maker_kinds("gtceu:lv_machine_casing"), {"create:mechanical_crafting"})
        self.assertEqual(self.maker_kinds("gtceu:mv_machine_casing"), {"create:mechanical_crafting"})
