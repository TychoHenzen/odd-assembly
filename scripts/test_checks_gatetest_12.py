# ruff: noqa: F401,F811
from test_checks_shared import HERE, book, command, importlib, os, re, server_scripts, stations
from test_checks_shared import unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart12(GateTestFixture, unittest.TestCase):
    def test_every_field_site_lies_in_the_floor_that_the_fields_group_clears(self):
        spec = importlib.util.spec_from_file_location("sites", os.path.join(HERE, "test-turtles", "sites.py"))
        sites = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sites)
        built = sites.Sites()
        sites.fields(built)
        floor = next(command for command in built.commands if command.endswith("99 4015 minecraft:stone"))
        last = int(floor.split()[4])
        self.assertIn("field_core", sites.FIELD_NAMES)
        self.assertIn("machine_tiny", sites.FIELD_NAMES)
        self.assertEqual(len(built.turtles), len(sites.FIELD_NAMES))
        for chest in built.chests:
            x = int(chest["at"].split()[0])
            self.assertTrue(4032 <= x - 4 and x + 4 <= last, f"the site at x {x} is off the floor, ends at {last}")
        self.assertIn(f"4032 4000 {last} 4015", sites.GROUPS["fields"][1])

    def test_the_parts_of_blood_magic_have_a_name_and_a_picture(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "startup_scripts", "alchemy_parts.js"), encoding="utf-8") as file:
            parts = file.read()
        for part in ("oiled_bearing", "etched_rod", "cut_gasket"):
            self.assertIn(f"part('{part}'", parts)
            pictures = os.path.join(root, "kubejs", "assets", "odd", "textures", "item")
            self.assertTrue(os.path.isfile(os.path.join(pictures, part + ".png")))

    def test_an_mv_motor_takes_a_tempered_rod_and_an_oiled_bearing_and_only_an_assembler_makes_it(self):
        # The blast furnace and the alchemy table each gate the motor, so one recipe has to take both parts (#31).
        self.assertEqual(self.assembler_inputs("stations.js", "odd:mv_electric_motor"), (
            "'2x gtceu:copper_single_cable', 'odd:sawn_aluminium_rod', 'odd:tempered_rod', "
            "'#forge:rods/magnetic_steel', '4x gtceu:cupronickel_double_wire', 'odd:oiled_bearing', "
            "'odd:separated_magnetite'"))
        self.assertEqual(self.scripts_with("'odd:mv_electric_motor'"), ["stations.js"])
        # The nine cells of the grid were all in use before the bearing, so the motor has no hand recipe.
        self.assertEqual(self.scripts_with("event.shaped('gtceu:mv_electric_motor'"), [])

    def test_an_mv_piston_takes_a_forged_plunger_and_an_etched_rod_by_hand_and_in_an_assembler(self):
        stations = server_scripts()["stations.js"]
        grid = re.search(r"event\.shapeless\('gtceu:mv_electric_piston', \[(.*?)\]\)", stations, re.S)
        self.assertIsNotNone(grid)
        for part in ("'odd:sawn_aluminium_rod'", "'odd:etched_rod'", "'odd:forged_plunger'"):
            self.assertIn(part, grid.group(1))
        inputs = self.assembler_inputs("stations.js", "odd:mv_electric_piston")
        for part in ("'odd:sawn_aluminium_rod'", "'odd:etched_rod'", "'odd:forged_plunger'"):
            self.assertIn(part, inputs)
        # Both Create and Blood Magic gate parts are needed in each piston recipe.
        self.assertNotIn("#forge:rods/aluminium", grid.group(1) + inputs)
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

    def test_mv_buffers_keep_a_plain_hull_while_other_logic_machines_keep_their_core(self):
        script = server_scripts()["compact_crafting.js"]
        logic = re.search(r"logic: \[(.*?)\]", script, re.S).group(1)
        self.assertEqual(re.findall(r"'([^']+)'", logic), [
            "mv_assembler", "mv_circuit_assembler", "mv_laser_engraver", "mv_scanner", "mv_polarizer",
            "mv_electromagnetic_separator", "mv_item_collector", "mv_fisher", "mv_world_accelerator",
            "central_monitor",
        ])

    def test_a_turtle_may_click_the_brewery_which_no_hopper_fills(self):
        clickable = re.search(r"const clickable = .*?\n.*?\n", server_scripts()["botania.js"]).group(0)
        self.assertIn("'botania:brewery'", clickable)

    def test_check_pack_reports_an_item_for_each_gregtech_machine_gate(self):
        book = self.book(("M", "Flint Mesh", ["a:mesh"]))
        code, text = self.run_check(book, machine_gates={"packer": "odd:forge_core"})
        self.assertEqual(code, 0)
        self.assertIn("GregTech machine gate evidence:\n  packer: odd:forge_core", text)
