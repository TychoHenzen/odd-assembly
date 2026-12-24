"""What the shop sells, and the generator of its chapters.

Every entry is (item, amount, title). Its price comes from prices.py. A buy quest opens
after the first quest that asks for the item, so the shop only sells what the player has
made before. To sell something new, some quest must ask for it.

What an unusual craft makes is not for sale: machine casings and hulls, frames,
mechanisms, runes, slates, blank runes, manasteel, livingrock, livingwood, latex, Lychee's
diamonds, clad steel, charged certus, coils, machine cores, wafers and junctions. Their materials are cheap, so the shop would be easier than
automating them (docs/ROADMAP.md, section 3, rule 2). An item that only contains one of
them, such as a circuit, may be sold.
"""
from types import SimpleNamespace

from quest_data import check, item, quest, reward

GROUP = "shop"
COLUMNS = 8
# The highest coin that a price or a reward may use. A player holds no coin of a tier that they
# have not reached, so only the HV shop and the HV chapter go above aluminium.
MV_COIN = "odd:aluminium_coin"
TOP_COIN = {"hv": "odd:stainless_steel_coin"}

SHOP = [
    ("steam", "Shop: Steam Age", "odd:bronze_coin", {
        "Raw Materials": [
            ("exnihilosequentia:iron_pieces", 16, "Iron Pieces"),
            ("exnihilosequentia:copper_pieces", 16, "Copper Pieces"),
            ("exnihilosequentia:tin_pieces", 16, "Tin Pieces"),
            ("exnihilosequentia:lead_pieces", 16, "Lead Pieces"),
            ("exnihilosequentia:nickel_pieces", 16, "Nickel Pieces"),
            ("exnihilosequentia:gold_pieces", 8, "Gold Pieces"),
            ("exnihilosequentia:silver_pieces", 8, "Silver Pieces"),
            ("minecraft:redstone", 16, "Redstone Dust"),
            ("gtceu:raw_sulfur", 8, "Raw Sulfur"),
            ("exnihilosequentia:crushed_andesite", 32, "Crushed Andesite"),
            ("exnihilosequentia:crushed_diorite", 32, "Crushed Diorite"),
            ("exnihilosequentia:crushed_granite", 32, "Crushed Granite"),
            ("allthecompressed:gravel_1x", 8, "Compressed Gravel"),
            ("minecraft:oak_log", 32, "Oak Logs"),
        ],
        "Components": [
            ("gtceu:bronze_ingot", 16, "Bronze Ingots"),
            ("gtceu:steel_ingot", 16, "Steel Ingots"),
            ("gtceu:rubber_plate", 8, "Rubber Sheets"),
            ("create:andesite_alloy", 16, "Andesite Alloy"),
            ("create:brass_casing", 4, "Brass Casings"),
            ("create:mechanical_crafter", 4, "Mechanical Crafters"),
            ("create:mechanical_press", 1, "Mechanical Press"),
            ("create:deployer", 1, "Deployer"),
        ],
        "Quality of Life": [
            ("exnihilosequentia:iron_mesh", 1, "Iron Mesh"),
            ("exnihilosequentia:diamond_mesh", 1, "Diamond Mesh"),
            ("functionalstorage:oak_1", 4, "Drawers"),
            ("functionalstorage:copper_upgrade", 1, "Copper Drawer Upgrade"),
            ("functionalstorage:gold_upgrade", 1, "Gold Drawer Upgrade"),
            ("functionalstorage:diamond_upgrade", 1, "Diamond Drawer Upgrade"),
            ("toms_storage:ts.storage_terminal", 1, "Storage Terminal"),
            ("toms_storage:ts.inventory_connector", 1, "Inventory Connector"),
            ("create:item_vault", 4, "Item Vaults"),
            ("treetap:tap", 1, "Tree Tap"),
        ],
    }),
    ("lv", "Shop: Low Voltage", "odd:steel_coin", {
        "Raw Materials": [
            ("gtceu:raw_aluminium", 16, "Raw Aluminium"),
            ("gtceu:raw_realgar", 8, "Raw Realgar"),
            ("gtceu:raw_sphalerite", 8, "Raw Sphalerite"),
        ],
        "Components": [
            ("gtceu:tin_single_cable", 16, "Tin Cables"),
            ("gtceu:basic_electronic_circuit", 4, "Basic Electronic Circuits"),
            ("gtceu:lv_electric_motor", 2, "LV Electric Motors"),
            ("gtceu:powderbarrel", 4, "Powderbarrels"),
        ],
        "Quality of Life": [
            ("toms_storage:ts.crafting_terminal", 1, "Crafting Terminal"),
            ("functionalstorage:storage_controller", 1, "Storage Controller"),
            ("createaddition:electric_motor", 1, "Create Electric Motor"),
            ("computercraft:turtle_normal", 1, "Turtle"),
            ("computercraft:turtle_advanced", 1, "Advanced Turtle"),
            ("advancedperipherals:chunk_controller", 1, "Chunk Controller"),
            ("extendedcrafting:basic_auto_table", 1, "Basic Auto Table"),
        ],
    }),
    ("mv", "Shop: Medium Voltage", "odd:aluminium_coin", {
        "Raw Materials": [
            ("gtceu:raw_cobaltite", 8, "Raw Cobaltite"),
            ("gtceu:raw_vanadium_magnetite", 8, "Raw Vanadium Magnetite"),
            ("gtceu:raw_platinum", 4, "Raw Platinum"),
            ("gtceu:certus_quartz_gem", 32, "Certus Quartz"),
            ("ae2:sky_dust", 16, "Sky Stone Dust"),
        ],
        "Components": [
            ("gtceu:aluminium_ingot", 16, "Aluminium Ingots"),
            ("gtceu:good_electronic_circuit", 2, "Good Electronic Circuits"),
            ("gtceu:basic_integrated_circuit", 4, "Basic Integrated Circuits"),
            ("gtceu:mv_electric_motor", 2, "MV Electric Motors"),
            ("ae2:logic_processor", 4, "Logic Processors"),
            ("ae2:engineering_processor", 4, "Engineering Processors"),
            ("ae2:calculation_processor", 4, "Calculation Processors"),
        ],
        "Quality of Life": [
            ("functionalstorage:netherite_upgrade", 1, "Netherite Drawer Upgrade"),
            ("toms_storage:ts.adv_wireless_terminal", 1, "Advanced Wireless Terminal"),
            ("extendedcrafting:advanced_auto_table", 1, "Advanced Auto Table"),
            ("ae2:item_storage_cell_1k", 1, "1k Storage Cell"),
            ("ae2:item_storage_cell_4k", 1, "4k Storage Cell"),
            ("ae2:blank_pattern", 16, "Blank Patterns"),
            ("ae2:crafting_accelerator", 1, "Co-Processor"),
            ("merequester:requester", 1, "ME Requester"),
            ("ae2netanalyser:network_analyser", 1, "Network Analyser"),
        ],
    }),
    ("hv", "Shop: High Voltage", "odd:stainless_steel_coin", {
        "Components": [
            ("gtceu:stainless_steel_ingot", 16, "Stainless Steel Ingots"),
            ("gtceu:hv_electric_motor", 8, "HV Electric Motors"),
        ],
        "Quality of Life": [
            ("ae2:item_storage_cell_16k", 1, "16k Storage Cell"),
            ("expatternprovider:ex_pattern_provider", 4, "Extended Pattern Providers"),
        ],
    }),
]

