"""The IV board slate is spent exactly once, in the native bare-board routes."""
from collections import namedtuple

from .recipe_data import recipe_children, recipe_data, recipe_item_names

BARE = "gtceu:fiber_reinforced_circuit_board"
PRINTED = "gtceu:fiber_reinforced_printed_circuit_board"
SLATE = "bloodmagic:demonslate"
MACHINES = ("chemical_reactor", "large_chemical_reactor")
BARE_ROUTES = {f"gtceu:{machine}/fiber_board" for machine in MACHINES}
PRINTED_ROUTES = {f"gtceu:{machine}/extreme_circuit_board_{fluid}" for machine in MACHINES
                  for fluid in ("persulfate", "iron3")}


def contains_item(value, item):
    if isinstance(value, str):
        return value == item
    return any(contains_item(entry, item) for entry in recipe_children(value))


def producers(recipes, item):
    for recipe in recipes:
        data = recipe_data(recipe)
        if any(contains_item(data.get(field), item) for field in ("output", "outputs", "result", "results")):
            yield recipe


def mandatory_count(slots, item):
    count = 0
    for slot in slots:
        if not is_mandatory_item_slot(slot, item):
            continue
        slot_count = slot["content"].get("count")
        if type(slot_count) is not int:
            return None
        count += slot_count
    return count


def is_mandatory_item_slot(slot, item):
    content = slot.get("content", {})
    return (slot.get("chance", 10000) == 10000 and content.get("type") == "gtceu:sized"
            and content.get("ingredient") == {"item": item})


def count_problem(name, slots, item, description, action):
    count = mandatory_count(slots, item)
    if count is None:
        return f"IV board recipe {name} has an invalid sized count for {description}{item}"
    if count != 1:
        return f"IV board recipe {name} must {action} exactly one {item}"
    return None


def item_slots(data, field):
    return data.get(field, {}).get("item", [])


BoardRoute = namedtuple("BoardRoute", "target required expected")


def route_problems(exports, route):
    actual = {recipe["id"]: recipe for recipe in producers(exports.recipes, route.target)}
    for name in sorted(route.expected - actual.keys()):
        yield f"missing IV board recipe {name}"
    for name, recipe in actual.items():
        if name not in route.expected:
            yield f"unexpected IV board producer {name}"
            continue
        yield from material_problems(exports, route, recipe)


def material_problems(exports, route, recipe):
    name, data = recipe["id"], recipe_data(recipe)
    slots = item_slots(data, "inputs")
    input_problem = count_problem(name, slots, route.required, "", "consume")
    if input_problem:
        yield input_problem
    output_problem = count_problem(name, item_slots(data, "outputs"), route.target, "output ", "produce")
    if output_problem:
        yield output_problem
    if route.target == PRINTED and uses_slate(slots, exports.item_tags):
        yield f"IV etching recipe {name} must not consume a second slate"


def uses_slate(slots, tags):
    names = recipe_item_names(slots)
    expanded = names | {item for name in names for item in tags.get(name, ())}
    return any(item.startswith("bloodmagic:") and "slate" in item for item in expanded)


def fiber_board_problems(exports):
    return list(route_problems(exports, BoardRoute(BARE, SLATE, BARE_ROUTES))) + list(
        route_problems(exports, BoardRoute(PRINTED, BARE, PRINTED_ROUTES)))
