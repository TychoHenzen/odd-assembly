"""Tests that the four new Create forms gate and teach their MV parts."""
import importlib
import os
import unittest

import prices
from checks import exports, factory, forms
from checks.create_forms import CREATE_FACTORY_GATES
from checks.reach import Reach
from form_fixtures import GATES, ROOT, script


@unittest.skipUnless(os.path.exists(os.path.join(ROOT, exports.EXPORT_DIR, "recipes.json")),
                     "needs the export of a test server boot")
class CreateGateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exports = exports.load_exports(ROOT)
        cls.exports.load_recipes()
        cls.reach = Reach(cls.exports)
        cls.quest_by_key = {
            entry["key"]: entry for entry in importlib.import_module("chapters.mv").QUESTS
        }

    def test_create_forms_gate_their_parts_and_mv_factory(self):
        factory_items = {*factory.MACHINES, *factory.REST}
        crafts = factory.factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form, part, _, _, _, thing in GATES:
            if form not in CREATE_FACTORY_GATES:
                continue
            without = self.reach.solver(forms.rules_without(self.reach, form))
            with self.subTest(form):
                self.assertFalse(without.reaches(part))
                self.assertFalse(without.reaches(thing))
                self.assertTrue(any(not without.reaches(item) for item in factory_items))
                self.assertGreater(forms.crafts_of(self.reach, form, crafts), 0)

    def test_create_quests_ask_for_the_machine_and_explain_hand_and_automated_use(self):
        machines = {
            "sawn_rod": ("create:mechanical_saw", "mechanical saw", "aluminium rod", "funnel"),
            "deployed_board": ("create:deployer", "deployer", "gold foil", "funnel"),
            "glue_bead": ("create:item_drain", "item drain", "glue", "empty buckets"),
            "haunted_silica": ("create:encased_fan", "fan", "soul fire", "funnel"),
        }
        for key, (machine, *words) in machines.items():
            entry = self.quest_by_key[key]
            asked = {task.get("item") for task in entry["tasks"]}
            text = " ".join(entry["text"]).lower()
            with self.subTest(key):
                self.assertEqual(entry["shape"], "gear")
                self.assertIn(machine, asked)
                self.assertIn("to automate it", text)
                for word in words:
                    self.assertIn(word, text)

    def test_create_scripts_make_each_part_in_its_own_form(self):
        create = script("create.js")
        for form, kind, part in (
            ("mechanical saw", "create:cutting", "odd:sawn_aluminium_rod"),
            ("deployer", "create:deploying", "odd:deployed_board"),
            ("item drain", "create:emptying", "odd:glue_bead"),
            ("fan haunting", "create:haunting", "odd:haunted_silica"),
        ):
            with self.subTest(form):
                self.assertEqual(forms.FORMS[form], {kind})
                self.assertIn(f"type: '{kind}'", create)
                self.assertIn(part, create)
