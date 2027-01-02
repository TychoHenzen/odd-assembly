"""Checks the recipes for the EV AE2 network route."""
from .recipe_data import recipe_data, recipe_item_names


PORT_RECIPES = {
    "gtceu:me_input_bus": ("gtceu:ev_input_bus", "gtceu:assembler/me_import_bus"),
    "gtceu:me_output_bus": ("gtceu:ev_output_bus", "gtceu:assembler/me_export_bus"),
    "gtceu:me_input_hatch": ("gtceu:ev_input_hatch", "gtceu:assembler/me_import_hatch"),
    "gtceu:me_output_hatch": ("gtceu:ev_output_hatch", "gtceu:assembler/me_export_hatch"),
}
BATCH_RECIPE = "gtceu:electric_blast_furnace/tetrahedrite_metallurgy"


def ev_network_recipe_problems(exports):
    """Checks ME ports and the exact deterministic native batch taught by the EV book."""
    problems = port_recipe_problems(exports)
    recipes = recipes_with_id(exports, BATCH_RECIPE)
    if len(recipes) != 1:
        return problems + ["the EV network requires exactly one native tetrahedrite metallurgy recipe"]
    return problems + tetrahedrite_recipe_problems(recipes[0]) + batch_tag_problems(exports)


def port_recipe_problems(exports):
    problems = []
    for output, (ev_port, recipe_id) in PORT_RECIPES.items():
        recipes = recipes_with_id(exports, recipe_id)
        if not recipes:
            problems.append(f"no recipe makes {output} from its EV port")
            continue
        problems.extend(port_recipe_mismatches(recipes[0], output, ev_port))
    return problems


def port_recipe_mismatches(recipe, output, ev_port):
    data = recipe_data(recipe)
    inputs = recipe_item_names(data.get("inputs", {}).get("item", {}))
    outputs = recipe_item_names(data.get("outputs", {}).get("item", {}))
    recipe_id = recipe["id"]
    problems = []
    if output not in outputs:
        problems.append(f"the ME port recipe {recipe_id} does not make {output}")
    if ev_port not in inputs:
        problems.append(f"the ME port recipe {recipe_id} does not take {ev_port}")
    return problems


def batch_item(key, count, kind="item"):
    return {"content": {"type": "gtceu:sized", "count": count, "ingredient": {kind: key}}}


def batch_fluid(key, amount, kind="fluid"):
    return {"content": {"amount": amount, "value": [{kind: key}]}}


def tetrahedrite_recipe_problems(recipe):
    data = recipe_data(recipe)
    expected = {
        "type": "gtceu:electric_blast_furnace",
        "category": "gtceu:electric_blast_furnace",
        "duration": 120,
        "data": {"ebf_temp": 1200},
        "tickInputs": {"eu": [{"content": 120}]},
        "inputs": {
            "item": [batch_item("forge:dusts/tetrahedrite", 1, "tag")],
            "fluid": [batch_fluid("forge:oxygen", 3000, "tag")],
        },
        "outputs": {
            "item": [batch_item("gtceu:cupric_oxide_dust", 1),
                     batch_item("gtceu:tiny_antimony_trioxide_dust", 3)],
            "fluid": [batch_fluid("gtceu:sulfur_dioxide", 2000)],
        },
    }
    return [f"the tetrahedrite batch has unexpected {key}" for key in sorted(expected.keys() | data.keys())
            if key not in expected or key not in data or data[key] != expected[key]]


def batch_tag_problems(exports):
    checks = (
        (exports.item_tags, "forge:dusts/tetrahedrite", "gtceu:tetrahedrite_dust"),
        (exports.fluid_tags, "forge:oxygen", "gtceu:oxygen"),
    )
    return [f"the tetrahedrite batch tag {tag} must name only {key}"
            for tags, tag, key in checks if set(tags.get(tag, ())) != {key}]


def recipes_with_id(exports, recipe_id):
    return [recipe for recipe in exports.recipes if recipe["id"] == recipe_id]
