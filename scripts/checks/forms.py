"""Forms of crafting that the pack makes a player use, and what a player loses without one.

A form is a station, a tool or a mechanic in the world that has recipes of its own
(docs/ROADMAP.md, section 7.11). It is a gate when a player who has none of its recipes cannot
reach a quest item, and when the MV factory takes at least MIN_CRAFTS crafts of its recipes.
"""
from checks.old_forms import GATES_TODAY
from checks.factory import MACHINES, REST

FACTORY_ITEMS = {*MACHINES, *REST}
CREATE_FACTORY_GATES = ("sequenced assembly", "create item application")

# Each form is the set of recipe types that belong to it.
FORMS = {
    "hammer": {"exnihilosequentia:crushing"},
    "crook": {"exnihilosequentia:harvest"},
    "crucible": {"exnihilosequentia:melting"},
    "composting": {"exnihilosequentia:compost"},
    "barrel solidifying": {"exnihilosequentia:solidifying"},
    "falling anvil": {"lychee:block_crushing"},
}

GREGTECH_MACHINES = {
    "steam forge hammer": {"gtceu:forge_hammer"},
    "steam rock crusher": {"gtceu:rock_breaker"},
    "coke oven": {"gtceu:coke_oven"},
    "pyrolyse oven": {"gtceu:pyrolyse_oven"},
}

# "An unusual craft must make something needed per machine or per circuit, not a one-off item"
# (docs/ROADMAP.md, section 7). CLAUDE.md calls a craft that the factory needs once or twice a toll.
MIN_CRAFTS = 10

def kinds_of(form):
    """The recipe types of a form, new or old."""
    return FORMS.get(form) or GREGTECH_MACHINES.get(form) or GATES_TODAY[form]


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


def lost_between(whole, cut, quest_keys):
    """The quest items that the solver of the whole pack reaches and the solver of the cut pack does not."""
    return [key for key in quest_keys if whole.reaches(key) and not cut.reaches(key)]


def lost_quest_items(reach, form, quest_keys):
    """The quest items that a player can reach now and cannot reach without the form."""
    return lost_between(reach.solver(reach.rules), reach.solver(rules_without(reach, form)), quest_keys)


def factory_gate_problem(reach, form):
    without = reach.solver(rules_without(reach, form))
    if any(not without.reaches(item) for item in FACTORY_ITEMS):
        return None
    return f"the form {form} gates no MV factory item, because a player reaches them all without its recipes"


def form_problems(reach, crafts, quest_keys):
    """Report forms that gate no quest item or factory item, and new forms below MIN_CRAFTS."""
    whole = reach.solver(reach.rules)
    for form in {**FORMS, **GATES_TODAY}:
        if not lost_between(whole, reach.solver(rules_without(reach, form)), quest_keys):
            yield f"the form {form} gates no quest item, because a player reaches them all without its recipes"
    yield from create_factory_gate_problems(reach, crafts)
    for form in FORMS:
        count = crafts_of(reach, form, crafts)
        if count < MIN_CRAFTS:
            yield f"the MV factory takes {count:.0f} crafts of the form {form}, and a gate needs {MIN_CRAFTS}"


def machine_gate_problems(reach, crafts, quest_keys):
    whole = reach.solver(reach.rules)
    for form in GREGTECH_MACHINES:
        if not lost_between(whole, reach.solver(rules_without(reach, form)), quest_keys):
            yield f"the form {form} gates no quest item, because a player reaches them all without its recipes"
        count = crafts_of(reach, form, crafts)
        if count < MIN_CRAFTS:
            yield f"the MV factory takes {count:.0f} crafts of the form {form}, and a gate needs {MIN_CRAFTS}"


def create_factory_gate_problems(reach, crafts):
    """Report existing Create mechanics that no longer gate an MV factory item."""
    for form in CREATE_FACTORY_GATES:
        if crafts_of(reach, form, crafts):
            problem = factory_gate_problem(reach, form)
            if problem:
                yield problem


def print_form_crafts(reach, crafts):
    """Prints the crafts of each of the new forms that a factory takes, from the counts per recipe name."""
    print("Crafts of each form of crafting (scripts/checks/forms.py):")
    for form in {**FORMS, **GREGTECH_MACHINES}:
        print(f"  {form}: {crafts_of(reach, form, crafts):.0f} crafts")
