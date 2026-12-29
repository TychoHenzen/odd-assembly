"""Checks for the packer, canner and fluid heater core pipeline."""
import os
import unittest

import form_scripts
import prices
from checks import exports, forms
from checks.factory import factory_demand
from checks.reach import Reach
from form_fixtures import ROOT, script


def making(part, name):
    """The statements of one script that put out odd:<part>."""
    return [statement for statement in form_scripts.statements(script(name)) if form_scripts.makes(statement, part)]


class MachineGateScriptsTest(unittest.TestCase):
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



@unittest.skipUnless(os.path.exists(os.path.join(ROOT, exports.EXPORT_DIR, "recipes.json")),
                     "needs the export of a test server boot")
class MachineGateExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exports = exports.load_exports(ROOT)
        cls.exports.load_recipes()
        cls.reach = Reach(cls.exports)

    def test_the_mv_factory_uses_each_gregtech_gate_machine_at_least_ten_times(self):
        crafts = factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form in ("packer", "canner", "fluid heater"):
            with self.subTest(form):
                self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS)
