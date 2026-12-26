from . import forms

MACHINES = {
    'steam forge hammer': 'gtceu:forge_hammer',
    'steam rock crusher': 'gtceu:rock_breaker',
    'coke oven': 'gtceu:coke_oven',
    'pyrolyse oven': 'gtceu:pyrolyse_oven',
}

def rules_without(reach, machine):
    kinds = {MACHINES[machine]}
    return forms.rules_without_kinds(reach, kinds)

def crafts_of(reach, machine, crafts):
    kinds = {MACHINES[machine]}
    return forms.crafts_of_kinds(reach, kinds, crafts)

def lost_quest_items(reach, machine, quest_keys, whole=None):
    if whole is None:
        whole = reach.solver(reach.rules)
    without = reach.solver(rules_without(reach, machine))
    return forms.lost_between(whole, without, quest_keys)

def problems(reach, crafts, quest_keys):
    whole = reach.solver(reach.rules)
    for machine in MACHINES:
        lost = lost_quest_items(reach, machine, quest_keys, whole)
        if not lost:
            yield 'without the recipes of the {}, a player still reaches every quest item'.format(machine)
        count = crafts_of(reach, machine, crafts)
        if count < forms.MIN_CRAFTS:
            yield 'the MV factory takes {:.0f} crafts of the {}, fewer than {}'.format(count, machine, forms.MIN_CRAFTS)

def print_crafts(reach, crafts):
    print('Crafts of each GregTech machine in scripts/checks/machine_gates.py:')
    for machine in MACHINES:
        print('  {}: {:.0f} crafts'.format(machine, crafts_of(reach, machine, crafts)))
