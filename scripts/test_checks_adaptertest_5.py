# ruff: noqa: F401,F811
from test_checks_shared import need, unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart5(AdapterTestFixture, unittest.TestCase):
    def test_lychee_reads_blocks_and_nested_actions(self):
        slots, made = self.adapt(
            {
                "type": "lychee:block_crushing",
                "item_in": [{"item": "a:dirt"}],
                "landing_block": "#a:logs",
                "post": [
                    {"type": "drop_item", "item": "a:stone", "count": 3},
                    {
                        "type": "random",
                        "entries": [{"type": "place", "block": "a:wire"}, {"type": "place", "block": "*"}],
                    },
                    {"type": "hurt", "damage": 1},
                ],
            }
        )
        self.assertEqual(self.used(slots), {"a:dirt": 1})
        self.assertEqual(self.kept(slots), {"minecraft:anvil": 1, "a:oak": 1})
        self.assertEqual(made, [("a:stone", 3), ("a:dust", 1)])
        slots, _ = self.adapt(
            {
                "type": "lychee:item_exploding",
                "item_in": {"item": "a:dirt"},
                "post": {"type": "drop_item", "item": "a:stone"},
            }
        )
        self.assertIn(need("minecraft:tnt", "gtceu:powderbarrel"), slots)

    def test_ae2_items_change_in_water_or_in_an_explosion(self):
        recipe = {"type": "ae2:transform", "ingredients": [{"item": "a:dirt"}], "result": {"item": "a:gem"}}
        slots, made = self.adapt(recipe)
        self.assertEqual(
            (self.kept(slots), self.used(slots), made), ({"fluid:minecraft:water": 1}, {"a:dirt": 1}, [("a:gem", 1)])
        )
        slots, _ = self.adapt({**recipe, "circumstance": {"type": "explosion"}})
        self.assertIn("minecraft:tnt", self.kept(slots))

    def test_the_reaction_chamber_reads_amounts_and_fluids(self):
        slots, made = self.adapt(
            {
                "type": "advanced_ae:reaction",
                "fluid": {"fluidStack": {"Amount": 100, "FluidName": "a:water"}},
                "input_items": [{"amount": 4, "ingredient": {"item": "a:dirt"}}],
                "output": {"#": 1000, "#c": "ae2:f", "id": "a:slime"},
            }
        )
        self.assertEqual(self.used(slots), {"a:dirt": 4})
        self.assertIn("fluid:a:water", self.kept(slots))
        self.assertEqual(made, [("fluid:a:slime", 1000)])

    def test_a_difference_leaves_out_what_it_subtracts(self):
        slots, _ = self.adapt(
            {
                "type": "ae2:charger",
                "result": {"item": "a:gem"},
                "ingredient": {
                    "type": "forge:difference",
                    "base": {"tag": "a:rocks"},
                    "subtracted": {"item": "a:stone"},
                },
            }
        )
        self.assertEqual(self.used(slots), {"a:slate": 1})