HELP = ("Click a coin task to pay, then take your goods. A quest here opens when you have made the item yourself, and you "
        "can buy it again and again. Coins must be in your inventory, not in your wallet, and an ATM gives change.")


def first_quests(modules):
    """Returns {item: (chapter, key)} of the first quest that asks for each item. Chapters and
    their quests are in the order a player meets them, but a quest that another one depends
    on always comes first."""
    quests = {(chapter, entry["key"]): entry for chapter, module in modules.items() for entry in module.QUESTS}
    first, seen = {}, set()

    def visit(where):
        if where in seen or where not in quests:
            return
        seen.add(where)
        for name in quests[where]["after"]:
            visit(tuple(name.split("/", 1)) if "/" in name else (where[0], name))
        for task in quests[where]["tasks"]:
            if task["type"] == "item":
                first.setdefault(task["item"], where)

    for where in quests:
        visit(where)
    return first


def build(modules, prices):
    """Returns ({chapter key: chapter}, problems). An item that no quest asks for or that has no cost is left out."""
    first = first_quests(modules)
    chapters, problems = {}, []
    for key, title, icon, groups in SHOP:
        quests, y = [], 0
        for group, entries in groups.items():
            heading = group.lower().replace(" ", "_")
            quests.append(quest(heading, group, 0, y, check(), text=HELP, icon=entries[0][0]))
            for index, (sold, count, name) in enumerate(entries):
                missing = [what for what, known in (("no quest asks for it", first), ("it has no cost", prices.cost))
                           if sold not in known]
                if missing:
                    problems.append(f"shop {key}: cannot sell {sold}, because {' and '.join(missing)}")
                    continue
                quests.append(quest(
                    "buy_" + sold.replace(":", "_"), f"{count} {name}" if count > 1 else name,
                    1.5 + index % COLUMNS, y + index // COLUMNS,
                    [item(coin, amount, consume=True)
                     for coin, amount in prices.price(sold, count, TOP_COIN.get(key, MV_COIN))],
                    after=["/".join(first[sold])], rewards=reward(sold, count, team=True), icon=sold, repeat=True))
            y += (len(entries) - 1) // COLUMNS + 2
        # In a linear chapter nobody can pay for a quest that is still locked.
        chapters[f"shop_{key}"] = SimpleNamespace(TITLE=title, ICON=icon, GROUP=GROUP, QUESTS=quests, LINEAR=True)
    return chapters, problems


def add_rewards(modules, prices):
    """Adds a coin reward to every quest that asks for items. They go last, because the order
    of rewards decides their IDs."""
    problems = []
    for chapter, module in modules.items():
        for entry in module.QUESTS:
            stacks = [(task["item"], task["count"]) for task in entry["tasks"] if task["type"] == "item"]
            unknown = [name for name, _ in stacks if name not in prices.cost]
            problems += [f"{chapter}/{entry['key']}: {name} has no cost, so give its raw materials a value in values.py"
                         for name in unknown]
            if stacks and not unknown and not entry["repeat"]:
                top = getattr(module, "COIN", MV_COIN)
                entry["rewards"] += [reward(coin, count, team=True) for coin, count in prices.reward(stacks, top)]
    return problems
