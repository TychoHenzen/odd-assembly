"""Forms of crafting that the pack makes a player use, and what a player loses without one.

A form is a station, a tool or a mechanic in the world that has recipes of its own
(docs/ROADMAP.md, section 7.11). It is a gate when a player who has none of its recipes cannot
reach a quest item, and when the MV factory takes at least MIN_CRAFTS crafts of its recipes.
"""

# Each form is the set of recipe types that belong to it.
FORMS = {
    "hammer": {"exnihilosequentia:crushing"},
    "crook": {"exnihilosequentia:harvest"},
    "crucible": {"exnihilosequentia:melting"},
    "composting": {"exnihilosequentia:compost"},
    "barrel solidifying": {"exnihilosequentia:solidifying"},
    "falling anvil": {"lychee:block_crushing"},
}

# The forms that already gate the MV factory before this change, which must keep doing so.
GATES_TODAY = {
    "pools": {"lychee:item_inside"},
    "clamp kiln": {"lychee:random_block_ticking"},
    "explosions": {"lychee:item_exploding"},
    "lightning": {"lychee:lightning_channeling"},
    "dripstone": {"lychee:dripstone_dripping"},
    "mechanical crafting": {"create:mechanical_crafting"},
    "sequenced assembly": {"create:sequenced_assembly"},
    "miniaturization": {"compactcrafting:miniaturization"},
    "blood altar": {"bloodmagic:altar"},
    "mana pool": {"botania:mana_infusion"},
    "extended crafting": {"extendedcrafting:shaped_table", "extendedcrafting:shapeless_table"},
}

# "An unusual craft must make something needed per machine or per circuit, not a one-off item"
# (docs/ROADMAP.md, section 7). CLAUDE.md calls a craft that the factory needs once or twice a toll.
MIN_CRAFTS = 10


def kinds_of(form):
    """The recipe types of a form, new or old."""
    return FORMS.get(form) or GATES_TODAY[form]


def rules_without(reach, form):
    """The rules of the pack with every recipe of the form taken out."""
    kinds = kinds_of(form)
    return [rule for rule in reach.rules if reach.kinds.get(rule.name) not in kinds]


def crafts_of(reach, form, crafts):
    """How many crafts of the form's recipes a factory takes, from the counts per recipe name."""
    kinds = kinds_of(form)
    return sum(count for name, count in crafts.items() if reach.kinds.get(name) in kinds)


def lost_quest_items(reach, form, quest_keys):
    """The quest items that a player can reach now and cannot reach without the form."""
    whole, cut = reach.solver(reach.rules), reach.solver(rules_without(reach, form))
    return [key for key in quest_keys if whole.reaches(key) and not cut.reaches(key)]


def print_form_crafts(reach, crafts):
    """Prints the crafts of each of the new forms that a factory takes, from the counts per recipe name."""
    print("Crafts of each form of crafting (scripts/checks/forms.py):")
    for form in FORMS:
        print(f"  {form}: {crafts_of(reach, form, crafts):.0f} crafts")
