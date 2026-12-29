"""Works out what an MV factory takes from each of the pack's own crafts. The numbers show
whether a craft is a step in a supply chain or a toll that a player pays once."""
from collections import Counter

from .costs import ONLY_CHANCES

# ASSUMPTION: 60 machines, split the way a player who automates every MV line would build them,
# with one blast furnace, a stock of circuits and a first ME network that autocrafts for them.
MACHINES = {
    "gtceu:mv_bender": 4, "gtceu:mv_cutter": 4, "gtceu:mv_forming_press": 4, "gtceu:mv_wiremill": 2,
    "gtceu:mv_lathe": 2, "gtceu:mv_extruder": 4, "gtceu:mv_alloy_smelter": 2, "gtceu:mv_electric_furnace": 2,
    "gtceu:mv_chemical_reactor": 6, "gtceu:mv_mixer": 4, "gtceu:mv_centrifuge": 4, "gtceu:mv_electrolyzer": 2,
    "gtceu:mv_assembler": 8, "gtceu:mv_circuit_assembler": 4, "gtceu:mv_laser_engraver": 4, "gtceu:mv_polarizer": 4,
}
REST = {
    "gtceu:mv_energy_input_hatch": 2, "gtceu:mv_buffer": 12, "gtceu:electric_blast_furnace": 1,
    "gtceu:cupronickel_coil_block": 16, "gtceu:good_integrated_circuit": 64,
    "ae2:controller": 2, "ae2:drive": 2, "ae2:item_storage_cell_1k": 4, "ae2:item_storage_cell_4k": 4,
    "ae2:1k_crafting_storage": 4, "ae2:crafting_accelerator": 2, "ae2:pattern_provider": 16,
    "ae2:molecular_assembler": 8, "ae2:crafting_terminal": 2, "ae2:pattern_encoding_terminal": 1,
    "ae2:storage_bus": 4, "ae2:import_bus": 8, "ae2:export_bus": 8, "ae2:interface": 8,
    "merequester:requester": 1,
}


def demand(basket, cost, recipe, priced):
    """Returns ({item: amount}, {recipe name: crafts}) for everything that goes into the
    basket, along the cheapest recipe of each item."""
    chosen = {(name, key): (inputs, amount) for name, _, inputs, key, amount in priced if recipe.get(key) == name}

    known_already, open_items = {}, set()

    def one(key):
        if key in known_already:
            return known_already[key]
        items, crafts = Counter({key: 1}), Counter()
        # Ingots and blocks cost the same and make each other, so stop at an item that is open.
        if key in recipe and key not in open_items:
            open_items.add(key)
            inputs, amount = chosen[recipe[key], key]
            crafts[recipe[key]] += 1 / amount
            for slot in inputs:
                known = [option for option in slot.options if option in cost]
                if not known:
                    continue
                more, deeper = one(min(known, key=cost.get))
                share = slot.amount / amount
                for name, count in more.items():
                    items[name] += count * share
                for name, count in deeper.items():
                    crafts[name] += count * share
            open_items.discard(key)
            known_already[key] = items, crafts
        return items, crafts

    items, crafts = Counter(), Counter()
    for key, amount in basket.items():
        more, deeper = one(key)
        for total, part in ((items, more), (crafts, deeper)):
            for name, count in part.items():
                total[name] += count * amount
    return items, crafts


def factory_demand(cost, recipe, priced):
    """What the MV factory of MACHINES and REST takes, as (items, crafts) of demand()."""
    return demand({**MACHINES, **REST}, cost, recipe, priced)


def chance_made(reach, kinds):
    """What the recipes of the types in kinds make, as far as those types only give chances."""
    chancy = kinds & ONLY_CHANCES
    return {key for rule in reach.rules if reach.kinds.get(rule.name) in chancy for key, _ in rule.outputs}


def uses_up(rule, keys):
    """How much one craft of the rule uses up in the slots that take one of the keys and nothing else."""
    return sum(slot.amount for slot in rule.slots if slot.consumed and slot.options and keys.issuperset(slot.options))


def chance_crafts(reach, kinds, crafts):
    """How many crafts of the types in kinds that only give chances the crafts of a factory need.

    Such a recipe has no price (ONLY_CHANCES in costs.py), so demand() counts no craft of it. Each thing that
    it makes and that a counted craft uses up is one craft of it: a block of metamorphic stone in an MV hull
    is one block that a marimorphosis turned. crafts maps a recipe name to its number of crafts.
    """
    made = chance_made(reach, kinds)
    used = {rule.name: uses_up(rule, made) for rule in reach.rules if rule.name in crafts}
    return sum(crafts[name] * amount for name, amount in used.items())


def print_factory(cost, recipe, priced):
    items, crafts = factory_demand(cost, recipe, priced)
    print(f"What {sum(MACHINES.values())} MV machines, 12 MV buffers, a blast furnace, 64 MV circuits and "
          "an ME network take along the cheapest recipes:")
    cores_after = items["odd:logic_core"]
    cores_before = cores_after + REST["gtceu:mv_buffer"]
    print(f"Logic cores: {cores_before:.0f} before, {cores_after:.0f} after "
          f"({cores_before - cores_after:.0f} fewer for {REST['gtceu:mv_buffer']} MV buffers).")
    for name, count in sorted(crafts.items()):
        if name.startswith("odd:"):
            made = [key for key, chosen in recipe.items() if chosen == name and items[key]]
            print(f"  {name}: {count:.0f} crafts for " + ", ".join(f"{items[key]:.0f} {key}" for key in made))
