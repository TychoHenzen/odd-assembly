"""Actual relocated field fixture geometry and two EV motor batches."""
from test_checks_shared import HERE, importlib, os, unittest

def field_sites():
    spec = importlib.util.spec_from_file_location("sites", os.path.join(HERE, "test-turtles", "sites.py"))
    sites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sites)
    built = sites.Sites()
    sites.fields(built)
    return sites, built


def require_ev_field_batches(test, sites, built):
    index = sites.FIELD_NAMES.index("ev_motor_core")
    x, y, z = 8, 101 + 12 * index, 8
    commands = sites.placement.commands("fields", built.commands)
    test.assertIn(f"setblock {x} {y} {z - 6} compactcrafting:field_projector", commands)
    active = f"setblock {x + 6} {y} {z} compactcrafting:field_projector[facing=west,field=medium]"
    test.assertIn(active, commands)
    turtle = built.turtles[index]
    test.assertEqual(turtle["jobs"], ["field ev_motor_core 2"])
    test.assertEqual(turtle["done"], "end field ev_motor_core 2")
    product = sites.placement.chest("fields", built.chests[index])
    test.assertEqual(product["at"], f"{x} {y + 4} {z - 1}")
    test.assertIn({"item": "odd:ev_motor_core", "count": 4}, product["wants"])


class GateTestPart14(unittest.TestCase):
    def test_every_field_site_lies_in_the_floor_that_the_fields_group_clears(self):
        sites, built = field_sites()
        commands = sites.placement.commands("fields", built.commands)
        self.assertIn("field_core", sites.FIELD_NAMES)
        self.assertIn("ev_motor_core", sites.FIELD_NAMES)
        self.assertIn("machine_tiny", sites.FIELD_NAMES)
        self.assertEqual(len(built.turtles), len(sites.FIELD_NAMES))
        clears = [line for line in commands.splitlines()
                  if line.startswith("fill 0 ") and line.endswith("minecraft:air")]
        self.assertEqual(len(clears), len(sites.FIELD_NAMES))
        self.assertEqual(sites.placement.AREA, "0 0 15 15")

    def test_the_ev_motor_field_site_runs_two_batches_with_five_projector_spacing(self):
        sites, built = field_sites()
        require_ev_field_batches(self, sites, built)
