"""Every field generator from HV up takes a field core.

check_pack.py runs this after a server boot, because it reads the recipes that the boot exports.
A field generator should come from a field, so each recipe that makes one at HV or above must
use up an odd:field_core. Without this check a GregTech update that adds a recipe, or a script
that forgets one tier, would let a player skip the field.
"""
import re

CORE = "odd:field_core"
GENERATOR = re.compile(r"gtceu:(\w+)_field_generator")
# The LV and MV field generators keep GregTech's recipes.
BELOW_HV = ("ulv", "lv", "mv")
FIRST = "gtceu:hv_field_generator"


def makes_generator(entry):
    """The field generators of HV and above that this rule makes."""
    found = (GENERATOR.fullmatch(key) for key, _ in entry.outputs)
    return [match[0] for match in found if match and match[1] not in BELOW_HV]


def takes_core(entry):
    return any(slot.options == (CORE,) and slot.consumed for slot in entry.slots)


def generator_makers(rules):
    """Returns [(rule, the HV or higher generators it makes)] for the rules that make one."""
    pairs = ((entry, makes_generator(entry)) for entry in rules if not entry.recycling)
    return [(entry, made) for entry, made in pairs if made]


def without_core(makers):
    return [f"{entry.name} makes {', '.join(made)} without using up an {CORE}"
            for entry, made in makers if not takes_core(entry)]


def field_core_problems(rules):
    """Lists every recipe of an HV or higher field generator that takes no field core."""
    makers = generator_makers(rules)
    problems = without_core(makers)
    if not any(FIRST in made for _, made in makers):
        problems.append(f"no recipe makes {FIRST}")
    return problems
