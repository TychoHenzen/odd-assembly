# ruff: noqa: F401,F811
from test_checks_shared import item, server_scripts
from test_checks_shared import unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart5(ReferenceTestFixture, unittest.TestCase):
    def test_the_coil_still_charges_certus_and_the_supply_quest_still_takes_32_rods(self):
        # Keeps: no script removes the mod's own recipe that charges certus quartz in the coil.
        for name, script in server_scripts().items():
            self.assertNotIn("compat/ae2/charged_certus_quartz", script, name)
        # Keeps: "A Supply of Magnets" asks for 32 magnetic steel rods and takes either route.
        from chapters import odd2

        supply = {entry["key"]: entry for entry in odd2.QUESTS}["magnet_supply"]
        self.assertEqual(supply["tasks"], [item("gtceu:magnetic_steel_rod", 32)])

    def test_a_pattern_provider_takes_a_facade(self):
        # E1: the mod's own grid with the gap in the middle filled by a facade, and the old recipe removed first.
        script = server_scripts()["ae2.js"]
        self.assertIn("const providerRecipe = 'ae2:network/blocks/pattern_providers_interface'", script)
        self.assertIn("event.remove({ id: providerRecipe })", script)
        head = "event.shaped('ae2:pattern_provider', ['aba', 'cfd', 'aga'],"
        table = self.shaped_recipe(script, head, "providerRecipe")
        for key, ingredient in (("a", "#forge:ingots/iron"), ("b", "minecraft:crafting_table"),
                                ("c", "ae2:annihilation_core"), ("d", "ae2:formation_core"),
                                ("f", "ae2:facade"), ("g", "odd:pyrolyse_oven_liner")):
            self.assertIn(f"{key}: '{ingredient}'", table)

    def test_a_wall_takes_a_facade_cover(self):
        # E2: eight walls, a facade cover in the middle of the polished deepslate.
        script = server_scripts()["compact_crafting.js"]
        self.assertIn("const wallRecipe = 'compactmachines:wall'", script)
        self.assertIn("event.remove({ id: wallRecipe })", script)
        head = "event.shaped('8x compactmachines:wall', ['DDD', 'DFD', 'DDD'],"
        table = self.shaped_recipe(script, head, "wallRecipe")
        self.assertIn("D: 'minecraft:polished_deepslate'", table)
        self.assertIn("F: 'gtceu:facade_cover'", table)
