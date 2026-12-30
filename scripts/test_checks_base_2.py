# ruff: noqa: F401
from test_checks_base_1 import COIL_START, ENDLESS, HV_POLARIZER, NamedTuple, Solver, coil, rule, types


def coil_rules():
    return [
        rule("createaddition:crafting/tesla_coil", [coil.ROD, "a:plate"], coil.COIL),
        rule(coil.STRIKE, ["a:lightning_rod", "a:rod"], coil.ROD),
        rule(coil.POLARIZER, [HV_POLARIZER, "a:rod"], coil.ROD),
        rule("odd:hv_polarizer", [coil.ROD], HV_POLARIZER),
        rule(coil.OWN_RECIPE, [coil.COIL, "a:rod"], coil.ROD),
    ]


def solve_coil(rules, drop):
    return Solver([entry for entry in rules if entry.name not in drop], dict.fromkeys(COIL_START, ENDLESS))


def lost_by_a_ban(solver, keys):
    """The keys among `keys` that a player cannot reach with this solver, which has a key banned."""
    return {key for key in keys if not solver.reaches(key)}


def held_by_masks(masks, tracked, banned):
    """The keys whose essentials mask holds `banned`."""
    return {key for key in tracked if masks[key] >> tracked[banned] & 1}


class BookQuest(NamedTuple):
    """One quest of a test book: its ID, title, the items it asks for, the IDs it needs and extra fields."""

    number: str
    title: str
    keys: list
    deps: tuple = ()
    more: dict = types.MappingProxyType({})


def book_entry(spec):
    """The quest as read_quests gives it, from a tuple that BookQuest takes."""
    number, title, keys, deps, more = BookQuest(*spec)
    tasks = [{"type": "item", "item": key} for key in keys]
    return {"id": number, "title": title, "tasks": tasks, "dependencies": list(deps), **more}


def required_askers(askers, waited_for):
    """The askers that a player cannot skip and that a quest waits for (`waited_for` holds their IDs)."""
    return [other for other in askers if not other.optional and other.id in waited_for]


def lines_behind(chapter_book, name):
    """Every quest that `name` waits for along any line, even one that only a route opens."""
    found, todo = set(), [name]
    while todo:
        new = set(chapter_book[todo.pop()].after) - found
        found |= new
        todo.extend(new)
    return found


PIECES_WITHOUT_MESH = (
    "the quest 1. One / Iron Pieces cannot be done without a:mesh, which 1. One / Flint Mesh "
    "asks for, and it does not come after that quest"
)
SOLD_BEFORE = {
    "steam": """
        exnihilosequentia:iron_pieces exnihilosequentia:copper_pieces exnihilosequentia:tin_pieces
        exnihilosequentia:lead_pieces exnihilosequentia:nickel_pieces exnihilosequentia:gold_pieces
        exnihilosequentia:silver_pieces minecraft:redstone gtceu:raw_sulfur exnihilosequentia:crushed_andesite
        exnihilosequentia:crushed_diorite exnihilosequentia:crushed_granite allthecompressed:gravel_1x
        minecraft:oak_log gtceu:bronze_ingot gtceu:steel_ingot gtceu:rubber_plate create:andesite_alloy
        create:brass_casing create:mechanical_crafter create:mechanical_press create:deployer
        exnihilosequentia:iron_mesh exnihilosequentia:diamond_mesh functionalstorage:oak_1
        functionalstorage:copper_upgrade functionalstorage:gold_upgrade functionalstorage:diamond_upgrade
        toms_storage:ts.storage_terminal toms_storage:ts.inventory_connector create:item_vault treetap:tap""",
    "lv": """
        gtceu:raw_aluminium gtceu:raw_realgar gtceu:raw_sphalerite gtceu:tin_single_cable
        gtceu:basic_electronic_circuit gtceu:lv_electric_motor gtceu:powderbarrel toms_storage:ts.crafting_terminal
        functionalstorage:storage_controller createaddition:electric_motor computercraft:turtle_normal
        computercraft:turtle_advanced advancedperipherals:chunk_controller extendedcrafting:basic_auto_table""",
    "mv": """
        gtceu:raw_cobaltite gtceu:raw_vanadium_magnetite gtceu:raw_platinum gtceu:certus_quartz_gem ae2:sky_dust
        gtceu:aluminium_ingot gtceu:good_electronic_circuit gtceu:basic_integrated_circuit gtceu:mv_electric_motor
        ae2:logic_processor ae2:engineering_processor ae2:calculation_processor functionalstorage:netherite_upgrade
        toms_storage:ts.adv_wireless_terminal extendedcrafting:advanced_auto_table ae2:item_storage_cell_1k
        ae2:item_storage_cell_4k ae2:blank_pattern ae2:crafting_accelerator merequester:requester
        ae2netanalyser:network_analyser""",
    "hv": """
        gtceu:stainless_steel_ingot gtceu:hv_electric_motor ae2:item_storage_cell_16k
        expatternprovider:ex_pattern_provider""",
}
SOLD_BEFORE = {page: set(text.split()) for page, text in SOLD_BEFORE.items()}
LATER_TIERS = {
    "shop_steam": {"lv", "mv", "hv", "ev"},
    "shop_lv": {"mv", "hv", "ev"},
    "shop_mv": {"hv", "ev"},
    "shop_hv": {"ev"},
}
