"""The gate quests of the MV chapter, and the brewing quest of the Botania chapter. Each says how to do the
craft by hand and how to automate it, and the quests that need the part come after it.
test_checks.py imports GateQuestsTest, so `python scripts/test_checks.py` runs these too.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from chapters import botania, mv  # noqa: E402

# The gate quest of each form, and what its first task asks for.
STATIONS = {"bearing": "bloodmagic:alchemytable", "etched_rod": "bloodmagic:arcaneashes",
            "gasket": "bloodmagic:alchemicalreactionchamber", "brewed_vial": "botania:brewery",
            "metamorphic": "botania:marimorphosis"}


class GateQuestsTest(unittest.TestCase):
    @property
    def quests(self):
        return {entry["key"]: entry for entry in mv.QUESTS + botania.QUESTS}

    def test_each_gate_has_a_gate_quest_for_its_station(self):
        for key, station in STATIONS.items():
            quest = self.quests[key]
            self.assertEqual(quest["shape"], "gear", key)
            self.assertIn(station, [task["item"] for task in quest["tasks"] if task["type"] == "item"], key)

    def test_each_gate_quest_says_how_to_do_it_by_hand_and_how_to_automate_it_with_a_setup_in_the_world(self):
        for key in STATIONS:
            by_hand, automate = self.quests[key]["text"][:2]
            self.assertRegex(automate, r"(?i)hopper|pipe|turtle", key)
            self.assertNotIn("pattern", automate, key)
            self.assertGreater(len(by_hand), 100, key)

    def test_the_machine_part_quests_wait_for_the_gate_quest_of_the_part_they_need(self):
        waits = {"mv_motor": "bearing", "mv_pump": "gasket", "mv_hull": "metamorphic", "gasket": "bearing",
                 "mv_assembler": "etched_rod"}
        for later, earlier in waits.items():
            self.assertIn(earlier, self.quests[later]["after"], later)
        self.assertIn("botania/brewed_vial", self.quests["mv_pump"]["after"])

    def test_the_quests_that_describe_a_part_name_the_new_input(self):
        text = {key: " ".join(self.quests[key]["text"]) for key in ("mv_motor", "mv_pump", "mv_hull", "mv_assembler")}
        for key, word in (("mv_motor", "oiled bearing"), ("mv_pump", "gasket"), ("mv_hull", "metamorphic"),
                          ("mv_assembler", "etched rod")):
            self.assertIn(word, text[key], key)
