"""Crafting forms and what becomes unreachable without them."""
from checks.old_forms import GATES_TODAY, MV_FACTORY_GATES
from checks.factory import MACHINES, REST, chance_crafts

FACTORY_ITEMS = {*MACHINES, *REST}

GREGTECH_MACHINES = {
    "steam forge hammer": {"gtceu:forge_hammer"},
    "steam rock crusher": {"gtceu:rock_breaker"},
    "coke oven": {"gtceu:coke_oven"},
    "pyrolyse oven": {"gtceu:pyrolyse_oven"},
}

# Each form is the set of recipe types that belong to it.
FORMS = {
    "hammer": {"exnihilosequentia:crushing"},
    "crook": {"exnihilosequentia:harvest"},
    "crucible": {"exnihilosequentia:melting"},
    "composting": {"exnihilosequentia:compost"},
    "barrel solidifying": {"exnihilosequentia:solidifying"},
    "falling anvil": {"lychee:block_crushing"},
    "charger": {"ae2:charger"},
    "crafts in water": {"ae2:transform"},
    "entropy manipulator": {"ae2:entropy"},
    "bender": {"gtceu:bender"},
    "wiremill": {"gtceu:wiremill"},
    "extruder": {"gtceu:extruder"},
    "crushing wheels and millstone": {"create:crushing", "create:milling"},
    "mechanical press and basin compacting": {"create:compacting", "create:pressing"},
    "mechanical mixer": {"create:mixing"},
    "alchemy table": {"bloodmagic:alchemytable"},
    "alchemy array": {"bloodmagic:array"},
    "reaction chamber": {"bloodmagic:arc"},
    "botania brewery": {"botania:brew"},
    "botania marimorphosis": {"botania:marimorphosis"},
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
    """How many crafts of the given recipe types a factory takes. chance_crafts counts a type without a price."""
    priced = sum(count for name, count in crafts.items() if reach.kinds.get(name) in kinds)
    return priced + chance_crafts(reach, kinds, crafts)


def lost_between(whole, cut, quest_keys):
    """The quest items that the solver of the whole pack reaches and the solver of the cut pack does not."""
    return [key for key in quest_keys if whole.reaches(key) and not cut.reaches(key)]


def lost_quest_items(reach, form, quest_keys):
    """The quest items that a player can reach now and cannot reach without the form."""
    return lost_between(reach.solver(reach.rules), reach.solver(rules_without(reach, form)), quest_keys)


def factory_gate_problems(without, form):
    if all(without.reaches(item) for item in FACTORY_ITEMS):
        yield f"the form {form} gates no MV factory item, because a player reaches them all without its recipes"


def lost_gate_problems(reach, quest_keys):
    whole = reach.solver(reach.rules)
    for form in {**FORMS, **GATES_TODAY}:
        without = reach.solver(rules_without(reach, form))
        if not lost_between(whole, without, quest_keys):
            yield f"the form {form} gates no quest item, because a player reaches them all without its recipes"
        if form in MV_FACTORY_GATES:
            yield from factory_gate_problems(without, form)


def form_problems(reach, crafts, quest_keys):
    """Report forms that gate no quest item or factory item, and new forms below MIN_CRAFTS."""
    yield from lost_gate_problems(reach, quest_keys)
    for form in FORMS:
        count = crafts_of(reach, form, crafts)
        if count < MIN_CRAFTS:
            yield f"the MV factory takes {count:.0f} crafts of the form {form}, and a gate needs {MIN_CRAFTS}"

def machine_gate_problems(reach, crafts, quest_keys):
    whole = reach.solver(reach.rules)
    for form in GREGTECH_MACHINES:
        without = reach.solver(rules_without(reach, form))
        if not lost_between(whole, without, quest_keys):
            yield f"the form {form} gates no quest item, because a player reaches them all without its recipes"
        count = crafts_of(reach, form, crafts)
        if count < MIN_CRAFTS:
            yield f"the MV factory takes {count:.0f} crafts of the form {form}, and a gate needs {MIN_CRAFTS}"


def print_form_crafts(reach, crafts):
    """Prints the crafts of each form of FORMS that a factory takes, from the counts per recipe name."""
    print("Crafts of each form of crafting (scripts/checks/forms.py):")
    for form in FORMS:
        print(f"  {form}: {crafts_of(reach, form, crafts):.0f} crafts")
    for form in GREGTECH_MACHINES:
        print(f"  {form}: {crafts_of(reach, form, crafts):.0f} crafts")
