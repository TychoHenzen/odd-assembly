"""Tests for HV production lines and their progression gates."""
import importlib
import os
import types
import unittest

import check_pack
from test_hv import HERE


class HvPartsTest(unittest.TestCase):
    def quest(self, key):
        return next(entry for entry in importlib.import_module("chapters.hv").QUESTS if entry["key"] == key)

    def needs(self, key):
        return [task["item"] for task in self.quest(key)["tasks"] if task["type"] == "item"]

    def ev_recipe(self, part, items):
        return {
            "id": f"gtceu:assembler/ev_{part}",
            "json": {
                "inputs": {"item": [
                    {"content": {"type": "gtceu:sized", "count": 1, "ingredient": {"item": item}}}
                    for item in items]},
                "outputs": {"item": [
                    {"content": {"type": "gtceu:sized", "count": 1,
                                 "ingredient": {"item": f"gtceu:ev_{part}"}}}]}
            }
        }

    def test_every_ev_emitter_and_sensor_recipe_takes_terrasteel(self):
        recipes = [
            self.ev_recipe("emitter", ("botania:terrasteel_ingot", "gtceu:ev_circuit")),
            self.ev_recipe("sensor", ("botania:terrasteel_ingot", "gtceu:ev_circuit")),
        ]
        self.assertEqual(check_pack.ev_terrasteel_problems(types.SimpleNamespace(recipes=recipes)), [])

    def test_rejects_ev_emitter_or_sensor_recipes_without_terrasteel(self):
        recipes = [
            self.ev_recipe("emitter", ("gtceu:ev_circuit",)),
            self.ev_recipe("sensor", ("botania:terrasteel_ingot",)),
        ]
        self.assertEqual(check_pack.ev_terrasteel_problems(types.SimpleNamespace(recipes=recipes)), [
            "the EV emitter recipe gtceu:assembler/ev_emitter does not take Terrasteel",
        ])

    def test_requires_an_ev_emitter_and_sensor_recipe(self):
        self.assertEqual(check_pack.ev_terrasteel_problems(types.SimpleNamespace(recipes=[])), [
            "no recipe makes an EV emitter",
            "no recipe makes an EV sensor",
        ])

    def test_hv_parts_have_quests_that_explain_their_automation(self):
        emitter = self.quest("hv_emitter")
        board = self.quest("plastic_board")
        cable = self.quest("gold_cable")
        self.assertEqual(self.needs("hv_emitter"), ["gtceu:hv_emitter"])
        self.assertEqual(self.needs("plastic_board"), ["gtceu:plastic_circuit_board"])
        self.assertEqual(self.needs("gold_cable"), ["gtceu:gold_single_cable"])
        self.assertIn("botania/rune_turtle", emitter["after"])
        self.assertIn("blood/third_tier", emitter["after"])
        self.assertIn("mv/mv_circuit_assembler", emitter["after"])
        self.assertIn("plastic_board", emitter["after"])
        self.assertIn("plastic_board", self.quest("hv_field_generator")["after"])
        self.assertIn("mv/polyethylene", board["after"])
        self.assertIn("mv/polyethylene", cable["after"])
        self.assertIn("turtle program runes", " ".join(emitter["text"]))
        self.assertIn("seasonal runes", " ".join(emitter["text"]))
        self.assertIn("pipes", " ".join(emitter["text"]))
        self.assertIn("pipes", " ".join(board["text"]))
        self.assertIn("turtle running dip gold", " ".join(cable["text"]))
        self.assertIn("Create spout", " ".join(cable["text"]))

    def test_gold_cable_is_made_only_by_the_polyethylene_pool(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "server_scripts", "lychee.js"), encoding="utf-8") as file:
            lychee = file.read()
        with open(os.path.join(root, "kubejs", "data", "computercraft", "lua", "rom", "programs",
                               "turtle", "dip.lua"), encoding="utf-8") as file:
            turtle = file.read()
        self.assertIn("event.remove({ output: 'gtceu:gold_single_cable' })", lychee)
        self.assertIn("dip('dip_gold_cable'", lychee)
        self.assertIn("'gtceu:gold_single_wire'", lychee)
        self.assertIn("'odd:polyethylene'", lychee)
        self.assertIn("lycheeDrain(8)", lychee)
        self.assertIn("gtceu:polyethylene_bucket", lychee)
        self.assertIn("gold = { input = \"gtceu:gold_single_wire\"", turtle)
        self.assertIn("pool = \"odd:polyethylene\"", turtle)
        self.assertIn("product = \"gtceu:gold_single_cable\"", turtle)

    def test_hv_hull_and_mechanism_still_use_gold_cable(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "server_scripts", "botania.js"), encoding="utf-8") as file:
            botania = file.read()
        with open(os.path.join(root, "kubejs", "server_scripts", "create.js"), encoding="utf-8") as file:
            create = file.read()
        self.assertIn("gtceu:gold_single_cable", botania)
        self.assertIn("mechanism('hv', 'stainless_steel', 'steel', 'gold', 3)", create)
        self.assertNotIn("gtceu:hv_machine_hull", "\n".join(
            line for line in (botania + create).splitlines() if "event.remove" in line))

    def test_ev_emitters_and_sensors_require_terrasteel(self):
        with open(os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "botania.js"),
                  encoding="utf-8") as file:
            script = file.read()
        for part in ("emitter", "sensor"):
            output = f"gtceu:ev_{part}"
            self.assertIn(f"event.remove({{ output: '{output}' }})", script)
            recipe_start = script.index(f"gtceu.assembler('odd:ev_{part}')")
            recipe_end = script.index(".itemOutputs", recipe_start)
            recipe = script[recipe_start:recipe_end]
            self.assertIn("'botania:terrasteel_ingot'", recipe)

    def test_ev_quests_explain_the_plate_and_altar_automation_before_parts(self):
        quests = {entry["key"]: entry for entry in importlib.import_module("chapters.ev").QUESTS}
        terrasteel = quests["terrasteel"]
        imbued_slates = quests["imbued_slates"]
        epoxy_board = quests["epoxy_board"]
        emitters = quests["emitters_and_sensors"]
        self.assertIn("botania/rune_turtle", terrasteel["after"])
        self.assertIn("blood/well", imbued_slates["after"])
        self.assertIn("terrasteel", epoxy_board["after"])
        self.assertIn("imbued_slates", epoxy_board["after"])
        self.assertIn("epoxy_board", emitters["after"])
        self.assertIn("terrasteel", emitters["after"])
        self.assertIn("terrestrial agglomeration plate", " ".join(terrasteel["text"]).lower())
        self.assertIn("open crate", " ".join(terrasteel["text"]).lower())
        self.assertIn("hopperhock", " ".join(terrasteel["text"]).lower())
        self.assertIn("pipes", " ".join(imbued_slates["text"]).lower())
        self.assertIn("life essence", " ".join(imbued_slates["text"]).lower())
