"""Rules for GregTech: which machines a player can run at which voltage, and what
each machine recipe needs.

A recipe asks for a fact such as "@run:gtceu:macerator:1:1", which means an LV
macerator that is powered and keeps one item output. Those facts come from owning
the machine and having power at its tier.
"""
import re

from .rules import Rule, Slot, merge, need

TIERS = ("ulv", "lv", "mv", "hv", "ev", "iv", "luv", "zpm", "uv", "uhv", "uev", "uiv", "uxv", "opv", "max")
STEAM = "fluid:gtceu:steam"
# Any tier of these parts fits where a multiblock preview shows one tier.
TIERED_PART = re.compile(r"gtceu:(?:%s)_(.*(?:_hatch|_bus|_hull|_diode|rotor_holder))" % "|".join(TIERS))
MAINTENANCE = ("gtceu:maintenance_hatch", "gtceu:configurable_maintenance_hatch", "gtceu:auto_maintenance_hatch",
               "gtceu:cleaning_maintenance_hatch")
# The voltage tier of each multiblock generator, from GTMultiMachines in the GregTech jar.
MULTIBLOCK_GENERATORS = {
    "gtceu:steam_large_turbine": 3, "gtceu:gas_large_turbine": 4, "gtceu:plasma_large_turbine": 5,
    "gtceu:large_combustion_engine": 4, "gtceu:extreme_combustion_engine": 5,
}
# Dimensions the player can put machines in. Add the Nether and the End here once
# the pack gives a way to reach them.
DIMENSIONS = {"minecraft:overworld"}


def tier_for(eut):
    tier = 0
    while 8 * 4 ** tier < eut:
        tier += 1
    return tier


