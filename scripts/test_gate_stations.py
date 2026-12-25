"""The KubeJS recipes of the five gates: what each station makes, and the machine parts that take it.
test_checks.py imports StationRecipesTest, so `python scripts/test_checks.py` runs these too.
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from gate_support import found_in, read_script  # noqa: E402

TABLE = "bloodmagic:alchemytable"


class StationRecipesTest(unittest.TestCase):
    def test_each_station_makes_its_part_in_a_recipe_of_its_own_type(self):
        script = read_script("alchemy.js")
        for kind, part in ((TABLE, "odd:oiled_bearing"), ("bloodmagic:array", "odd:etched_rod"),
                           ("bloodmagic:arc", "odd:cut_gasket")):
            found_in(rf"type: '{kind}'.*?output: \{{ item: '{part}'", script)

    def test_the_motor_and_the_piston_lose_their_grid_recipes_and_take_the_parts_in_an_assembler(self):
        script = read_script("alchemy.js")
        for machine in ("motor", "piston"):
            self.assertIn(f"event.remove({{ id: 'gtceu:shaped/electric_{machine}_mv' }})", script)
            self.assertIn(f"event.remove({{ id: 'gtceu:assembler/electric_{machine}_mv' }})", script)
        self.assertRegex(script, r"assembler\('odd:mv_electric_motor'\)[^;]*?'odd:oiled_bearing'")
        self.assertRegex(script, r"assembler\('odd:mv_electric_piston'\)[^;]*?'odd:etched_rod'")

    def test_the_pump_takes_a_gasket_and_only_an_assembler_makes_it(self):
        script = read_script("blood_magic.js")
        inputs = found_in(r"assembler\('odd:mv_electric_pump'\)(.*?)\.duration", script).group(1)
        self.assertIn("'odd:cut_gasket'", inputs)
        self.assertNotIn("event.shaped('gtceu:mv_electric_pump'", script)

    def test_the_pump_also_takes_the_speed_brew_and_the_brew_stays_out_of_the_grid(self):
        script = read_script("blood_magic.js")
        self.assertIn("Item.of('botania:brew_vial', '{brewKey:\"botania:speed\"}')", script)
        inputs = found_in(r"assembler\('odd:mv_electric_pump'\)(.*?)\.duration", script).group(1)
        self.assertIn("speed.weakNBT()", inputs)

    def test_the_hull_takes_metamorphic_stone_by_hand_and_in_an_assembler(self):
        script = read_script("compact_crafting.js")
        grid = found_in(r"event\.shaped\('gtceu:mv_machine_hull', \[([^\]]*)\], \{(.*?)\}\)", script)
        self.assertIn("M: '#odd:metamorphic_stones'", grid.group(2))
        self.assertEqual(grid.group(1).count("M"), 1)
        self.assertRegex(script, r"assembler\(`odd:mv_machine_hull_\$\{metal\}`\)[^;]*?'#odd:metamorphic_stones'")

    def test_the_tag_holds_the_eight_kinds_that_a_marimorphosis_makes(self):
        script = read_script("botania.js")
        self.assertIn("event.add('odd:metamorphic_stones'", script)
        biomes = found_in(r"const biomes = \[([^\]]*)\]", script).group(1)
        self.assertEqual(len(re.findall(r"'(\w+)'", biomes)), 8)

    def test_the_new_parts_are_registered_and_drawn(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "startup_scripts", "parts.js"), encoding="utf-8") as handle:
            startup = handle.read()
        for part in ("oiled_bearing", "etched_rod", "cut_gasket"):
            self.assertIn(f"part('{part}'", startup)
            texture = os.path.join(root, "kubejs", "assets", "odd", "textures", "item", part + ".png")
            self.assertTrue(os.path.exists(texture))

    def test_a_turtle_may_click_the_brewery(self):
        clickable = found_in(r"const clickable = .*?\n.*?\n", read_script("botania.js")).group(0)
        self.assertIn("'botania:brewery'", clickable)
