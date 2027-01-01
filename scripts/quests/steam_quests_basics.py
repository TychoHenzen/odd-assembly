from quest_data import check, gate, item, quest, reward

QUESTS = [
    quest("tools", "GregTech Tools", 3.8359375, 17.2421875, item("gtceu:iron_hammer"),
          after=["island/logs"],
          text="GregTech recipes need tools in the crafting grid: a hammer, a file, a wrench and a mortar."),
    quest("wrench", "Wrench", 6.53125, 6.84375, item("gtceu:bronze_wrench"), after=["odd2/plate_anvil"],
          text="Wrench machines to rotate them, set their output side or pick them up."),
    gate("coke_oven", "Coke Oven", 1.9609375, 15.3671875, item("gtceu:coke_oven"), after=["tools", "odd2/coke_bricks"],
         text=["The coke oven turns coal into coke oven coke and gives creosote as well. "
               "Its bricks bake over campfires, not in a "
               "furnace.",
               "To automate it, feed coal through an input bus and collect coke from an output bus. Pump creosote from "
               "the fluid output into a tank for the liquid boiler and treated wood."]),
    quest("pbf", "Primitive Blast Furnace", 1.9609375, 2.8515625, item("gtceu:primitive_blast_furnace"),
          after=["coke_oven", "odd2/firebricks"],
          text="Iron and coke go in, steel comes out, slowly. Build a second one next to it as soon as you can. "
               "They may "
               "share a wall, and firebricks are cheap once the kiln runs."),
    gate("steel", "Steel", 6.40625, 10.921875, item("gtceu:steel_ingot", 16), after=["pbf"],
         text=["Steel is the way out of the steam age. Machine casings, mechanisms, frame boxes and vacuum tubes all "
               "take it.",
               "Your first LV machines need more than a stack of it. Let the blast furnace run while you build the "
               "Create lines, because it takes minutes for each ingot."],
         choice=[reward("gtceu:firebricks", 8), reward("gtceu:coke_gem", 16), reward("minecraft:campfire", 8)]),
    quest("boiler", "Steam Power", 6.40625, 14.671875, item("gtceu:lp_steam_solid_boiler"),
          after=["tools", "sifting/bronze"],
          text="Boilers burn fuel to make steam for steam machines. Never let a hot boiler run dry before "
               "adding water. Claim the bronze coin reward to open a 3-by-3 chunk building area."),
    quest("macerator", "Steam Macerator", 0.75, 13.828125, item("gtceu:lp_steam_macerator"), after=["odd2/plate_anvil"],
          text="Grinds raw ore into crushed ore, which gives more metal than smelting the raw ore does."),
    quest("alloy", "Steam Alloy Smelter", 0.5859375, 1.4140625, item("gtceu:lp_steam_alloy_smelter"),
          after=["odd2/plate_anvil"],
          text="Two things go in and one comes out: bronze, glass, rubber and red alloy. It makes better use of "
               "copper and tin than a crafting grid does. With a mold it also casts plates and gears."),
    gate("rock_crusher", "Steam Rock Crusher", 4.53125, 14.671875, item("odd:crushed_rock", 16),
         after=["boiler", "odd2/ore_anvil", "odd2/diamonds"],
         text=["The steam rock crusher turns cobblestone into crushed rock. The forged steel plate recipe needs it, "
               "and "
               "nothing else makes this batch.",
               "To automate it, feed cobblestone from a chest into the crusher and collect crushed rock below it with "
               "a hopper. Give the crusher steam from a boiler."]),
    gate("forge_hammer", "Steam Forge Hammer", 4.53125, 12.796875, item("odd:forged_steel_plate", 16),
         after=["coke_oven", "rock_crusher", "steel", "odd2/diamonds"],
         text=["The forge hammer makes a forged steel plate from steel, coke oven coke and crushed rock. "
               "A crafting grid cannot "
               "make this plate.",
               "To automate it, feed all three items from filtered chests into the steam forge hammer and collect the "
               "plates from its output. Keep the coke oven and rock crusher stocked, because every plate takes both."]),
    quest("compressor", "Steam Compressor", 7.78125, 14.671875, item("gtceu:lp_steam_compressor"),
          after=["boiler", "sifting/dust"],
          text="It presses fireclay for your firebricks, and it makes blocks and plates of softer things. "
               "The kiln waits for this machine."),
    quest("extractor", "Steam Extractor", 1.9609375, 1.4140625,item("gtceu:lp_steam_extractor"), after=["pbf", "alloy"],
          text="It squeezes nearly three times as much rubber out of latex as a furnace does. "
               "Every cable that does not come from a pool profits from it."),
    quest("tap", "Tree Tap", 7.9453125, 17.2421875, item("treetap:tap"), after=["tools", "island/flint_mesh"],
          text=["Rubber starts as latex from jungle trees. Sifting dirt with a string mesh gives jungle saplings.",
                "Put a tap on the side of a jungle log and click the tap with an empty bucket to hang the bucket "
                "under it. One log can hold four taps."]),
    quest("latex", "Latex", 17.2890625, 17.2421875, item("odd:latex_bucket"), after=["tap"],
          text="The bucket fills in two minutes. Click it with an empty bucket to take the latex. The hanging bucket "
               "stays there and fills again."),
    quest("latex_block", "Setting the Latex", 17.2890625, 4.0078125, item("odd:latex_block"), after=["latex"],
          text="Pour the latex into an Ex Nihilo barrel and add one tiny pile of sulfur dust, which you get by "
               "sifting dust. The latex sets into a block at once."),
    quest("rubber", "Rubber", 14.6953125, 1.4140625,[item("gtceu:sticky_resin", 8), item("gtceu:rubber_plate", 2)],
          after=["extractor", "latex_block"],
          text=["A latex block crafts into four sticky resin, which you need for resistors.",
                "For rubber, turn the block into raw rubber pulp. A furnace gives three from each block, and an "
                "extractor gives eight. An alloy smelter makes rubber ingots from raw rubber and sulfur, and with a "
                "plate mold it presses two ingots into a plate. Conveyors, thick cables and wiring harnesses "
                "need the plates. "
                "Thin cables can also take their coat straight from a pool of latex."]),
    quest("latex_turtle", "Automate the Latex", 17.2890625, 2.6640625, check(),
          after=["latex_block", "miniature/turtle"],
          text=["Circuit boards, cables, rubber and later the chips all start with latex, so tap many trees "
                "and let a turtle do the rounds. A "
                "turtle needs a precision mechanism, which comes later in this chapter.",
                "Put the turtle on the ground with the hanging bucket in front of it and a barrel on its left. Put a "
                "chest with empty buckets and tiny piles of sulfur dust on top of it, and a chest for the latex blocks "
                "below it.",
                "Open the turtle and type latex. It needs no fuel, and it waits until the bucket is full. "
                "To start the "
                "program again after a restart, type edit startup and write shell.run(\"latex\") into the file.",
                "Tick this quest when your turtle works."]),
]
