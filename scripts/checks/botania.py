"""Adapters for Botania. A recipe that takes mana needs the fact "@mana", which means a
flower that makes mana, a spreader and a pool."""
from .adapter import crafting, entries, wrapped
from .rules import Slot, brewed, need

WAND = "botania:twig_wand"
COLORS = ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan",
          "purple", "blue", "brown", "green", "red", "black")

# Same notation as world.ACTIONS.
ACTIONS = [
    # Floral fertilizer grows mystical flowers of random colors on grass, so a void world
    # needs no flowers from world generation.
    ("floral fertilizer on grass", ["!minecraft:grass_block", "botania:fertilizer"],
     [f"botania:{color}_mystical_flower" for color in COLORS]),
    ("an endoflame burning coal", ["!botania:endoflame", "#minecraft:coals", "!botania:mana_spreader",
                                   "!botania:mana_pool", "!" + WAND], ["@mana"]),
]


def petal_apothecary(recipe, context):
    read = context.read
    yield ([need(*read.items_like(r"botania:apothecary_.*")), read.slot({"fluid": "minecraft:water", "amount": 1000}),
            read.slot(recipe["reagent"])] + [read.slot(entry) for entry in recipe["ingredients"]],
           [read.output(recipe["output"])])


def runic_altar(recipe, context):
    read = context.read
    slots = [need("botania:runic_altar"), need("@mana"), need(WAND),
             read.slot(recipe.get("reagent", {"item": "botania:livingrock"}))]
    slots += [read.slot(entry, consumed=not _is_rune(entry)) for entry in recipe["ingredients"]]
    yield slots, [read.output(recipe["output"])]


def _is_rune(entry):
    # The altar gives runes back.
    return isinstance(entry, dict) and str(entry.get("item")).startswith("botania:rune_")


# The brewery fills an empty container with a brew, and the filled one is another item.
BREW_CONTAINERS = {"botania:vial": "botania:brew_vial", "botania:flask": "botania:brew_flask"}


def brew(recipe, context):
    """A brew is the filled container with the key of the brew, written as in Reader.brewed."""
    read = context.read
    for empty, full in BREW_CONTAINERS.items():
        yield ([need("botania:brewery"), need("@mana"), Slot((empty,), 1, True)]
               + [read.slot(entry) for entry in recipe["ingredients"]], [(brewed(full, recipe["brew"]), 1)])


def mana_infusion(recipe, context):
    slots = [need("botania:mana_pool"), need("@mana"), context.read.slot(recipe["input"])]
    if "catalyst" in recipe:
        slots.append(need(*context.read.block_state(recipe["catalyst"])))
    yield slots, [context.read.output(recipe["output"])]


def elven_trade(recipe, context):
    slots = [need("botania:alfheim_portal"), need("botania:natura_pylon", amount=2), need("@mana")]
    yield (slots + [context.read.slot(entry) for entry in recipe["ingredients"]],
           [context.read.output(entry) for entry in entries(recipe["output"])])


def terra_plate(recipe, context):
    slots = [need("botania:terra_plate"), need("@mana")]
    yield slots + [context.read.slot(entry) for entry in recipe["ingredients"]], [context.read.output(recipe["result"])]


def flower(name, *needs):
    """A flower that turns one block in the world into another."""
    def adapt(recipe, context):
        slots = [need(name), *map(need, needs), Slot(context.read.block_state(recipe["input"]), 1, True)]
        yield slots, [(context.read.block_state(recipe["output"])[0], 1)]
    return adapt


ADAPTERS = {
    "botania:petal_apothecary": petal_apothecary,
    "botania:runic_altar": runic_altar,
    "botania:brew": brew,
    "botania:mana_infusion": mana_infusion,
    "botania:elven_trade": elven_trade,
    "botania:terra_plate": terra_plate,
    "botania:pure_daisy": flower("botania:pure_daisy"),
    "botania:state_copying_pure_daisy": flower("botania:pure_daisy"),
    "botania:orechid": flower("botania:orechid", "@mana"),
    "botania:orechid_ignem": flower("botania:orechid_ignem", "@mana"),
    "botania:marimorphosis": flower("botania:marimorphosis", "@mana"),
    # Crafting recipes that add NBT, copy it, or differ for Garden of Glass worlds.
    "botania:nbt_output_wrapper": wrapped("recipe"),
    "botania:gog_alternation": wrapped("base"),
    "botania:armor_upgrade": crafting,
    "botania:mana_upgrade": crafting,
    "botania:mana_upgrade_shapeless": crafting,
    "botania:twig_wand": crafting,
    "botania:water_bottle_matching_shaped": crafting,
}

# These have their logic in code and only change an item that the player already has. The
# last two make a player's head and the elven version of the lexicon.
IGNORED = {"botania:" + name for name in (
    "ancient_will_attach", "black_hole_talisman_extract", "composite_lens", "cosmetic_attach", "cosmetic_remove",
    "keep_ivy", "laputa_shard_upgrade", "lens_dye", "mana_gun_add_clip", "mana_gun_add_lens", "mana_gun_remove_lens",
    "merge_vial", "phantom_ink_apply", "spell_cloth_apply", "split_lens", "terra_pick_tipping",
    "runic_altar_head", "elven_trade_lexicon")}
