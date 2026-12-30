"""Tests for EV mechanisms, casings and their Create quests."""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "quests")]

from chapters import ev  # noqa: E402

CREATE_JS = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "create.js")
PARTS_JS = os.path.join(os.path.dirname(HERE), "kubejs", "startup_scripts", "parts.js")
EV_CREATE_JS = os.path.join(os.path.dirname(HERE), "kubejs", "startup_scripts", "ev_create.js")


class EvCreateTest(unittest.TestCase):
    @property
    def script(self):
        with open(CREATE_JS, encoding="utf-8") as handle:
            return handle.read()

    @property
    def parts(self):
        with open(PARTS_JS, encoding="utf-8") as handle:
            return handle.read()

    @property
    def ev_parts(self):
        with open(EV_CREATE_JS, encoding="utf-8") as handle:
            return handle.read()

    @staticmethod
    def needs(entry):
        return [task["item"] for task in entry["tasks"] if task["type"] == "item"]

    def test_ev_mechanism_items_are_registered_for_the_sequenced_recipe(self):
        self.assertIn("mechanism('ev', 0xD6B2E8)", self.parts)
        self.assertIn("event.create(`odd:incomplete_${tier}_mechanism`,", self.parts)
        self.assertIn("mechanism('ev', 'titanium', 'platinum', 'platinum', 4)", self.script)
        self.assertIn("movingParts('ev', 'titanium', 'platinum')", self.script)

    def test_both_ev_moving_parts_require_the_mechanism(self):
        self.assertIn("const part = `odd:${tier}_mechanism`", self.script)
        self.assertIn("G: part", self.script)
        self.assertIn(".itemInputs(part,", self.script)
        self.assertIn("event.remove({ id: `gtceu:shaped/robot_arm_${tier}` })", self.script)
        self.assertIn("event.remove({ id: `gtceu:assembler/robot_arm_${tier}` })", self.script)
        self.assertIn("event.remove({ id: `gtceu:shaped/conveyor_module_${tier}_${rubber}` })", self.script)
        self.assertIn("event.remove({ id: `gtceu:assembler/conveyor_module_${tier}_${rubber}` })", self.script)

    def test_ev_casing_needs_superheat_spout_filling_and_an_eight_by_eight_array(self):
        mixing = re.search(
            r"event\.custom\(\{(?:(?!event\.custom).)*?\}\)\.id\('odd:create/tempered_ev_casing_core'\)",
            self.script, re.DOTALL)
        self.assertIsNotNone(mixing, "create.js has no superheated EV casing core")
        self.assertIn("heatRequirement: 'superheated'", mixing.group(0))
        self.assertIn("forge:bolts/titanium", mixing.group(0))
        self.assertIn("odd:tempered_ev_casing_core", self.ev_parts)
        filling = re.search(
            r"event\.custom\(\{(?:(?!event\.custom).)*?\}\)\.id\('odd:create/fill_ev_casing_core'\)",
            self.script, re.DOTALL)
        self.assertIsNotNone(filling, "create.js has no spout filling step for the EV casing core")
        self.assertIn("type: 'create:filling'", filling.group(0))
        self.assertIn("amount: 250", filling.group(0))
        self.assertIn("odd:filled_ev_casing_core", self.ev_parts)

    def test_ev_quests_explain_both_repeatable_create_lines_after_prerequisites(self):
        quests = {entry["key"]: entry for entry in ev.QUESTS}
        mechanism = quests["ev_mechanism"]
        casing = quests["ev_casing"]
        self.assertEqual(self.needs(mechanism), ["odd:ev_mechanism"])
        self.assertEqual(self.needs(casing), ["gtceu:ev_machine_casing"])
        self.assertIn("ev_motor", mechanism["after"])
        self.assertIn("ev_casing", quests["ev_hull"]["after"])
        mechanism_text = " ".join(mechanism["text"]).lower()
        casing_text = " ".join(casing["text"]).lower()
        for word in ("pattern provider", "belt", "four passes", "funnel"):
            self.assertIn(word, mechanism_text)
        for word in ("blaze cake", "superheated", "spout", "lava", "8x8", "repeated batches"):
            self.assertIn(word, casing_text)
