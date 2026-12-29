from test_checks_shared import re, server_scripts, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestMainTests2(GateTestFixture, unittest.TestCase):
    def test_an_mv_piston_takes_a_forged_plunger_and_an_etched_rod_by_hand_and_in_an_assembler(self):
        grid = re.search(r"event\.shaped\('gtceu:mv_electric_piston', (\[[^\]]*\]), \{(.*?)\}\)",
                         server_scripts()["stations.js"], re.S)
        self.assertEqual(grid.group(1), "['PPP', 'CEU', 'CMG']")
        for part in ("E: 'odd:etched_rod'", "U: 'odd:forged_plunger'"):
            self.assertIn(part, grid.group(2))
        inputs = self.assembler_inputs("stations.js", "odd:mv_electric_piston")
        self.assertIn("'odd:etched_rod', 'odd:forged_plunger'", inputs)
        # No plain rod is left in a piston, by hand or in the assembler.
        self.assertNotIn("#forge:rods/aluminium", grid.group(2) + inputs)
        self.assertEqual(self.scripts_with("'odd:mv_electric_piston'"), ["stations.js"])

    def test_an_mv_pump_takes_fibre_a_gasket_and_the_brew_of_speed_and_only_an_assembler_makes_it(self):
        magic = server_scripts()["blood_magic.js"]
        self.assertIn("Item.of('botania:brew_vial', '{brewKey:\"botania:speed\"}')", magic)
        inputs = self.assembler_inputs("blood_magic.js", "odd:mv_electric_pump")
        for part in ("'2x odd:heart_valve'", "'2x odd:plant_fibre'", "'odd:cut_gasket'", "speed.weakNBT()"):
            self.assertIn(part, inputs)
        # An assembler holds nine kinds of item, and the grid has no room for the gasket and the vial.
        self.assertLessEqual(len(inputs.split(", ")), 9)
        self.assertNotIn("event.shaped('gtceu:mv_electric_pump'", magic)

    def test_every_mv_hull_takes_one_of_the_eight_metamorphic_stones_by_hand_and_in_an_assembler(self):
        scripts = server_scripts()
        hull = scripts["compact_crafting.js"]
        grid = re.search(r"event\.shaped\('gtceu:mv_machine_hull', \[([^\]]*)\], \{(.*?)\}\)", hull, re.S)
        self.assertEqual(grid.group(1).count("M"), 1)
        self.assertIn("M: '#odd:metamorphic_stones'", grid.group(2))
        self.assertRegex(hull, r"assembler\(`odd:mv_machine_hull_\$\{metal\}`\)[^;]*?'#odd:metamorphic_stones'")
        # The tag holds the kinds that a marimorphosis makes, one for each of its biomes.
        self.assertIn("event.add('odd:metamorphic_stones'", scripts["botania.js"])
        biomes = re.search(r"const biomes = \[([^\]]*)\]", scripts["botania.js"]).group(1)
        self.assertEqual(len(re.findall(r"'(\w+)'", biomes)), 8)
