"""Prove the observed EV network batch can run before IV, without its own products."""
from .ev_network import BATCH_RECIPE
from .gregtech import TIERS

INPUTS = {"gtceu:tetrahedrite_dust": 1, "fluid:gtceu:oxygen": 3000}
OUTPUTS = {"gtceu:cupric_oxide_dust", "gtceu:tiny_antimony_trioxide_dust",
           "fluid:gtceu:sulfur_dioxide"}
OPTIONAL = {"botania:orechid", "botania:alfheim_portal", "@built:gtceu:assembly_line"}


def later_tier(key):
    if key.startswith("@power:"):
        return int(key.split(":")[-1]) >= 5
    if key.startswith("@run:"):
        tier = key.rsplit(":", 2)[1]
        return tier.isdigit() and int(tier) >= 5
    return key.startswith(tuple(f"gtceu:{tier}_" for tier in TIERS[5:]))


def banned_keys(rules):
    keys = set().union(*(rule_keys(rule) for rule in rules))
    return {key for key in keys if later_tier(key)} | OUTPUTS | OPTIONAL


def rule_keys(rule):
    keys = {key for key, _ in rule.outputs}
    keys.update(key for slot in rule.slots for key in slot.options)
    return keys


def ev_network_reachability_problems(reach, solve):
    rules = [rule for rule in reach.rules if rule.name == BATCH_RECIPE]
    if len(rules) != 1:
        return ["the EV network batch must have exactly one native runnable recipe rule"]
    supply = solve(reach, banned_keys(reach.rules)).supply
    problems = missing_inputs(supply)
    return problems + missing_slots(rules[0], supply)


def missing_inputs(supply):
    return [f"the EV network batch cannot obtain {amount} {key} before IV"
            for key, amount in INPUTS.items() if supply.get(key, 0) < amount]


def missing_slots(rule, supply):
    problems = []
    for slot in rule.slots:
        if not any(supply.get(key, 0) >= slot.amount for key in slot.options):
            problems.append(f"the EV network batch cannot run before IV: {slot.amount} of {slot.options}")
    return problems
