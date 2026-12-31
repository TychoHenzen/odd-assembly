# ruff: noqa: F401,F811
from test_checks_shared import HERE, exports, os, server_scripts
from test_checks_shared import unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart12(ReferenceTestFixture, unittest.TestCase):
    def test_the_four_gregtech_machine_recipes_have_no_grid_bypass(self):
        script = server_scripts()["steam_machines.js"]
        for recipe in ("gtceu.rock_breaker", "gtceu.forge_hammer", "gtceu.coke_oven", "gtceu.pyrolyse_oven"):
            self.assertIn(f"event.recipes.{recipe}", script)
        self.assertIn("event.remove({ output: 'odd:crushed_rock' })", script)
        self.assertIn("event.remove({ output: 'odd:coke_oven_coke' })", script)
        self.assertIn("event.remove({ output: 'odd:forged_steel_plate' })", script)
        create = server_scripts()["create.js"]
        self.assertIn("'SPPPPG'", create)
        self.assertIn("G: { item: 'odd:forged_steel_plate' }", create)
        self.assertIn("'gtceu:charcoal_dust', 'gtceu:iron_plate'", script)
        self.assertNotIn("itemOutputs('gtceu:charcoal_dust')", script)

    def test_the_four_gregtech_machine_gates_order_the_quest_items(self):
        from chapters import ae2, mv, steam
        quests = {entry["key"]: entry for entry in steam.QUESTS}
        self.assertEqual(quests["forge_hammer"]["after"], ["coke_oven", "rock_crusher", "steel", "odd2/diamonds"])
        mv_quests = {entry["key"]: entry for entry in mv.QUESTS}
        self.assertEqual(
            mv_quests["pyrolyse_oven"]["after"],
            ["mv_power", "mv_motor", "mv_pump", "miniature/thermal_core", "plunger", "etched_rod"],
        )
        self.assertEqual(mv_quests["pyrolyse_liner"]["after"], ["pyrolyse_oven", "etched_rod"])
        ae2_quests = {entry["key"]: entry for entry in ae2.QUESTS}
        for key in ("assembler", "autocraft"):
            self.assertIn("mv/pyrolyse_liner", ae2_quests[key]["after"])

    def test_the_export_keeps_the_cable_form_conversion_of_the_provider(self):
        folder = os.path.join(os.path.dirname(HERE), exports.EXPORT_DIR)
        if os.path.exists(os.path.join(folder, "recipes.json")):
            shipped = exports.load_exports(os.path.dirname(HERE))
            shipped.load_recipes()
            self.assertIn("ae2:network/blocks/pattern_providers_interface_part",
                          {entry["id"] for entry in shipped.recipes})
