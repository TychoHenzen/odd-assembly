from test_checks_shared import HERE, importlib, os, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestMainTests1(GateTestFixture, unittest.TestCase):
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
            "'2x gtceu:copper_single_cable', '#forge:rods/aluminium', 'odd:tempered_rod', "
            "'#forge:rods/magnetic_steel', '4x gtceu:cupronickel_double_wire', 'odd:oiled_bearing'"))
        self.assertEqual(self.scripts_with("'odd:mv_electric_motor'"), ["stations.js"])
        # The nine cells of the grid were all in use before the bearing, so the motor has no hand recipe.
        self.assertEqual(self.scripts_with("event.shaped('gtceu:mv_electric_motor'"), [])
