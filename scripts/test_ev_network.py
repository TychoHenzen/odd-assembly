"""Quest and recipe checks for the EV AE2 network route."""
import importlib
import subprocess
import sys
import types
import unittest
from pathlib import Path

from checks.ev_network import ev_network_recipe_problems
sys.path.insert(0, str(Path(__file__).parent / "quests"))


def exported_recipe(recipe_id, inputs, outputs):
    return {"id": recipe_id, "json": {"inputs": inputs, "outputs": outputs}}


def item_slot(item):
    return {"content": {"ingredient": {"item": item}}}


def item_tag_slot(tag):
    return {"content": {"ingredient": {"tag": tag}}}


def fluid_slot(fluid_or_tag, key="fluid"):
    return {"content": {"value": [{key: fluid_or_tag}]}}


def network_recipes():
    ports = {
        "me_input_bus": ("ev_input_bus", "import_bus"),
        "me_output_bus": ("ev_output_bus", "export_bus"),
        "me_input_hatch": ("ev_input_hatch", "import_hatch"),
        "me_output_hatch": ("ev_output_hatch", "export_hatch"),
    }
    recipes = [
        exported_recipe(f"gtceu:assembler/me_{recipe_name}",
                        {"item": [item_slot(f"gtceu:{port}")]},
                        {"item": [item_slot(f"gtceu:{kind}")]})
        for kind, (port, recipe_name) in ports.items()
    ]
    recipes.append(exported_recipe(
        "gtceu:electric_blast_furnace/titanium_trifluoride_separation",
        {"item": [item_tag_slot("forge:dusts/titanium_trifluoride")],
         "fluid": [fluid_slot("forge:hydrogen", "tag")]},
        {"item": [item_slot("gtceu:hot_titanium_ingot")],
         "fluid": [fluid_slot("gtceu:hydrofluoric_acid")]}))
    return recipes


class EvNetworkTest(unittest.TestCase):
    def quest(self, module, key):
        quests = importlib.import_module(f"chapters.{module}").QUESTS
        return {entry["key"]: entry for entry in quests}[key]

    def test_ae2_storage_and_crafting_quests_follow_the_ev_recipes(self):
        cell = self.quest("ae2_ev", "cell_64k")
        matrix = self.quest("ae2_ev", "assembler_matrix")
        condenser = self.quest("ae2_ev", "condenser")
        singularity = self.quest("ae2_ev", "singularity")
        self.assertEqual(cell["after"], ["ae2/cell_16k", "ev/ev_hull", "ev/ev_motor_core",
                                         "ev/ev_motor", "ev/ev_mechanism"])
        self.assertEqual(matrix["after"], ["cell_64k", "ae2/autocraft", "ae2/assembler",
                                           "ae2/ex_provider", "condenser"])
        self.assertEqual(condenser["after"], ["cell_64k"])
        self.assertEqual(singularity["after"], ["condenser"])
        counts = {task["item"].removeprefix("expatternprovider:assembler_matrix_"): task["count"]
                  for task in matrix["tasks"] if task["type"] == "item"}
        self.assertEqual(counts, {"frame": 8 + 4 * (3 + 1 + 1), "wall": 2 * (3 + 3 + 1),
                                  "pattern": 1, "crafter": 1, "speed": 1})
        self.assertTrue(any(task["type"] == "checkmark" for task in matrix["tasks"]))
        self.assertIn("5x3x3", " ".join(matrix["text"]))

    def test_me_ports_teach_item_and_fluid_inputs_and_outputs(self):
        ports = self.quest("ev_network", "me_ports")
        self.assertEqual({task["item"] for task in ports["tasks"]},
                         {"gtceu:me_input_bus", "gtceu:me_output_bus",
                          "gtceu:me_input_hatch", "gtceu:me_output_hatch"})
        text = " ".join(ports["text"]).lower()
        for phrase in ("items", "fluids", "input bus", "input hatch", "output bus", "output hatch"):
            self.assertIn(phrase, text)

    def test_ev_milestone_waits_for_each_gate_shop_purchase_and_network_output(self):
        milestone = self.quest("ev_factory", "factory_online")
        dependencies = set(milestone["after"])
        self.assertTrue({
            "ev/void_miner", "ev/ev_mechanism", "ev/ev_casing", "ev/terrasteel",
            "ev/imbued_slates", "ev/ev_motor_core", "ev/assembly_line", "ev/cleanroom",
            "ev_network/me_ports", "ae2_ev/cell_64k", "ae2_ev/assembler_matrix", "ae2_ev/singularity",
            "titanium_exchange",
        } <= dependencies)
        self.assertEqual(milestone["tasks"], [{"type": "custom"}])
        self.assertEqual(len(dependencies), 20)
        receipt = self.quest("ev_factory", "titanium_exchange")
        self.assertEqual(receipt["after"], ["ev/void_miner"])
        self.assertEqual(receipt["tasks"], [{"type": "custom"}])
        self.assertFalse(receipt["repeat"])
        self.assertIn("claim", " ".join(receipt["text"]))
        self.assertTrue(importlib.import_module("chapters.ev_factory").LINEAR)

    def test_native_receipt_and_focused_fixture_contracts(self):
        for name in ("test_ev_factory_binding.cjs", "test_ev_focused.cjs"):
            subprocess.run(["node", "--test", str(Path(__file__).with_name(name))], check=True)

    def test_network_ports_and_titanium_recipe_support_both_item_and_fluid_directions(self):
        exports = types.SimpleNamespace(recipes=network_recipes())
        self.assertEqual(ev_network_recipe_problems(exports), [])
        exports.recipes[-1]["json"]["outputs"]["fluid"] = []
        self.assertEqual(ev_network_recipe_problems(exports), [
            "the titanium batch does not return hydrofluoric acid",
        ])