class GregTech:
    def __init__(self, exports, read):
        self.read = read
        self.machines = exports.gregtech["machines"]
        self.coils = {coil["id"]: coil["temperature"] for coil in exports.gregtech["coils"]}
        self.types = {entry["id"]: entry for entry in exports.gregtech["recipe_types"]}
        self.veins = exports.gregtech["fluid_veins"]
        self.items = exports.items
        # Recipe type -> list of (tier, output limit, key). Tier None means steam.
        self.runs = {}
        self.setup = list(self._setup_rules())

    def stations(self):
        """Vanilla stations that a GregTech machine can replace, such as the furnace."""
        names = {"minecraft:smelting": "minecraft:furnace"}
        return {names[vanilla]: (names[vanilla], *(key for _, _, key in self.runs.get(entry["id"], ())))
                for entry in self.types.values() for vanilla in entry["proxies"] if vanilla in names}

    # Machines and power

    def _setup_rules(self):
        for tier in range(1, len(TIERS)):
            # A transformer also steps the voltage up, from four amps of the tier below.
            transformer = f"gtceu:{TIERS[tier - 1]}_transformer_1a"
            if transformer in self.items and tier > 1:
                yield Rule("transformer", [need(f"@power:{tier - 1}"), need(transformer)], [(f"@power:{tier}", 1)])
        for coil in self.coils:
            yield Rule("coil", [need(coil)], [(f"@coil:{self.coils[coil]}", 1)])
        for machine in self.machines:
            if machine["multiblock"]:
                yield from self._multiblock(machine)
            elif machine["recipe_types"]:
                yield from self._single_block(machine)

    def _run(self, machine, kind, tier, slots, name):
        limit = machine["output_limits"].get("item", -1)
        key = f"@run:{kind}:{'steam' if tier is None else tier}:{limit}"
        entry = (tier, limit, key)
        if entry not in self.runs.setdefault(kind, []):
            self.runs[kind].append(entry)
        return Rule(name, slots, [(key, 1)])

    def _single_block(self, machine):
        steam = "_steam_" in machine["id"] and "turbine" not in machine["id"]
        for kind in machine["recipe_types"]:
            if self.types[kind]["group"] in ("generator", "steam", "dummy"):
                continue
            if steam:
                yield self._run(machine, kind, None, [need(machine["id"]), need(STEAM)], "steam machine")
            else:
                power = need(f"@power:{machine['tier']}")
                yield self._run(machine, kind, machine["tier"], [need(machine["id"]), power], "powered machine")

    def _multiblock(self, machine):
        built = f"@built:{machine['id']}"
        has_energy = uses_steam = False
        for structure in machine["structures"]:
            slots = [need(machine["id"])]
            for block in structure:
                part = TIERED_PART.fullmatch(block)
                if part and part[1] == "energy_input_hatch":
                    has_energy = True
                elif part and part[1] == "parallel_hatch":
                    pass  # It is optional and only makes the machine faster.
                elif part:
                    slots.append(need(*self._any_tier(part[1])))
                elif block in MAINTENANCE:
                    slots.append(need(*MAINTENANCE))
                elif block in self.coils:
                    slots.append(need(*self.coils))
                else:
                    uses_steam |= block == "gtceu:steam_input_hatch"
                    slots.append(need(block))
            yield Rule("multiblock", merge(slots), [(built, 1)])
        if machine["id"] in MULTIBLOCK_GENERATORS:
            return
        if machine["id"].endswith("_fluid_drilling_rig"):
            yield from self._drilling_rig(machine, built)
            return
        for kind in machine["recipe_types"]:
            if self.types[kind]["group"] in ("generator", "dummy") or kind == "gtceu:large_boiler":
                continue
            if uses_steam:
                yield self._run(machine, kind, None, [need(built), need(STEAM)], "steam multiblock")
            elif not has_energy:
                yield self._run(machine, kind, 0, [need(built)], "multiblock without power")
            else:
                for tier in range(1, len(TIERS)):
                    hatch = f"gtceu:{TIERS[tier]}_energy_input_hatch"
                    if hatch not in self.items:
                        continue
                    # Two hatches of one tier run recipes of the tier above it. GregTech decides
                    # this in WorkableElectricMultiblockMachine.getMaxVoltage.
                    # ASSUMPTION: every powered multiblock accepts two energy hatches.
                    for count in (1, 2):
                        yield self._run(machine, kind, tier + count - 1, [
                            need(built), need(f"@power:{tier}"), need(hatch, amount=count)], "powered multiblock")

    def _drilling_rig(self, machine, built):
        """A rig has no recipes. It pumps the fluid vein below its chunk, and each vein
        with a weight turns up somewhere in its dimension, also in a void world."""
        tier = machine["tier"]
        slots = [need(built), need(f"@power:{tier}"), need(f"gtceu:{TIERS[tier]}_energy_input_hatch")]
        for vein in self.veins:
            if vein["weight"] > 0 and DIMENSIONS.intersection(vein["dimensions"]):
                yield Rule("fluid drilling", slots, [("fluid:" + vein["fluid"], 1000)])

    def _any_tier(self, part):
        return [item for item in (f"gtceu:{tier}_{part}" for tier in TIERS) if item in self.items]

    # Recipes

    def recipe_rules(self, name, recipe):
        kind = recipe["type"]
        inputs = [self._content(entry) for side in ("item", "fluid") for entry in recipe.get("inputs", {}).get(side, ())]
        outputs = recipe.get("outputs", {})
        if kind in ("gtceu:steam_boiler", "gtceu:large_boiler"):
            yield from self._boiler(name, kind, inputs)
            return
        if self.types[kind]["group"] == "generator":
            yield from self._generator(name, kind, inputs)
            return
        slots = merge(inputs + [slot for condition in recipe.get("recipeConditions", ())
                                for slot in self._condition(condition)])
        temperature = recipe.get("data", {}).get("ebf_temp")
        if temperature:
            slots.append(need(*(f"@coil:{heat}" for heat in sorted(self.coils.values()) if heat >= temperature)))
        # Machines keep the certain outputs before the chanced ones when they run out of slots.
        items = [entry for entry in outputs.get("item", ()) if entry.get("chance", 1) > 0]
        items = [self._made(entry) for entry in sorted(items, key=lambda entry: "chance" in entry)]
        items = [pair for made in items for pair in made]
        fluids = [self.read.output(entry["content"]) for entry in outputs.get("fluid", ())]
        eut = sum(entry["content"] for entry in recipe.get("tickInputs", {}).get("eu", ()))
        has_fluid = bool(fluids or recipe.get("inputs", {}).get("fluid"))
        # Group the outputs by which machines keep them.
        groups = {}
        for index, made in enumerate(items):
            groups.setdefault(self._runs(kind, eut, has_fluid, index), []).append(made)
        if fluids:
            groups.setdefault(self._runs(kind, eut, has_fluid, -1), []).extend(fluids)
        recycling = recipe.get("category", "").endswith("_recycling")
        for runs, made in groups.items():
            yield Rule(name, [Slot(runs, 1, False)] + slots, made, recycling)

    def _runs(self, kind, eut, has_fluid, output_index):
        """The machines that can run a recipe and keep the item output at this index."""
        needed = tier_for(eut)
        fitting = []
        for tier, limit, key in self.runs.get(kind, ()):
            # Steam machines work at LV voltage and hold no fluid but steam.
            strong_enough = (eut <= 32 and not has_fluid) if tier is None else tier >= needed
            if strong_enough and (limit < 0 or output_index < limit):
                fitting.append(key)
        return tuple(fitting)

    def _content(self, entry):
        # Molds, lenses and programmed circuits have chance 0, so they are not used up.
        return self.read.slot(entry["content"], consumed=entry.get("chance", 1) > 0)

    def _made(self, entry):
        made = [self.read.output(entry["content"])]
        research = re.search(r'research_id:\\?"([^"\\]+)', str(entry["content"]))
        return made + ([(f"@research:{research[1]}", 1)] if research else [])

    def _condition(self, condition):
        kind = condition["type"]
        if kind == "cleanroom":
            return [need("@built:gtceu:cleanroom")]
        if kind == "adjacent_fluid":
            return [self.read.slot(["fluid:" + fluid]) if not fluid.startswith("#") else
                    need(*self.read.fluid_tag(fluid[1:])) for fluid in condition["fluids"]]
        if kind == "research":
            return [need(f"@research:{entry['researchId']}") for entry in condition["research"]]
        if kind == "dimension":
            return [] if condition["dimension"] in DIMENSIONS else [need(f"@dimension:{condition['dimension']}")]
        # The player cannot count on other conditions, such as air pollution, until someone adds them here.
        return [need(f"@condition:{kind}")]

    def _boiler(self, name, kind, fuel):
        water = need(*self.read.fluid_tag("minecraft:water"), amount=1000)
        burns_fluid = any(option.startswith("fluid:") for slot in fuel for option in slot.options)
        for machine in self.machines:
            if kind not in machine["recipe_types"] or "solar" in machine["id"]:
                continue
            if machine["multiblock"]:
                boiler = f"@built:{machine['id']}"
            elif ("liquid" in machine["id"]) == burns_fluid:
                boiler = machine["id"]
            else:
                continue
            yield Rule(name, [need(boiler), water] + fuel, [(STEAM, 1000)])

    def _generator(self, name, kind, fuel):
        for machine in self.machines:
            if kind not in machine["recipe_types"]:
                continue
            if machine["multiblock"]:
                slots, tier = [need(f"@built:{machine['id']}")], MULTIBLOCK_GENERATORS[machine["id"]]
                if "turbine" in machine["id"]:
                    slots.append(need("gtceu:turbine_rotor"))
            else:
                slots, tier = [need(machine["id"])], machine["tier"]
            yield Rule(name, slots + fuel, [(f"@power:{tier}", 1)])
