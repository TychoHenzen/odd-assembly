"""Checks the recipes for the EV AE2 network route."""
from .recipe_data import recipe_data, recipe_item_names


PORT_RECIPES = {
    "gtceu:me_input_bus": ("gtceu:ev_input_bus", "gtceu:assembler/me_import_bus"),
    "gtceu:me_output_bus": ("gtceu:ev_output_bus", "gtceu:assembler/me_export_bus"),
    "gtceu:me_input_hatch": ("gtceu:ev_input_hatch", "gtceu:assembler/me_import_hatch"),
    "gtceu:me_output_hatch": ("gtceu:ev_output_hatch", "gtceu:assembler/me_export_hatch"),
}
TITANIUM_RECIPE = "gtceu:electric_blast_furnace/titanium_trifluoride_separation"


def ev_network_recipe_problems(exports):
    """Checks the four ME port crafts and the item/fluid titanium batch taught by the EV book."""
    problems = port_recipe_problems(exports)
    recipes = recipes_with_id(exports, TITANIUM_RECIPE)
    if not recipes:
        return problems + ["no titanium trifluoride recipe is available for the EV network batch"]
    return problems + titanium_recipe_problems(recipes[0])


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


def titanium_recipe_problems(recipe):
    data = recipe_data(recipe)
    item_inputs = recipe_item_names(data.get("inputs", {}).get("item", {}))
    fluid_inputs = recipe_fluid_names(data.get("inputs", {}).get("fluid", {}))
    item_outputs = recipe_item_names(data.get("outputs", {}).get("item", {}))
    fluid_outputs = recipe_fluid_names(data.get("outputs", {}).get("fluid", {}))
    checks = (
        ("forge:dusts/titanium_trifluoride" in item_inputs,
         "the titanium batch does not take titanium trifluoride dust"),
        ("forge:hydrogen" in fluid_inputs, "the titanium batch does not take hydrogen"),
        ("gtceu:hot_titanium_ingot" in item_outputs,
         "the titanium batch does not return a hot titanium ingot"),
        ("gtceu:hydrofluoric_acid" in fluid_outputs,
         "the titanium batch does not return hydrofluoric acid"),
    )
    return [message for valid, message in checks if not valid]


def recipes_with_id(exports, recipe_id):
    return [recipe for recipe in exports.recipes if recipe["id"] == recipe_id]


def recipe_fluid_names(value):
    """Returns the fluid IDs and tags named in an exported fluid slot."""
    if isinstance(value, list):
        return set().union(*(recipe_fluid_names(child) for child in value))
    if not isinstance(value, dict):
        return set()
    names = direct_fluid_names(value)
    children = value.values()
    return names.union(*(recipe_fluid_names(child) for child in children))


def direct_fluid_names(value):
    return {value[key] for key in ("fluid", "tag") if isinstance(value.get(key), str)}
