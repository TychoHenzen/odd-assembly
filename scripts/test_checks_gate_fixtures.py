"""Fixtures for pack gate smoke tests."""
import types


def gate_test_slot(item):
    return {"content": {"type": "gtceu:sized", "count": 1, "ingredient": {"item": item}}}


def gate_test_recipe(recipe_id, input_item, output_item):
    return {
        "id": recipe_id,
        "json": {
            "inputs": {"item": [gate_test_slot(input_item)]},
            "outputs": {"item": [gate_test_slot(output_item)]}
        }
    }


def gate_test_pack():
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
    for machine in ("chemical_reactor", "large_chemical_reactor"):
        recipes.append(gate_test_recipe(f"gtceu:{machine}/fiber_board", "bloodmagic:demonslate",
                                        "gtceu:fiber_reinforced_circuit_board"))
        recipes.extend(gate_test_recipe(f"gtceu:{machine}/extreme_circuit_board_{fluid}",
                                        "gtceu:fiber_reinforced_circuit_board",
                                        "gtceu:fiber_reinforced_printed_circuit_board")
                       for fluid in ("iron3", "persulfate"))
    return types.SimpleNamespace(items={"a:mesh": 1, "a:pieces": 1}, unwritten_recipes=[],
                                 recipes=recipes, item_tags={})
