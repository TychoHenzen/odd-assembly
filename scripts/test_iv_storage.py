import unittest
from types import SimpleNamespace

from checks.iv_storage import ENDER_ID, FINAL, LARGER, LOWER, SUBSTRATE, iv_storage_problems, sized
from checks.pack import recipe_problems
from checks.rules import Reader
from checks.solver import Solver
from checks.world import ACTIONS, ENDLESS
from test_checks_gate_fixtures import gate_test_pack, recipe, storage_recipes


def problems(recipes):
    return iv_storage_problems(SimpleNamespace(recipes=recipes))


def wither_rules():
    names = {"witch water converts skeletons", "summoning and defeating a Wither"}
    return [Reader(SimpleNamespace()).world_rule(*action) for action in ACTIONS if action[0] in names]


class IVStorageTest(unittest.TestCase):
    def test_exact_native_two_stage_recipe(self):
        self.assertEqual(problems(storage_recipes()), [])

    def test_pack_recipe_check_rejects_missing_timed_storage_recipe(self):
        exports = gate_test_pack()
        self.assertEqual(recipe_problems(exports), [])
        exports.recipes = [recipe for recipe in exports.recipes if recipe["id"] != ENDER_ID]
        self.assertEqual(recipe_problems(exports), [(f"{FINAL} must have exactly one producer, {ENDER_ID}", None)])

    def test_rejects_direct_producer_in_any_export_format(self):
        for item in (SUBSTRATE, FINAL, LARGER):
            for field in ("outputs", "results", "result", "output"):
                self.assertEqual(len(problems(storage_recipes() + [recipe("odd:bypass", {field: item})])), 1)

    def test_assembler_keeps_tier_time_material_quantities_and_output(self):
        for key, value in (("tickInputs", {"eu": [{"content": 1920}]}), ("duration", 399), ("outputs", {}),
                           ("inputs", {}), ("type", "gtceu:chemical_reactor")):
            recipes = storage_recipes()
            recipes[0]["json"][key] = value
            self.assertTrue(problems(recipes), key)

    def test_ender_requires_real_timed_shape_and_substrate(self):
        for key, value in (("craftingTime", 1), ("pattern", ["CS"]), ("result", {"item": FINAL, "count": 2}),
                           ("type", "minecraft:crafting_shaped"), ("key", {"C": {"item": LOWER}})):
            recipes = storage_recipes()
            recipes[1]["json"][key] = value
            self.assertTrue(problems(recipes), key)

    def test_larger_next_tier_cannot_skip_iv(self):
        recipes = storage_recipes()
        recipes[2]["json"]["inputs"]["item"] = [sized("item", LOWER, 3)]
        self.assertTrue(problems(recipes))

    def test_native_mob_route_requires_witch_water_and_soul_sand(self):
        rules = wither_rules()
        self.assertEqual(len(rules), 2)
        water = "fluid:exnihilosequentia:witch_water"
        soil = "minecraft:soul_sand"
        self.assertFalse(Solver(rules, {water: ENDLESS}).reaches("minecraft:nether_star"))
        self.assertFalse(Solver(rules, {soil: ENDLESS}).reaches("minecraft:nether_star"))
        self.assertTrue(Solver(rules, {water: ENDLESS, soil: ENDLESS}).reaches("minecraft:nether_star"))

    def test_native_summon_needs_three_skulls_and_four_soul_sand(self):
        rules = wither_rules()
        skull = "minecraft:wither_skeleton_skull"
        soil = "minecraft:soul_sand"
        for skulls, sand in ((2, 4), (3, 3)):
            self.assertFalse(Solver(rules, {skull: skulls, soil: sand}).reaches("minecraft:nether_star"))
        self.assertTrue(Solver(rules, {skull: 3, soil: 4}).reaches("minecraft:nether_star"))
