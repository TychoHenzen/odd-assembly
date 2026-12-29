"""Tests that the precision-machine gate quests sit in MV progression."""
import importlib
import unittest


class PrecisionQuestTest(unittest.TestCase):
    def test_precision_machine_gate_quests_are_in_mv_progression(self):
        quests = {entry["key"] for entry in importlib.import_module("chapters.mv").QUESTS}
        self.assertTrue({"electrolyzer", "electromagnetic_separator", "thermal_centrifuge"} <= quests)
        aluminium = {entry["key"]: entry for entry in importlib.import_module("chapters.mv").QUESTS}["aluminium"]
        self.assertIn("thermal_centrifuge", aluminium["after"])
