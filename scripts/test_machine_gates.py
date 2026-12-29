"""Checks for the packer, canner and fluid heater core pipeline."""
import importlib
import os
import unittest

import form_scripts
from form_fixtures import CORE_GATES, ROOT, script


def making(part, name):
    """The statements of one script that put out odd:<part>."""
    return [statement for statement in form_scripts.statements(script(name)) if form_scripts.makes(statement, part)]


class MachineGateScriptsTest(unittest.TestCase):
    def test_each_core_quest_waits_for_the_packer_canner_and_fluid_heater(self):
        for (chapter, key), gates in CORE_GATES.items():
            module = importlib.import_module(f"chapters.{chapter}")
            quest = next(entry for entry in module.QUESTS if entry["key"] == key)
            self.assertTrue(set(gates) <= set(quest["after"]), key)

    def test_the_three_gregtech_machines_make_their_core_parts(self):
        recipes = {"packer": "odd:packed_core_lid", "fluid_heater": "odd:core_steam",
                   "canner": "odd:canned_core_corner"}
        for form, part in recipes.items():
            statements = making(part.split(":")[-1], "machine_gates.js")
            self.assertEqual(len(statements), 1, form)
            self.assertIn(f"event.recipes.gtceu.{form}(", statements[0])

    def test_the_two_core_parts_are_placeable_field_blocks(self):
        with open(os.path.join(ROOT, "kubejs", "startup_scripts", "blocks.js"), encoding="utf-8") as file:
            blocks = file.read()
        for part in ("packed_core_lid", "canned_core_corner"):
            self.assertIn(f"block(\x27{part}\x27", blocks)

    def test_each_new_machine_part_is_required_by_its_machine_core(self):
        with open(os.path.join(ROOT, "scripts", "gen_fields.py"), encoding="utf-8") as source:
            fields = source.read()
        for part in ("odd:packed_core_lid", "odd:canned_core_corner"):
            self.assertIn(part, fields)
