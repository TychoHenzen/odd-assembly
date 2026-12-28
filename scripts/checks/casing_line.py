"""Checks that the LV and MV casing line needs its crafter array, spout and washing fan."""
from checks.forms import MIN_CRAFTS, rules_without_kinds

MECHANICS = {
    "mechanical crafting": {"create:mechanical_crafting"},
    "spout filling": {"create:filling"},
    "fan washing": {"create:splashing"},
}
RECIPES = {
    "mechanical crafting": {"odd:create/lv_machine_casing", "odd:create/mv_machine_casing"},
    "spout filling": {"odd:create/heat_lv_casing_plate", "odd:create/heat_mv_casing_plate"},
    "fan washing": {"odd:create/wash_lv_casing_plate", "odd:create/wash_mv_casing_plate"},
}
CASINGS = ("gtceu:lv_machine_casing", "gtceu:mv_machine_casing")


def crafts_of(mechanic, crafts):
    """How many crafts of this casing line's own recipes the MV factory takes."""
    return sum(crafts.get(name, 0) for name in RECIPES[mechanic])


def _reachable_problem(without, mechanic):
    reachable = [casing for casing in CASINGS if without.reaches(casing)]
    if not reachable:
        return None
    return f"without {mechanic}, a player still reaches {', '.join(reachable)}"


def _factory_problem(without, mechanic, factory_items):
    if not all(without.reaches(item) for item in factory_items):
        return None
    return f"without {mechanic}, a player can still build every part of the MV factory"


def _craft_problem(mechanic, crafts):
    count = crafts_of(mechanic, crafts)
    if count >= MIN_CRAFTS:
        return None
    return f"the MV factory takes {count:.0f} crafts of {mechanic}, and a casing line needs {MIN_CRAFTS}"


def _mechanic_problems(reach, context, entry):
    crafts, factory_items = context
    mechanic, kinds = entry
    without = reach.solver(rules_without_kinds(reach, kinds))
    findings = (_reachable_problem(without, mechanic), _factory_problem(without, mechanic, factory_items),
                _craft_problem(mechanic, crafts))
    yield from (finding for finding in findings if finding)


def problems(reach, crafts, factory_items):
    """The casing line loses both early casings and the MV factory without any one mechanic."""
    for entry in MECHANICS.items():
        yield from _mechanic_problems(reach, (crafts, factory_items), entry)


def print_crafts(crafts):
    """Prints how often the MV factory uses each mechanic of the LV and MV casing line."""
    print("Crafts of each casing-line mechanic (scripts/checks/casing_line.py):")
    for mechanic in MECHANICS:
        print(f"  {mechanic}: {crafts_of(mechanic, crafts):.0f} crafts")
