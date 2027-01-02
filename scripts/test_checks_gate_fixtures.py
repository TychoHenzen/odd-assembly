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
    recipes = base_gate_test_recipes()
    recipes.extend(ev_port_gate_test_recipes())
    recipes.extend(iv_board_gate_test_recipes())
    recipes.append(titanium_gate_test_recipe())
    return types.SimpleNamespace(items={"a:mesh": 1, "a:pieces": 1}, unwritten_recipes=[],
                                 recipes=recipes, item_tags={})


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


def titanium_gate_test_recipe():
    return {
        "id": "gtceu:electric_blast_furnace/titanium_trifluoride_separation",
        "json": {
            "inputs": {
                "item": [{"content": {"ingredient": {"tag": "forge:dusts/titanium_trifluoride"}}}],
                "fluid": [{"content": {"value": [{"tag": "forge:hydrogen"}]}}]
            },
            "outputs": {
                "item": [{"content": {"ingredient": {"item": "gtceu:hot_titanium_ingot"}}}],
                "fluid": [{"content": {"value": [{"fluid": "gtceu:hydrofluoric_acid"}]}}]
            }
        }
    }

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
