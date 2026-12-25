"""Forms of crafting that the pack makes a player use, and what a player loses without one.

A form is a station, a tool or a mechanic in the world that has recipes of its own
(docs/ROADMAP.md, section 7.11). It is a gate when a player who has none of its recipes cannot
reach a quest item, and when the MV factory takes at least MIN_CRAFTS crafts of its recipes.
"""
from checks.old_forms import GATES_TODAY

# Each form is the set of recipe types that belong to it.
FORMS = {
    "hammer": {"exnihilosequentia:crushing"},
    "crook": {"exnihilosequentia:harvest"},
    "crucible": {"exnihilosequentia:melting"},
    "composting": {"exnihilosequentia:compost"},
    "barrel solidifying": {"exnihilosequentia:solidifying"},
    "falling anvil": {"lychee:block_crushing"},
}

# "An unusual craft must make something needed per machine or per circuit, not a one-off item"
# (docs/ROADMAP.md, section 7). CLAUDE.md calls a craft that the factory needs once or twice a toll.
MIN_CRAFTS = 10

CASING_LINE_FORMS = {
    "mechanical crafting": {"create:mechanical_crafting"},
    "spout filling": {"create:filling"},
    "fan washing": {"create:splashing"},
}
CASING_LINE_RECIPES = {
    "mechanical crafting": {"odd:create/lv_machine_casing", "odd:create/mv_machine_casing"},
    "spout filling": {"odd:create/heat_lv_casing_plate", "odd:create/heat_mv_casing_plate"},
    "fan washing": {"odd:create/wash_lv_casing_plate", "odd:create/wash_mv_casing_plate"},
}
CASINGS = ("gtceu:lv_machine_casing", "gtceu:mv_machine_casing")


def kinds_of(form):
    """The recipe types of a form, new or old."""
    return FORMS.get(form) or GATES_TODAY[form]


def rules_without(reach, form):
    """The rules of the pack with every recipe of the form taken out."""
    return rules_without_kinds(reach, kinds_of(form))


def rules_without_kinds(reach, kinds):
    """The rules of the pack with every recipe of the given types taken out."""
    return [rule for rule in reach.rules if reach.kinds.get(rule.name) not in kinds]


def crafts_of(reach, form, crafts):
    """How many crafts of the form's recipes a factory takes, from the counts per recipe name."""
    return crafts_of_kinds(reach, kinds_of(form), crafts)


def crafts_of_kinds(reach, kinds, crafts):
    """How many crafts of the given recipe types a factory takes."""
    return sum(count for name, count in crafts.items() if reach.kinds.get(name) in kinds)


def casing_line_crafts(mechanic, crafts):
    """How many crafts of this casing line's own recipes the MV factory takes."""
    return sum(crafts.get(name, 0) for name in CASING_LINE_RECIPES[mechanic])


def lost_between(whole, cut, quest_keys):
    """The quest items that the solver of the whole pack reaches and the solver of the cut pack does not."""
    return [key for key in quest_keys if whole.reaches(key) and not cut.reaches(key)]


def lost_quest_items(reach, form, quest_keys):
    """The quest items that a player can reach now and cannot reach without the form."""
    return lost_between(reach.solver(reach.rules), reach.solver(rules_without(reach, form)), quest_keys)


def form_problems(reach, crafts, quest_keys):
    """One line for each form that has stopped gating: it loses a player no quest item, or, for the
    six new forms, the MV factory takes fewer than MIN_CRAFTS crafts of it."""
    whole = reach.solver(reach.rules)
    for form in {**FORMS, **GATES_TODAY}:
        if not lost_between(whole, reach.solver(rules_without(reach, form)), quest_keys):
            yield f"the form {form} gates no quest item, because a player reaches them all without its recipes"
    for form in FORMS:
        count = crafts_of(reach, form, crafts)
        if count < MIN_CRAFTS:
            yield f"the MV factory takes {count:.0f} crafts of the form {form}, and a gate needs {MIN_CRAFTS}"


def casing_line_problems(reach, crafts, factory_items):
    """A casing line loses both early casings and the MV factory without any one of its three mechanics."""
    for mechanic, kinds in CASING_LINE_FORMS.items():
        without = reach.solver(rules_without_kinds(reach, kinds))
        reachable = [casing for casing in CASINGS if without.reaches(casing)]
        if reachable:
            yield f"without {mechanic}, a player still reaches {', '.join(reachable)}"
        if all(without.reaches(item) for item in factory_items):
            yield f"without {mechanic}, a player can still build every part of the MV factory"
        count = casing_line_crafts(mechanic, crafts)
        if count < MIN_CRAFTS:
            yield f"the MV factory takes {count:.0f} crafts of {mechanic}, and a casing line needs {MIN_CRAFTS}"


def print_form_crafts(reach, crafts):
    """Prints the crafts of each of the new forms that a factory takes, from the counts per recipe name."""
    print("Crafts of each form of crafting (scripts/checks/forms.py):")
    for form in FORMS:
        print(f"  {form}: {crafts_of(reach, form, crafts):.0f} crafts")


def print_casing_line_crafts(crafts):
    """Prints how often the MV factory uses each mechanic of the LV and MV casing line."""
    print("Crafts of each casing-line mechanic (scripts/checks/forms.py):")
    for mechanic in CASING_LINE_FORMS:
        print(f"  {mechanic}: {casing_line_crafts(mechanic, crafts):.0f} crafts")
