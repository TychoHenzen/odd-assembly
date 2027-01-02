"""Quest and recipe checks for the EV AE2 network route."""
import importlib
import sys
import types
import unittest
from pathlib import Path

from checks.ev_network import ev_network_recipe_problems
from test_checks_gate_fixtures import tetrahedrite_gate_test_recipe
sys.path.insert(0, str(Path(__file__).parent / "quests"))


def exported_recipe(recipe_id, inputs, outputs):
    return {"id": recipe_id, "json": {"inputs": inputs, "outputs": outputs}}


def item_slot(item):
    return {"content": {"ingredient": {"item": item}}}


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
    recipes.append(tetrahedrite_gate_test_recipe())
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

    def test_network_ports_and_tetrahedrite_batch_support_exact_item_and_fluid_directions(self):
        exports = types.SimpleNamespace(recipes=network_recipes(),
                                        item_tags={"forge:dusts/tetrahedrite": ["gtceu:tetrahedrite_dust"]},
                                        fluid_tags={"forge:oxygen": ["gtceu:oxygen"]})
        self.assertEqual(ev_network_recipe_problems(exports), [])
        data = exports.recipes[-1]["json"]
        data["outputs"]["fluid"] = []
        self.assertEqual(ev_network_recipe_problems(exports), ["the tetrahedrite batch has unexpected outputs"])
        data["outputs"] = tetrahedrite_gate_test_recipe()["json"]["outputs"]
        data["outputs"]["item"][1]["chance"] = 0.1
        self.assertEqual(ev_network_recipe_problems(exports), ["the tetrahedrite batch has unexpected outputs"])
        data["outputs"] = tetrahedrite_gate_test_recipe()["json"]["outputs"]
        data["tickInputs"]["eu"][0]["content"] = 30720
        self.assertEqual(ev_network_recipe_problems(exports), ["the tetrahedrite batch has unexpected tickInputs"])
