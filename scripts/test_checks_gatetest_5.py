# ruff: noqa: F401,F811
from test_checks_shared import HERE, item, os, unittest, world_sites
from test_checks_support_gatetest import GateTestFixture


class GateTestPart5(GateTestFixture, unittest.TestCase):
    def test_the_world_test_chisels_eight_smooth_stone_into_eight_insulators(self):
        sites, built = world_sites()
        commands = "\n".join(built.commands)
        self.assertIn("rechiseledcreate:mechanical_chisel[facing=up", commands)
        self.assertIn('{Filter:{id:"odd:stone_insulator",Count:1b}}', commands)
        self.assertIn('{Item:{id:"minecraft:smooth_stone",Count:8b}}', commands)
        self.assertIn(["odd:stone_insulator", "4092 101 4011", {"total": 8, "only": True}], sites.GROUND["world"])

    def test_the_world_test_looks_six_blocks_around_an_anvil_and_three_around_the_rest(self):
        sites, _ = world_sites()
        reach = {row[0]: sites.ground_entry(*row).get("reach") for row in sites.GROUND["world"]}
        anvils = ("gtceu:steel_plate", "gtceu:crushed_\\w+_ore", "odd:carbon_sheet")
        self.assertEqual([reach.pop(item) for item in anvils], [6, 6, 6])
        self.assertEqual(set(reach.values()), {None})
        # The script uses the entry's reach, and 3 when the entry has none.
        with open(os.path.join(HERE, "test-turtles.ps1")) as file:
            script = file.read()
        self.assertIn("$reach = if ($spot.reach) { $spot.reach } else { 3 }", script)
        self.assertIn("distance=..$reach]", script)

    def test_the_basic_anvil_uses_the_same_measured_reach(self):
        sites, _ = world_sites()
        entry = sites.ground_entry(*sites.GROUND["basic"][0])
        self.assertEqual(len(sites.GROUND["basic"]), 1)
        self.assertEqual(entry, {"item": "gtceu:crushed_\\w+_ore", "at": "4021 100 4011", "reach": 6})
        self.assertEqual(sites.placement.ground("basic", entry)["at"], "5 226 11")

    def test_the_world_test_forges_four_plungers_on_an_ae2_network(self):
        sites, built = world_sites()
        commands = "\n".join(built.commands)
        for part in (
            "ae2:interface{config:[",
            "ae2:crafting_card",
            "ae2:pattern_provider[push_direction=east]",
            'out:{id:"odd:forged_plunger"}',
            'recipe:"odd:smithing/forged_plunger"',
            "ae2:molecular_assembler",
            "ae2:creative_energy_cell",
            "ae2:1k_crafting_storage",
            "ae2:item_storage_cell_1k",
        ):
            self.assertIn(part, commands)
        # The inputs reach the chest only after the network has formed, or the interface keeps them.
        self.assertIn("schedule function odd_test:feed", commands)
        self.assertEqual(len(built.later), 3)
        wants = [chest for chest in built.chests if chest["path"] == "storage"]
        self.assertEqual([chest["wants"] for chest in wants], [[{"item": "odd:forged_plunger", "count": 4}]])
