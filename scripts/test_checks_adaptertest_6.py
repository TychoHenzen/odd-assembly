# ruff: noqa: F401,F811
from test_checks_shared import unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart6(AdapterTestFixture, unittest.TestCase):
    def test_extended_crafting_needs_a_table_that_fits(self):
        recipe = {
            "type": "extendedcrafting:shaped_table",
            "pattern": ["XXXXX", "  X  "],
            "key": {"X": {"item": "a:dirt"}},
            "result": {"item": "a:stone"},
        }
        self.assertEqual(
            self.adapt(recipe)[0][0].options[::2],
            ("extendedcrafting:advanced_table", "extendedcrafting:elite_table", "extendedcrafting:ultimate_table"),
        )
        self.assertEqual(self.adapt({**recipe, "tier": 4})[0][0].options[0], "extendedcrafting:ultimate_table")

    def test_a_tap_keeps_its_log_and_takes_a_bucket(self):
        slots, made = self.adapt(
            {
                "type": "treetap:tap_extract",
                "log": {"item": "a:log"},
                "harvest_item": {"item": "minecraft:bucket"},
                "result": {"item": "odd:latex_bucket"},
            }
        )
        self.assertEqual(self.used(slots), {"minecraft:bucket": 1})
        self.assertEqual(self.kept(slots), {"treetap:tap": 1, "minecraft:bucket": 1, "a:log": 1})
        self.assertEqual(made, [("odd:latex_bucket", 1)])

    def test_a_barrel_uses_up_the_fluid_and_the_item(self):
        slots, made = self.adapt(
            {
                "type": "exnihilosequentia:precipitate",
                "fluid": {"fluid": "odd:latex", "amount": 1000},
                "input": {"item": "a:sulfur"},
                "result": {"item": "odd:latex_block", "count": 1},
            }
        )
        self.assertEqual(self.used(slots), {"fluid:odd:latex": 1000, "a:sulfur": 1})
        self.assertEqual(made, [("odd:latex_block", 1)])
