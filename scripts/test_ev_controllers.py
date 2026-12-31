"""EV controller recipe and quest coverage."""
import importlib
import json
import os
import unittest

from test_hv import HERE

EXPORT = os.path.join(os.path.dirname(HERE), ".run", "server", "kubejs", "exported", "recipes.json")
OUTPUTS = {"result", "results", "output", "outputs", "resultItem"}
INPUTS = {"inputs", "ingredients", "ingredient", "key", "recipeConditions"}


def item_paths(value, path=()):
    if isinstance(value, dict):
        for key, entry in value.items():
            yield from item_paths(entry, path + (key,))
        return
    if isinstance(value, list):
        for index, entry in enumerate(value):
            yield from item_paths(entry, path + (str(index),))
        return
    yield path, value


def is_output(path):
    return path[0] not in INPUTS and (path[-1] in {"item", "id"} or path[0] in OUTPUTS)


def matching_outputs(data, target):
    return [path for path, value in item_paths(data) if value == target and is_output(path)]


def controller_results(recipes, target):
    hits = []
    for recipe in recipes:
        data = recipe["json"]
        if target not in json.dumps(data):
            continue
        for path in matching_outputs(data, target):
            hits.append((recipe["id"], recipe["type"], path, data.get("tier")))
    return hits


class EvControllersTest(unittest.TestCase):
    def test_ev_quests_teach_the_layered_field_and_elite_controller_gates(self):
        quests = {entry["key"]: entry for entry in importlib.import_module("chapters.ev").QUESTS}
        core = quests["ev_motor_core"]
        motor = quests["ev_motor"]
        elite = quests["elite_table"]
        assembly = quests["assembly_line"]
        cleanroom = quests["cleanroom"]
        self.assertEqual(core["after"], ["ev_hull", "hv/field_catalyst"])
        self.assertIn("field ev_motor_core 2", " ".join(core["text"]))
        self.assertIn("player online", " ".join(core["text"]))
        self.assertIn("ev_motor_core", motor["after"])
        self.assertIn("assembly line controller", elite["text"][0])
        self.assertIn("cleanroom", elite["text"][0])
        self.assertIn("elite_table", assembly["after"])
        self.assertIn("elite_table", cleanroom["after"])
        self.assertIn("elite auto table", " ".join(elite["text"]).lower())
        self.assertIn("applied extended crafting assembler", " ".join(elite["text"]).lower())

    def test_elite_controller_recipes_are_removed_from_other_routes_and_use_the_table(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "extended_crafting.js")
        with open(path, encoding="utf-8") as file:
            script = file.read()
        self.assertIn("event.remove({ output: 'gtceu:assembly_line' })", script)
        self.assertIn("event.remove({ output: 'gtceu:cleanroom' })", script)
        before_cleanroom = script.split("event.remove({ output: 'gtceu:cleanroom' })", 1)[0]
        assembly = before_cleanroom.split("big('ev_assembly_line'", 1)[1]
        cleanroom = script.split("big('ev_cleanroom'", 1)[1].split("\n})", 1)[0]
        self.assertIn("item: 'gtceu:assembly_line'", assembly)
        self.assertIn("item: 'gtceu:cleanroom'", cleanroom)
        self.assertIn("}, 3)", assembly)
        self.assertIn("}, 3)", cleanroom)
        for controller in (assembly, cleanroom):
            self.assertIn("{ tag: 'gtceu:circuits/ev' }", controller)

    @unittest.skipUnless(os.path.isfile(EXPORT), "requires exact hosted recipe export")
    def test_only_elite_table_has_controller_recipe_outputs(self):
        with open(EXPORT, encoding="utf-8") as file:
            recipes = json.load(file)["recipes"]
        for name in ("assembly_line", "cleanroom"):
            expected = (f"odd:extended_crafting/ev_{name}", "extendedcrafting:shaped_table", ("result", "item"), 3)
            self.assertEqual(controller_results(recipes, f"gtceu:{name}"), [expected])

    def test_only_the_slow_water_lpic_cut_bootstraps_the_hv_transformer(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "hv_lpic.js")
        with open(path, encoding="utf-8") as file:
            body = file.read()
        self.assertIn("{ id: 'gtceu:cutter/cut_lpic_water' }", body)
        self.assertEqual(body.count("recipe.json.remove('recipeConditions')"), 1)
        self.assertNotIn("cut_lpic_distilled_water", body)
        self.assertNotIn("gtceu:cutter/cut_lpic'", body)
