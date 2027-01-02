"""Fixtures for pack gate smoke tests."""
import types

from checks.rules import Rule, Slot, need


def gate_test_recipe(recipe_id, input_item, output_item):
    return {
        "id": recipe_id,
        "json": {
            "inputs": {"item": [sized_slot("item", input_item, 1)]},
            "outputs": {"item": [sized_slot("item", output_item, 1)]}
        }
    }


def gate_test_pack():
    recipes = base_gate_test_recipes()
    recipes.extend(ev_port_gate_test_recipes())
    recipes.extend(iv_board_gate_test_recipes())
    recipes.append(tetrahedrite_gate_test_recipe())
    return types.SimpleNamespace(items={"a:mesh": 1, "a:pieces": 1}, unwritten_recipes=[],
                                 recipes=recipes, item_tags={"forge:dusts/tetrahedrite": ["gtceu:tetrahedrite_dust"]},
                                 fluid_tags={"forge:oxygen": ["gtceu:oxygen"]})


def base_gate_test_recipes():
    recipes = [
        gate_test_recipe("gtceu:chemical_reactor/plastic_printed_circuit_board",
                         "gtceu:plastic_circuit_board", "gtceu:plastic_printed_circuit_board"),
        gate_test_recipe("gtceu:assembler/epoxy_board", "bloodmagic:infusedslate", "gtceu:epoxy_circuit_board"),
        gate_test_recipe("gtceu:chemical_reactor/epoxy_printed_circuit_board",
                         "gtceu:epoxy_circuit_board", "gtceu:epoxy_printed_circuit_board")
    ]
    recipes.extend(gate_test_recipe(f"gtceu:assembler/ev_{part}", "botania:terrasteel_ingot",
                                    f"gtceu:ev_{part}") for part in ("emitter", "sensor"))
    recipes.append(gate_test_recipe("gtceu:assembler/ev_electric_motor", "odd:ev_motor_core",
                                    "gtceu:ev_electric_motor"))
    return recipes


def ev_port_gate_test_recipes():
    recipes = []
    for kind, source, recipe in (
            ("input_bus", "ev_input_bus", "import_bus"),
            ("output_bus", "ev_output_bus", "export_bus"),
            ("input_hatch", "ev_input_hatch", "import_hatch"),
            ("output_hatch", "ev_output_hatch", "export_hatch")):
        recipes.append(gate_test_recipe(f"gtceu:assembler/me_{recipe}", f"gtceu:{source}",
                                        f"gtceu:me_{kind}"))
    return recipes


def tetrahedrite_gate_test_recipe():
    return {
        "id": "gtceu:electric_blast_furnace/tetrahedrite_metallurgy",
        "json": {
            "type": "gtceu:electric_blast_furnace", "duration": 120,
            "category": "gtceu:electric_blast_furnace",
            "data": {"ebf_temp": 1200}, "tickInputs": {"eu": [{"content": 120}]},
            "inputs": {
                "item": [sized_slot("tag", "forge:dusts/tetrahedrite", 1)],
                "fluid": [{"content": {"amount": 3000, "value": [{"tag": "forge:oxygen"}]}}]
            },
            "outputs": {
                "item": [sized_slot("item", "gtceu:cupric_oxide_dust", 1),
                         sized_slot("item", "gtceu:tiny_antimony_trioxide_dust", 3)],
                "fluid": [{"content": {"amount": 2000, "value": [{"fluid": "gtceu:sulfur_dioxide"}]}}]
            }
        }
    }


def sized_slot(kind, key, count):
    return {"content": {"type": "gtceu:sized", "count": count, "ingredient": {kind: key}}}


def iv_board_gate_test_recipes():
    recipes = []
    for machine in ("chemical_reactor", "large_chemical_reactor"):
        recipes.append(gate_test_recipe(f"gtceu:{machine}/fiber_board", "bloodmagic:demonslate",
                                        "gtceu:fiber_reinforced_circuit_board"))
        recipes.extend(gate_test_recipe(f"gtceu:{machine}/extreme_circuit_board_{fluid}",
                                        "gtceu:fiber_reinforced_circuit_board",
                                        "gtceu:fiber_reinforced_printed_circuit_board")
                       for fluid in ("iron3", "persulfate"))
    return recipes

def tetrahedrite_gate_test_rules():
    return [
        Rule("test earlier mining", [need("a:log")], [("gtceu:tetrahedrite_dust", 1)]),
        Rule("test earlier electrolysis", [need("a:log")], [("fluid:gtceu:oxygen", 3000)]),
        Rule("test earlier furnace", [need("a:log")], [("@run:gtceu:electric_blast_furnace:2:-1", 1)]),
        Rule("gtceu:electric_blast_furnace/tetrahedrite_metallurgy", [
            Slot(("gtceu:tetrahedrite_dust",), 1, True),
            Slot(("fluid:gtceu:oxygen",), 3000, True),
            need("@run:gtceu:electric_blast_furnace:2:-1"),
        ], [("gtceu:cupric_oxide_dust", 1), ("gtceu:tiny_antimony_trioxide_dust", 3),
            ("fluid:gtceu:sulfur_dioxide", 2000)]),
    ]
