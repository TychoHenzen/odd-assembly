"""Recipe requirements for the Extreme Voltage progression."""
from itertools import chain

from .recipe_data import recipe_data, recipe_item_names, recipes_with_output


def plastic_etching_problems(exports):
    """Checks the final GregTech recipes that turn plastic boards into printed boards."""
    printed_board = "gtceu:plastic_printed_circuit_board"
    bare_board = "gtceu:plastic_circuit_board"
    recipes = recipes_with_output(exports.recipes, printed_board)
    if not recipes:
        return ["no recipe etches a plastic board into a plastic printed board"]

    return list(chain.from_iterable(
        plastic_etching_recipe_problems(recipe, bare_board) for recipe in recipes
    ))


def epoxy_board_problems(exports):
    """Checks that imbued slates are charged once, when bare epoxy boards are made."""
    return bare_epoxy_board_problems(exports.recipes) + printed_epoxy_board_problems(exports.recipes)


def bare_epoxy_board_problems(recipes):
    bare_board = "gtceu:epoxy_circuit_board"
    infused_slate = "bloodmagic:infusedslate"
    bare_recipes = recipes_with_output(recipes, bare_board)
    problems = []
    if not bare_recipes:
        problems.append("no recipe makes a bare epoxy circuit board")
    for recipe in bare_recipes:
        inputs = recipe_item_names(recipe_data(recipe).get("inputs", {}))
        if infused_slate not in inputs:
            problems.append(f"the bare epoxy board recipe {recipe['id']} does not take an imbued slate")
    return problems
def printed_epoxy_board_problems(recipes):
    bare_board = "gtceu:epoxy_circuit_board"
    printed_recipes = recipes_with_output(recipes, "gtceu:epoxy_printed_circuit_board")
    if not printed_recipes:
        return ["no recipe etches an epoxy board into a printed epoxy board"]
    return list(chain.from_iterable(printed_epoxy_recipe_problems(recipe, bare_board) for recipe in printed_recipes))


def printed_epoxy_recipe_problems(recipe, bare_board):
    inputs = recipe_item_names(recipe_data(recipe).get("inputs", {}))
    problems = []
    if bare_board not in inputs:
        problems.append(f"the printed epoxy board recipe {recipe['id']} does not take a bare epoxy board")
    if any("slate" in name for name in inputs):
        problems.append(f"the printed epoxy board recipe {recipe['id']} takes a slate")
    return problems


def ev_terrasteel_problems(exports):
    """Checks every EV emitter and sensor recipe for its Terrasteel gate."""
    problems = []
    terrasteel = "botania:terrasteel_ingot"
    for part in ("emitter", "sensor"):
        output = f"gtceu:ev_{part}"
        recipes = recipes_with_output(exports.recipes, output)
        if not recipes:
            problems.append(f"no recipe makes an EV {part}")
        for recipe in recipes:
            if terrasteel not in recipe_item_names(recipe_data(recipe).get("inputs", {})):
                problems.append(f"the EV {part} recipe {recipe['id']} does not take Terrasteel")
    return problems


def ev_motor_core_problems(exports):
    """Checks that every EV motor recipe consumes the field-made motor core."""
    core = "odd:ev_motor_core"
    recipes = recipes_with_output(exports.recipes, "gtceu:ev_electric_motor")
    if not recipes:
        return ["no recipe makes an EV electric motor"]
    return [f"the EV motor recipe {recipe['id']} does not take an EV motor core"
            for recipe in recipes if core not in recipe_item_names(recipe_data(recipe).get("inputs", {}))]


def ev_network_recipe_problems(exports):
    """Checks the four ME port crafts and the item/fluid titanium batch taught by the EV book."""
    problems = []
    ports = {
        "gtceu:me_input_bus": ("gtceu:ev_input_bus", "gtceu:assembler/me_import_bus"),
        "gtceu:me_output_bus": ("gtceu:ev_output_bus", "gtceu:assembler/me_export_bus"),
        "gtceu:me_input_hatch": ("gtceu:ev_input_hatch", "gtceu:assembler/me_import_hatch"),
        "gtceu:me_output_hatch": ("gtceu:ev_output_hatch", "gtceu:assembler/me_export_hatch"),
    }
    for output, (ev_port, recipe_id) in ports.items():
        recipes = [recipe for recipe in exports.recipes if recipe["id"] == recipe_id]
        if not recipes:
            problems.append(f"no recipe makes {output} from its EV port")
            continue
        recipe = recipes[0]
        inputs = recipe_item_names(recipe_data(recipe).get("inputs", {}).get("item", {}))
        if output not in recipe_item_names(recipe_data(recipe).get("outputs", {})):
            problems.append(f"the ME port recipe {recipe_id} does not make {output}")
        if ev_port not in inputs:
            problems.append(f"the ME port recipe {recipe_id} does not take {ev_port}")

    recipes = [recipe for recipe in exports.recipes
               if recipe["id"] == "gtceu:electric_blast_furnace/titanium_trifluoride_separation"]
    if not recipes:
        return problems + ["no titanium trifluoride recipe is available for the EV network batch"]
    data = recipe_data(recipes[0])
    item_inputs = recipe_item_names(data.get("inputs", {}).get("item", {}))
    fluid_inputs = recipe_fluid_names(data.get("inputs", {}).get("fluid", {}))
    item_outputs = recipe_item_names(data.get("outputs", {}).get("item", {}))
    fluid_outputs = recipe_fluid_names(data.get("outputs", {}).get("fluid", {}))
    if "forge:dusts/titanium_trifluoride" not in item_inputs:
        problems.append("the titanium batch does not take titanium trifluoride dust")
    if "forge:hydrogen" not in fluid_inputs:
        problems.append("the titanium batch does not take hydrogen")
    if "gtceu:hot_titanium_ingot" not in item_outputs:
        problems.append("the titanium batch does not return a hot titanium ingot")
    if "gtceu:hydrofluoric_acid" not in fluid_outputs:
        problems.append("the titanium batch does not return hydrofluoric acid")
    return problems


def recipe_fluid_names(value):
    """Returns the fluid IDs and tags named in an exported fluid slot."""
    names = set()
    pending = [value]
    while pending:
        current = pending.pop()
        if isinstance(current, dict):
            names.update(current[key] for key in ("fluid", "tag") if isinstance(current.get(key), str))
            pending.extend(current.values())
        elif isinstance(current, list):
            pending.extend(current)
    return names


def plastic_etching_recipe_problems(recipe, bare_board):
    recipe_json = recipe_data(recipe)
    inputs = recipe_item_names(recipe_json.get("inputs", {}))
    problems = []
    if bare_board not in inputs:
        problems.append(f"the plastic printed-board recipe {recipe['id']} does not take a bare plastic board")
    if any("slate" in name for name in inputs):
        problems.append(f"the plastic printed-board recipe {recipe['id']} takes a slate")
    return problems
