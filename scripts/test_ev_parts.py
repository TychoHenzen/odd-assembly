"""Tests for EV recipe gates and quest progression."""
import importlib
import os
import types
import unittest

from checks.ev import ev_motor_core_problems, ev_terrasteel_problems
from test_hv import HERE
from test_recipe_data import item_recipe


class EvPartsTest(unittest.TestCase):
    def ev_recipe(self, part, items):
        return item_recipe(f"gtceu:assembler/ev_{part}", f"gtceu:ev_{part}", items)

    def test_every_ev_emitter_and_sensor_recipe_takes_terrasteel(self):
        recipes = [
            self.ev_recipe("emitter", ("botania:terrasteel_ingot", "gtceu:ev_circuit")),
            self.ev_recipe("sensor", ("botania:terrasteel_ingot", "gtceu:ev_circuit")),
        ]
        self.assertEqual(ev_terrasteel_problems(types.SimpleNamespace(recipes=recipes)), [])

    def test_rejects_an_ev_recipe_without_terrasteel(self):
        recipes = [
            self.ev_recipe("emitter", ("gtceu:ev_circuit",)),
            self.ev_recipe("sensor", ("botania:terrasteel_ingot",)),
        ]
        self.assertEqual(ev_terrasteel_problems(types.SimpleNamespace(recipes=recipes)), [
            "the EV emitter recipe gtceu:assembler/ev_emitter does not take Terrasteel",
        ])

    def test_requires_an_ev_emitter_and_sensor_recipe(self):
        self.assertEqual(ev_terrasteel_problems(types.SimpleNamespace(recipes=[])), [
            "no recipe makes an EV emitter",
            "no recipe makes an EV sensor",
        ])

    def test_every_ev_motor_recipe_takes_the_field_made_core(self):
        recipes = [item_recipe("gtceu:assembler/ev_electric_motor", "gtceu:ev_electric_motor",
                               ("odd:ev_motor_core", "gtceu:ev_circuit")),
                   item_recipe("odd:second_ev_motor", "gtceu:ev_electric_motor",
                               ("odd:ev_motor_core", "gtceu:titanium_rod"))]
        self.assertEqual(ev_motor_core_problems(types.SimpleNamespace(recipes=recipes)), [])

    def test_rejects_an_ev_motor_recipe_that_bypasses_the_field(self):
        recipes = [item_recipe("gtceu:assembler/ev_electric_motor", "gtceu:ev_electric_motor",
                               ("gtceu:ev_circuit",))]
        self.assertEqual(ev_motor_core_problems(types.SimpleNamespace(recipes=recipes)), [
            "the EV motor recipe gtceu:assembler/ev_electric_motor does not take an EV motor core",
        ])

    def test_requires_an_ev_motor_recipe(self):
        self.assertEqual(ev_motor_core_problems(types.SimpleNamespace(recipes=[])), [
            "no recipe makes an EV electric motor",
        ])

    def test_ev_motor_script_removes_every_bypass_and_builds_from_the_field_core(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "ev_motor.js")
        with open(path, encoding="utf-8") as file:
            script = file.read()
        self.assertIn("event.remove({ output: 'gtceu:ev_electric_motor' })", script)
        self.assertIn(".itemInputs('odd:ev_motor_core'", script)
        self.assertIn("4x gtceu:platinum_single_cable", script)
        self.assertIn(".EUt(480)", script)
        self.assertIn("{ id: 'gtceu:circuit_assembler/workstation_ev' }", script)
        self.assertIn("recipe.json.remove('recipeConditions')", script)
        self.assertNotIn("workstation_ev_soldering_alloy", script)
        self.assertIn("#gtceu:circuits/ev", script)
        self.assertIn(".itemOutputs('gtceu:ev_electric_motor')", script)

    def test_ev_quests_explain_the_plate_and_altar_automation_before_parts(self):
        quests = {entry["key"]: entry for entry in importlib.import_module("chapters.ev").QUESTS}
        terrasteel = quests["terrasteel"]
        imbued_slates = quests["imbued_slates"]
        epoxy_board = quests["epoxy_board"]
        emitters = quests["emitters_and_sensors"]
        self.assertIn("botania/rune_turtle", terrasteel["after"])
        self.assertIn("blood/well", imbued_slates["after"])
        self.assertTrue(imbued_slates["optional"])
        self.assertIn("terrasteel", epoxy_board["after"])
        self.assertIn("imbued_slates", epoxy_board["after"])
        self.assertIn("ev_motor", epoxy_board["after"])
        self.assertIn("ev_mechanism", epoxy_board["after"])
        self.assertEqual(epoxy_board["tasks"][0]["item"], "gtceu:epoxy_circuit_board")
        printed_board = quests["printed_epoxy_board"]
        self.assertEqual(printed_board["tasks"][0]["item"], "gtceu:epoxy_printed_circuit_board")
        self.assertEqual(printed_board["after"], ["epoxy_board"])
        self.assertIn("printed_epoxy_board", emitters["after"])
        self.assertIn("terrasteel", emitters["after"])
        self.assertIn("terrestrial agglomeration plate", " ".join(terrasteel["text"]).lower())
        self.assertIn("open crate", " ".join(terrasteel["text"]).lower())
        self.assertIn("hopperhock", " ".join(terrasteel["text"]).lower())
        self.assertIn("pipes", " ".join(imbued_slates["text"]).lower())
        self.assertIn("life essence", " ".join(imbued_slates["text"]).lower())
        with open(os.path.join(os.path.dirname(HERE), "config", "ftbquests", "quests", "chapters", "ev.snbt"),
                  encoding="utf-8") as file:
            chapter = file.read()
        self.assertIn('item: "gtceu:epoxy_circuit_board"', chapter)
