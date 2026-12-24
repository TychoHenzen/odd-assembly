"""The Tesla coil needs a magnetic steel rod, so a player needs lightning before the first coil.

check_pack.py runs this after a server boot, because it reads the recipes that the boot exports.
Only a lightning strike, or an HV polarizer, may make the first rod. The HV polarizer itself
wants a rod, so a player who skips the storm has no way in.
"""
from . import world
from .solver import Solver

ROD = "gtceu:magnetic_steel_rod"
COIL = "createaddition:tesla_coil"
STRIKE = "odd:lychee/magnetic_steel_rod"
POLARIZER = "odd:polarizer/magnetic_steel_rod"
# The coil's own magnetizing recipe makes rods too, but it needs a coil that a rod built.
OWN_RECIPE = "odd:create/magnetic_steel_rod"
# A polarizer run looks like @run:gtceu:polarizer:3, with the tier last.
HV_TIER = 3


def is_hv(key):
    return key.startswith("@run:") and ":polarizer:" in key and int(key.split(":")[3]) >= HV_TIER


def pack_solver(rules, drop):
    return Solver([entry for entry in rules if entry.name not in drop], world.START,
                  unlikely=world.NEVER_FOUND.fullmatch)


def rod_makers(rules):
    return {entry.name for entry in rules if any(key == ROD for key, _ in entry.outputs)}


def failed(checks):
    """Takes (holds, message) pairs and returns the messages of the checks that do not hold."""
    return [message for holds, message in checks if not holds]


def polarizer_problems(rules):
    polarizers = [entry for entry in rules if entry.name == POLARIZER]
    if len(polarizers) != 1:
        return [f"the Tesla coil check expects one recipe named {POLARIZER}, found {len(polarizers)}"]
    return failed([(all(is_hv(option) for option in polarizers[0].slots[0].options),
                    f"{POLARIZER} must need an HV polarizer or a bigger one")])


def maker_problems(rules):
    extra = rod_makers(rules) - {STRIKE, POLARIZER, OWN_RECIPE}
    return failed([(not extra, f"{', '.join(sorted(extra))} makes {ROD}, but only a strike or an HV polarizer may")])


def reach_problems(rules, solve):
    without_strike = solve(rules, {STRIKE})
    without_both = solve(rules, {STRIKE, POLARIZER})
    return failed([
        (solve(rules, ()).reaches(COIL), f"a player cannot reach {COIL}"),
        (without_strike.reaches(COIL) == any(is_hv(key) for key in without_strike.supply),
         f"without a strike, {COIL} must need an HV polarizer and nothing else"),
        (not (without_both.reaches(ROD) or without_both.reaches(COIL)),
         f"a player reaches {ROD} or {COIL} with no strike and no polarizer")])


def coil_problems(rules, solve=pack_solver):
    """Lists every way in which the first Tesla coil is reachable without a storm, or is not reachable at all."""
    return polarizer_problems(rules) + maker_problems(rules) + reach_problems(rules, solve)
