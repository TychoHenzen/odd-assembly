"""Reports what each of the pack's own parts gates, and which recipes go around it."""
import re

from .reach import describe

# Coins, sieve blocks, half finished parts and latex are not gates.
NOT_A_GATE = re.compile(r"odd:(incomplete_.*|compressed_.*|.*_coin|coin_mold|.*_bucket|latex_block)")


def gate_report(rules, solver, items):
    """Yields (gate, makers, users, bypasses). A bypass is a recipe that a player can use to
    make the same thing as a user of the gate, without the gate."""
    usable = [rule for rule in rules if not rule.recycling
              and all(any(map(solver.reaches, slot.options)) for slot in rule.slots)]
    makers = {}
    for rule in usable:
        for key, _ in rule.outputs:
            makers.setdefault(key, []).append(rule)
    for gate in sorted(items):
        if not gate.startswith("odd:") or NOT_A_GATE.fullmatch(gate):
            continue
        users = [rule for rule in usable if any(gate in slot.options for slot in rule.slots)]
        behind = {key for rule in users for key, _ in rule.outputs if not key.startswith("@")}
        bypasses = [(key, rule.name) for key in sorted(behind) for rule in makers[key]
                    if all(gate not in slot.options for slot in rule.slots)]
        yield gate, makers.get(gate, []), users, bypasses


def print_gates(rules, solver, items):
    """Prints the report and returns how many gates nothing makes or nothing uses."""
    idle = 0
    for gate, makers, users, bypasses in gate_report(rules, solver, items):
        idle += not makers or not users
        print(f"{gate}: {len(makers)} recipes make it, {len(users)} use it" + ("" if makers and users else "  <- NOT A GATE"))
        for key, name in bypasses:
            print(f"    {describe(key)} also comes from {name}")
    return idle
