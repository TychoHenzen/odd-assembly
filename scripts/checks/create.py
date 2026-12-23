"""Adapters for Create and its addons. A Create machine needs the fact "@rotation", and
some recipes need a heated basin. The recipes themselves name neither."""
from .adapter import entries, grid, machine
from .rules import Slot, merge, need

# Same notation as world.ACTIONS. An electric motor is the only one that works at every
# tier, because kubejs/server_scripts/create.js and the server config keep the others small.
ACTIONS = [
    ("turning a hand crank", ["!create:hand_crank"], ["@rotation"]),
    ("a turning water wheel", ["!create:water_wheel", "!1000 fluid:minecraft:water"], ["@rotation"]),
    ("a turning windmill", ["!create:windmill_bearing", "!8 create:white_sail"], ["@rotation"]),
    ("a turning electric motor", ["!createaddition:electric_motor", "!@power:1"], ["@rotation"]),
    ("feeding a blaze burner", ["!create:blaze_burner", "#minecraft:coals"], ["@heated"]),
    ("feeding a blaze burner blaze cake", ["!create:blaze_burner", "create:blaze_cake"], ["@superheated", "@heated"]),
    # A blaze from an Ex Nihilo doll is an ordinary blaze, and the empty burner catches it.
    ("catching a blaze", ["!#check_pack:barrels", "exnihilosequentia:blaze_doll", "1000 fluid:minecraft:lava",
                          "create:empty_blaze_burner"], ["create:blaze_burner"]),
]

PRESS, MIXER, BASIN = "create:mechanical_press", "create:mechanical_mixer", "create:basin"
FAN = "create:encased_fan"
# A fan haunts items when it blows through fire that burns on one of these.
SOUL_FIRE = ("minecraft:soul_campfire", "minecraft:soul_sand", "minecraft:soul_soil")
# What works on the item in one step of a sequenced assembly.
STATIONS = {
    "create:pressing": (PRESS, "@rotation"),
    "create:deploying": ("create:deployer", "@rotation"),
    "create:filling": ("create:spout",),
    "create:cutting": ("create:mechanical_saw", "@rotation"),
}


def processing(*stations):
    """A recipe with "ingredients" and "results", which may ask for a heated basin."""
    adapt_plain = machine(stations, "ingredients", "results")

    def adapt(recipe, context):
        heat = recipe.get("heatRequirement", "none")
        for slots, made in adapt_plain(recipe, context):
            yield slots + ([need("@" + heat)] if heat != "none" else []), _certain(recipe, made)
    return adapt


def _certain(recipe, made):
    return [pair for pair, entry in zip(made, entries(recipe["results"])) if entry.get("chance", 1) > 0]


def haunting(recipe, context):
    for slots, made in processing(FAN, "@rotation")(recipe, context):
        yield slots + [need(*SOUL_FIRE)], made


def splashing(recipe, context):
    for slots, made in processing(FAN, "@rotation")(recipe, context):
        yield slots + [need("fluid:minecraft:water", amount=1000)], made


def applying(*stations):
    """Using the second ingredient on the first, by hand or with a deployer."""
    def adapt(recipe, context):
        base, *held = recipe["ingredients"]
        keep = recipe.get("keepHeldItem", False)
        slots = [need(station) for station in stations] + [context.read.slot(base)]
        slots += [context.read.slot(entry, consumed=not keep) for entry in held]
        yield slots, _certain(recipe, [context.read.output(entry) for entry in recipe["results"]])
    return adapt


def mechanical_crafting(recipe, context):
    cells = grid(recipe)
    slots = [need("create:mechanical_crafter", amount=len(cells)), need("@rotation")]
    yield slots + [context.read.slot(cell) for cell in cells], [context.read.output(recipe["result"])]


def sequenced_assembly(recipe, context):
    slots = [context.read.slot(recipe["ingredient"])]
    for step in recipe["sequence"]:
        slots += [need(station) for station in STATIONS[step["type"]]]
        # The first ingredient of a step is the unfinished item itself.
        for entry in step["ingredients"][1:]:
            slot = context.read.slot(entry, consumed=not step.get("keepHeldItem", False))
            slots.append(Slot(slot.options, slot.amount * recipe["loops"], True) if slot.consumed else slot)
    # Only the first result is what the recipe is for. The others are scrap.
    yield merge(slots), [context.read.output(recipe["results"][0])]


ADAPTERS = {
    "create:crushing": processing("create:crushing_wheel", "@rotation"),
    "create:milling": processing("create:millstone", "@rotation"),
    "create:cutting": processing("create:mechanical_saw", "@rotation"),
    "create:pressing": processing(PRESS, "@rotation"),
    "create:compacting": processing(PRESS, BASIN, "@rotation"),
    "create:mixing": processing(MIXER, BASIN, "@rotation"),
    "create:filling": processing("create:spout"),
    "create:emptying": processing("create:item_drain"),
    "create:splashing": splashing,
    "create:haunting": haunting,
    "create:deploying": applying("create:deployer", "@rotation"),
    "create:item_application": applying(),
    "create:sandpaper_polishing": processing("create:sand_paper"),
    "create:mechanical_crafting": mechanical_crafting,
    "create:sequenced_assembly": sequenced_assembly,
    "createaddition:rolling": machine(("createaddition:rolling_mill", "@rotation"), "input", "result"),
    "createaddition:charging": machine(("createaddition:tesla_coil", "@power:1"), "input", "result"),
}

IGNORED = {
    "createaddition:liquid_burning",  # Says how long a fluid burns in a blaze burner.
    "create:toolbox_dyeing", "create:item_copying",  # Only change the color or contents of an item.
}
