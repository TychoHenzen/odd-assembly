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


def plastic_etching_recipe_problems(recipe, bare_board):
    recipe_json = recipe_data(recipe)
    inputs = recipe_item_names(recipe_json.get("inputs", {}))
    problems = []
    if bare_board not in inputs:
        problems.append(f"the plastic printed-board recipe {recipe['id']} does not take a bare plastic board")
    if any("slate" in name for name in inputs):
        problems.append(f"the plastic printed-board recipe {recipe['id']} takes a slate")
    return problems

