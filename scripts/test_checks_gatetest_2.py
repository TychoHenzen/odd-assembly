# ruff: noqa: F401,F811
from test_checks_shared import importlib, server_scripts
from test_checks_shared import unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart2(GateTestFixture, unittest.TestCase):
    def test_every_lv_and_mv_hull_takes_two_stone_insulators(self):
        scripts = server_scripts()
        lv, mv = scripts["chisel.js"], scripts["compact_crafting.js"]
        self.assertIn("event.remove({ id: 'gtceu:shaped/lv_machine_hull' })", lv)
        self.assertIn("event.remove({ id: 'gtceu:assembler/hull_lv' })", lv)
        self.assertIn("['PLP', 'CHC', 'I I']", lv)
        # The assembler's inputs may wrap over lines, so compare them on one line.
        self.assertIn("'gtceu:lv_machine_casing', '2x gtceu:tin_single_cable', '2x odd:stone_insulator'",
                      " ".join(lv.split()))
        self.assertIn("event.remove({ output: 'gtceu:mv_machine_hull', mod: 'gtceu' })", mv)
        # The metamorphic stone of a marimorphosis takes the place of one iron plate (#31).
        self.assertIn("['PLM', 'CHC', 'IFI']", mv)
        self.assertIn("'2x odd:stone_insulator'", mv)
        # The casing and the frame stay in every hull.
        parts = ((lv, "H: 'gtceu:lv_machine_casing'"), (mv, "H: 'gtceu:mv_machine_casing'"),
                 (mv, "F: 'odd:miniaturized_frame'"),
                 (mv, "`2x gtceu:${metal}_single_cable`, 'odd:miniaturized_frame'"))
        for text, part in parts:
            self.assertIn(part, text)

    def test_the_lv_and_mv_casing_gate_quests_teach_the_create_line(self):
        steam = {q["key"]: q for q in importlib.import_module("chapters.steam").QUESTS}
        mv = {q["key"]: q for q in importlib.import_module("chapters.mv").QUESTS}
        for casing_quest in (steam["lv_casing"], mv["mv_casing"]):
            self.assertEqual(casing_quest["shape"], "gear")
            text = " ".join(casing_quest["text"]).lower()
            for word in ("crafter", "spout", "fan", "belt", "lava"):
                self.assertIn(word, text)
