"""EV controller recipe and quest coverage."""
import importlib
import os
import unittest

from test_hv import HERE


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

    def test_only_the_slow_water_lpic_cut_bootstraps_the_hv_transformer(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "hv_lpic.js")
        with open(path, encoding="utf-8") as file:
            body = file.read()
        self.assertIn("{ id: 'gtceu:cutter/cut_lpic_water' }", body)
        self.assertEqual(body.count("recipe.json.remove('recipeConditions')"), 1)
        self.assertNotIn("cut_lpic_distilled_water", body)
        self.assertNotIn("gtceu:cutter/cut_lpic'", body)
