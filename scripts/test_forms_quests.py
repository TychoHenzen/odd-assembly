"""Tests that the quest book teaches each form of crafting and orders the quests that need its part."""
import importlib
import json
import unittest

from form_fixtures import GATES, MACHINE_GATES


class FormQuestTest(unittest.TestCase):
    def quest_of(self, chapter, key):
        module = importlib.import_module(f"chapters.{chapter}")
        return {entry["key"]: entry for entry in module.QUESTS}[key]

    def test_every_form_has_a_gear_quest_for_its_part(self):
        # E1: the quest book has a gear-shaped gate quest for each Create machine.
        machines = {"sawn_rod": "create:mechanical_saw", "deployed_board": "create:deployer",
                    "glue_bead": "create:item_drain", "haunted_silica": "create:encased_fan"}
        for form, part, key, chapter, _, _ in GATES:
            entry = self.quest_of(chapter, key)
            self.assertEqual(entry["shape"], "gear", form)
            asked = entry["tasks"][0]
            expected = machines.get(key, part)
            self.assertEqual(asked.get("item") or "fluid:" + asked["fluid"], expected, form)

    def test_every_gate_quest_says_how_to_do_it_by_hand_and_how_to_automate_it(self):
        for form, _, key, chapter, _, _ in GATES:
            text = self.quest_of(chapter, key)["text"]
            self.assertEqual(len(text), 2, form)
            self.assertTrue(text[1].startswith("To automate it,"), form)
            self.assertNotIn("To automate it", text[0], form)

    def test_the_quest_that_needs_a_part_comes_after_the_gate_quest(self):
        needing = {("mv", "good_circuit"): ["glass_wool", "resin", "smoke", "glue_bead"], ("mv", "mv_pump"): ["plant_fibre"],
                   ("mv", "mv_casing"): ["carbon_sheet"], ("ae2", "processors"): ["salt"],
                   ("electronics", "crystal_bed"): ["soil"]}
        needing.update({
                   ("ae2", "processors"): ["salt", "charged_redstone"],
                   ("ae2", "controller"): ["smooth_sky_stone"],
                   ("ae2", "drive"): ["smooth_sky_stone"],
                   ("ae2", "smooth_sky_stone"): ["sky_stone", "fluix", "processors"],
                   ("miniature", "coil_field"): ["lv/wiremill"],
                   ("mv", "aluminium"): ["lv/bender"],
        })
        for (chapter, key), gates in needing.items():
            after = self.quest_of(chapter, key)["after"]
            for gate in gates:
                self.assertIn(gate, after, f"{chapter}/{key}")

    def test_create_gates_explain_hand_use_and_automation(self):
        expected = {
            "sawn_rod": ("mechanical saw", "aluminium rod", "funnel"),
            "deployed_board": ("deployer", "gold foil", "funnel"),
            "glue_bead": ("item drain", "glue", "empty buckets"),
            "haunted_silica": ("fan", "soul fire", "funnel"),
        }
        for key, words in expected.items():
            text = " ".join(self.quest_of("mv", key)["text"]).lower()
            with self.subTest(key):
                for word in words:
                    self.assertIn(word, text)
                self.assertIn("to automate it", text)
    def test_a_hidden_line_is_only_used_where_a_crossing_cannot_be_avoided(self):
        hidden = [key for key in ("good_circuit", "mv_casing", "mv_pump", "mv_sensor")
                  if self.quest_of("mv", key)["hide_lines"]]
        self.assertEqual(hidden, ["good_circuit", "mv_casing", "mv_sensor"])

    def test_every_gregtech_machine_gate_names_its_output_and_how_to_automate_it(self):
        for form, part, key, chapter, _, machine in MACHINE_GATES:
            entry = self.quest_of(chapter, key)
            self.assertEqual(entry["shape"], "gear", form)
            self.assertFalse(entry["optional"], form)
            self.assertIn(part, " ".join(entry["text"]), form)
            self.assertIn(machine, json.dumps(entry["tasks"]), form)
            self.assertTrue(entry["text"][1].startswith("To automate"), form)
