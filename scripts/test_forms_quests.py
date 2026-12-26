"""Tests that the quest book teaches each form of crafting and orders the quests that need its part."""
import importlib
import unittest

from form_fixtures import GATES


class FormQuestTest(unittest.TestCase):
    def quest_of(self, chapter, key):
        module = importlib.import_module(f"chapters.{chapter}")
        return {entry["key"]: entry for entry in module.QUESTS}[key]

    def test_every_form_has_a_gear_quest_for_its_part(self):
        # E1: the quest book has a gate quest, the gear-shaped kind, for each form.
        for form, part, key, chapter, _, _ in GATES:
            entry = self.quest_of(chapter, key)
            self.assertEqual(entry["shape"], "gear", form)
            asked = {task.get("item") or "fluid:" + task["fluid"] for task in entry["tasks"]}
            self.assertIn(part, asked, form)

    def test_every_gate_quest_says_how_to_do_it_by_hand_and_how_to_automate_it(self):
        for form, _, key, chapter, _, _ in GATES:
            text = self.quest_of(chapter, key)["text"]
            self.assertEqual(len(text), 2, form)
            self.assertTrue(text[1].startswith("To automate it,"), form)
            self.assertNotIn("To automate it", text[0], form)

    def test_create_gate_quests_ask_for_the_machines_and_name_hand_and_automated_use(self):
        quests = self.quest_of("steam", "create_grinding"), self.quest_of("steam", "create_press"), \
            self.quest_of("steam", "create_mixer")
        expected = ({"create:crushing_wheel", "create:millstone"}, {"create:mechanical_press", "create:basin"},
                    {"create:mechanical_mixer"})
        for entry, machines in zip(quests, expected):
            asked = {task.get("item") for task in entry["tasks"]}
            self.assertTrue(machines <= asked, entry["key"])
            self.assertIn("hand", " ".join(entry["text"]).lower(), entry["key"])
            self.assertIn("automate", entry["text"][1].lower(), entry["key"])

    def test_the_quest_that_needs_a_part_comes_after_the_gate_quest(self):
        needing = {("mv", "good_circuit"): ["glass_wool", "resin", "smoke"], ("mv", "mv_pump"): ["plant_fibre"],
                   ("mv", "mv_casing"): ["carbon_sheet"], ("ae2", "processors"): ["salt"],
                   ("electronics", "crystal_bed"): ["soil"]}
        for (chapter, key), gates in needing.items():
            after = self.quest_of(chapter, key)["after"]
            for gate in gates:
                self.assertIn(gate, after, f"{chapter}/{key}")

    def test_a_hidden_line_is_only_used_where_a_crossing_cannot_be_avoided(self):
        hidden = [key for key in ("good_circuit", "mv_casing", "mv_pump", "mv_sensor")
                  if self.quest_of("mv", key)["hide_lines"]]
        self.assertEqual(hidden, ["good_circuit", "mv_casing", "mv_sensor"])
