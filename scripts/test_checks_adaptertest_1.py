# ruff: noqa: F401,F811
from test_checks_shared import unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart1(AdapterTestFixture, unittest.TestCase):
    def test_create_machines_need_rotation_and_heat(self):
        slots, made = self.adapt(
            {
                "type": "create:mixing",
                "heatRequirement": "superheated",
                "ingredients": [{"item": "a:dirt"}],
                "results": [{"item": "a:stone", "count": 2}, {"item": "a:gold", "chance": 0}],
            }
        )
        self.assertEqual(
            self.kept(slots), {"create:mechanical_mixer": 1, "create:basin": 1, "@rotation": 1, "@superheated": 1}
        )
        self.assertEqual(made, [("a:stone", 2)])

    def test_a_field_takes_every_block_of_its_pattern(self):
        slots, made = self.adapt(
            {
                "type": "compactcrafting:miniaturization",
                "recipeSize": 3,
                "catalyst": {"id": "a:pearl"},
                "layers": [
                    {"type": "compactcrafting:filled", "component": "W"},
                    {"type": "compactcrafting:hollow", "wall": "W"},
                    {"type": "compactcrafting:mixed", "pattern": [["W", "-", "W"], ["-", "X", "-"], ["W", "-", "W"]]},
                ],
                "components": {
                    "W": {"type": "compactcrafting:block", "block": "a:wall"},
                    "X": {"type": "compactcrafting:block", "block": "a:core"},
                },
                "outputs": [{"id": "a:box", "Count": 2}],
            }
        )
        used = self.used(slots)
        self.assertEqual((used["a:wall"], used["a:core"], used["a:pearl"]), (9 + 8 + 4, 1, 1))
        self.assertEqual(made, [("a:box", 2)])

    def test_a_pool_lasts_for_several_items(self):
        slots, made = self.adapt(self.DIP)
        self.assertEqual(self.used(slots), {"a:dirt": 8, "a:mud": 1})
        self.assertEqual(made, [("a:brick", 8)])
