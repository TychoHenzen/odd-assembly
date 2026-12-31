# ruff: noqa: F401,F811
from test_checks_shared import Reader, UnknownIngredient, exports, lychee, need, types, unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart2(AdapterTestFixture, unittest.TestCase):
    def test_random_drops_count_by_their_odds(self):
        recipe = {
            "type": "lychee:block_crushing",
            "post": {
                "type": "random",
                "rolls": {"min": 1, "max": 2},
                "entries": [
                    {"type": "drop_item", "item": "a:iron", "weight": 3},
                    {"type": "drop_item", "item": "a:tin", "weight": 1},
                ],
            },
        }
        exports = types.SimpleNamespace(
            items=set(), fluids=set(), block_items={}, item_tags={}, fluid_tags={}, block_tags={}
        )
        lost = lychee.missed(recipe, Reader(exports))
        self.assertAlmostEqual(lost["a:iron"], 1 - 1.5 * 0.75)
        self.assertAlmostEqual(lost["a:tin"], 1 - 1.5 * 0.25)

    def test_an_empty_block_predicate_is_an_error(self):
        # LycheeJS writes this when a script gives it a plain string.
        with self.assertRaises(UnknownIngredient):
            self.adapt({**self.DIP, "block_in": {}})

    def test_haunting_needs_soul_fire(self):
        slots, _ = self.adapt(
            {"type": "create:haunting", "ingredients": [{"item": "a:dirt"}], "results": [{"item": "a:stone"}]}
        )
        self.assertIn(need("minecraft:soul_campfire", "minecraft:soul_sand", "minecraft:soul_soil"), slots)

    def test_a_deployer_can_keep_its_tool(self):
        recipe = {
            "type": "create:deploying",
            "ingredients": [{"item": "a:dirt"}, {"item": "a:axe"}],
            "results": [{"item": "a:stone"}],
        }
        self.assertEqual(self.used(self.adapt(recipe)[0]), {"a:dirt": 1, "a:axe": 1})
        slots, _ = self.adapt({**recipe, "keepHeldItem": True})
        self.assertEqual(self.used(slots), {"a:dirt": 1})
        self.assertIn("a:axe", self.kept(slots))

    def test_mechanical_crafting_needs_a_crafter_for_each_cell(self):
        slots, made = self.adapt(
            {
                "type": "create:mechanical_crafting",
                "pattern": ["XXXX", " Y  "],
                "key": {"X": {"item": "a:dirt"}, "Y": {"item": "a:stone"}},
                "result": {"item": "a:wheel"},
            }
        )
        self.assertEqual(self.kept(slots)["create:mechanical_crafter"], 5)
        self.assertEqual(made, [("a:wheel", 1)])
