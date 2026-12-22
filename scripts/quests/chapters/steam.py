from quest_data import item, quest

TITLE = "3. Steam Age"
ICON = "gtceu:lp_steam_solid_boiler"
GROUP = "milestone1"

QUESTS = [
    quest("tools", "GregTech Tools", 0, 0, item("gtceu:iron_hammer"),
          text="GregTech recipes need tools in the crafting grid: a hammer, a file, a wrench and a mortar."),
    quest("wrench", "Wrench", 0, 1.5, item("gtceu:bronze_wrench"), after=["tools"],
          text="Wrench machines to rotate them, set their output side or pick them up."),
    quest("coke_oven", "Coke Oven", 2, -1.5, item("gtceu:coke_oven"), after=["tools"],
          text="Your first multiblock. It turns logs into charcoal and coal into coke."),
    quest("pbf", "Primitive Blast Furnace", 4, -1.5, item("gtceu:primitive_blast_furnace"), after=["coke_oven"],
          text="Iron and coke go in, steel comes out, slowly."),
    quest("steel", "Steel", 6, -1.5, item("gtceu:steel_ingot", 16), after=["pbf"]),
    quest("boiler", "Steam Power", 2, 0, item("gtceu:lp_steam_solid_boiler"), after=["tools"],
          text="Boilers burn fuel to make steam for steam machines. Never let a hot boiler run dry before "
               "adding water."),
    quest("macerator", "Steam Macerator", 4, 0, item("gtceu:lp_steam_macerator"), after=["boiler"],
          text="Grinds raw ore into crushed ore, which gives more metal than smelting the raw ore does."),
    quest("alloy", "Steam Alloy Smelter", 4, 1.5, item("gtceu:lp_steam_alloy_smelter"), after=["boiler"]),
    quest("forge_hammer", "Steam Forge Hammer", 4, 3, item("gtceu:lp_steam_forge_hammer"), after=["boiler"]),
    quest("compressor", "Steam Compressor", 6, 1.5, item("gtceu:lp_steam_compressor"), after=["boiler"]),
    quest("extractor", "Steam Extractor", 6, 3, item("gtceu:lp_steam_extractor"), after=["boiler"]),
    quest("rubber", "Rubber", 8, 3, item("gtceu:sticky_resin", 8), after=["extractor"],
          text="Placeholder: where rubber comes from on a skyblock island is not decided yet."),
    quest("hp_boiler", "High Pressure Steam", 8, 0, item("gtceu:hp_steam_solid_boiler"), after=["boiler", "steel"],
          text="Steel boilers make steam twice as fast."),
    quest("drawer_upgrades", "Bigger Drawers", 2, 3,
          [item("functionalstorage:copper_upgrade"), item("functionalstorage:gold_upgrade")], after=["wrench"],
          text="Upgrades let a drawer hold more. The copper upgrade is made of bronze plates here, and the "
               "gold upgrade is made of wrought iron plates."),
    quest("steel_drawers", "Steel Drawers", 8, -1.5, item("functionalstorage:diamond_upgrade"),
          after=["steel", "drawer_upgrades"],
          text="The diamond upgrade is made of steel plates here, and it needs a gold upgrade."),
]
