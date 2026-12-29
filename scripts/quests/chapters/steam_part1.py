from quest_data import check, gate, item, quest, reward

QUESTS = [
    quest("tools", "GregTech Tools", 0, 7.5, item("gtceu:iron_hammer"),
          after=["island/logs"],
          text="GregTech recipes need tools in the crafting grid: a hammer, a file, a wrench and a mortar."),
    quest("wrench", "Wrench", 2, 4.5, item("gtceu:bronze_wrench"), after=["odd2/plate_anvil"],
          text="Wrench machines to rotate them, set their output side or pick them up."),
    quest("coke_oven", "Coke Oven", 4, 5.25, item("gtceu:coke_oven"), after=["tools", "odd2/coke_bricks"],
          text=["Your first multiblock. It turns logs into charcoal and coal into coke, and gives creosote as well. Its "
                "bricks bake over campfires, not in a furnace.",
                "Do not throw the creosote away. It burns in a liquid boiler and it turns planks into treated wood."]),
    quest("pbf", "Primitive Blast Furnace", 8, 3, item("gtceu:primitive_blast_furnace"), after=["coke_oven", "odd2/firebricks"],
          text="Iron and coke go in, steel comes out, slowly. Build a second one next to it as soon as you can. They may "
               "share a wall, and firebricks are cheap once the kiln runs."),
    gate("steel", "Steel", 14, 2.25, item("gtceu:steel_ingot", 16), after=["pbf"],
         text=["Steel is the way out of the steam age. Machine casings, mechanisms, frame boxes and vacuum tubes all "
               "take it.",
               "Your first LV machines need more than a stack of it. Let the blast furnace run while you build the "
               "Create lines, because it takes minutes for each ingot."],
         choice=[reward("gtceu:firebricks", 8), reward("gtceu:coke_gem", 16), reward("minecraft:campfire", 8)]),
    quest("boiler", "Steam Power", 8, 7.5, item("gtceu:lp_steam_solid_boiler"), after=["tools", "sifting/bronze"],
          text="Boilers burn fuel to make steam for steam machines. Never let a hot boiler run dry before "
               "adding water."),
    quest("macerator", "Steam Macerator", 12, 7.5, item("gtceu:lp_steam_macerator"), after=["odd2/plate_anvil"],
          text="Grinds raw ore into crushed ore, which gives more metal than smelting the raw ore does."),
    quest("alloy", "Steam Alloy Smelter", 12, 5.25, item("gtceu:lp_steam_alloy_smelter"), after=["odd2/plate_anvil"],
          text="Two things go in and one comes out: bronze, glass, rubber and red alloy. It makes better use of copper and tin than a crafting grid does. With a mold it also casts plates and gears."),
    quest("forge_hammer", "Steam Forge Hammer", 10, 11.25, item("gtceu:lp_steam_forge_hammer"),
          after=["odd2/ore_anvil"],
          text="It crushes cobblestone into gravel, gravel into sand and sand into dust, without your arm. Three ingots become two plates. For whole blocks of metal, a falling anvil does better."),
    quest("compressor", "Steam Compressor", 10, 4.5, item("gtceu:lp_steam_compressor"),
          after=["boiler", "sifting/dust"],
          text="It presses fireclay for your firebricks, and it makes blocks and plates of softer things. The kiln waits for this machine."),
    quest("extractor", "Steam Extractor", 14, 5,item("gtceu:lp_steam_extractor"), after=["pbf", "alloy"],
          text="It squeezes nearly three times as much rubber out of latex as a furnace does. Every cable that does not come from a pool profits from it."),
    quest("tap", "Tree Tap", 4, 8.25, item("treetap:tap"), after=["tools", "island/flint_mesh"],
          text=["Rubber starts as latex from jungle trees. Sifting dirt with a string mesh gives jungle saplings.",
                "Put a tap on the side of a jungle log and click the tap with an empty bucket to hang the bucket "
                "under it. One log can hold four taps."]),
    quest("latex", "Latex", 6, 11.25, item("odd:latex_bucket"), after=["tap"],
          text="The bucket fills in two minutes. Click it with an empty bucket to take the latex. The hanging bucket "
               "stays there and fills again."),
    quest("latex_block", "Setting the Latex", 12, 13.5, item("odd:latex_block"), after=["latex"],
          text="Pour the latex into an Ex Nihilo barrel and add one tiny pile of sulfur dust, which you get by "
               "sifting dust. The latex sets into a block at once."),
    quest("rubber", "Rubber", 15.75, 9.75,[item("gtceu:sticky_resin", 8), item("gtceu:rubber_plate", 2)],
          after=["extractor", "latex_block"],
          text=["A latex block crafts into four sticky resin, which you need for resistors.",
                "For rubber, turn the block into raw rubber pulp. A furnace gives three from each block, and an "
                "extractor gives eight. An alloy smelter makes rubber ingots from raw rubber and sulfur, and with a "
                "plate mold it presses two ingots into a plate. Conveyors, thick cables and wiring harnesses need the plates. "
                "Thin cables can also take their coat straight from a pool of latex."]),
    quest("latex_turtle", "Automate the Latex", 14, 12.75, check(), after=["latex_block", "miniature/turtle"],
          text=["Circuit boards, cables, rubber and later the chips all start with latex, so tap many trees and let a turtle do the rounds. A "
                "turtle needs a precision mechanism, which comes later in this chapter.",
                "Put the turtle on the ground with the hanging bucket in front of it and a barrel on its left. Put a "
                "chest with empty buckets and tiny piles of sulfur dust on top of it, and a chest for the latex blocks "
                "below it.",
                "Open the turtle and type latex. It needs no fuel, and it waits until the bucket is full. To start the "
                "program again after a restart, type edit startup and write shell.run(\"latex\") into the file.",
                "Tick this quest when your turtle works."]),
    quest("andesite_alloy", "Andesite Alloy", 2, 12, item("create:andesite_alloy", 16),
          after=["tools", "island/string_mesh"],
          text="Create builds its machines from andesite alloy, which takes andesite and iron or zinc nuggets. "
               "Create runs on rotation, not on steam or electricity."),
    quest("water_wheel", "Water Wheel", 4, 14.25, item("create:water_wheel"), after=["andesite_alloy"],
          text=["Water that flows past the wheel turns it. Carry the rotation to your machines with shafts and "
                "cogwheels.",
                "Water wheels, windmills and steam engines are weaker in this pack than you may know them. One "
                "water wheel runs one mixer, once cogwheels have brought it up to 32 RPM."]),
    quest("mechanical_press", "Press and Mixer", 14, 15.75,
          [item("create:mechanical_press"), item("create:mechanical_mixer"), item("create:basin")],
          after=["water_wheel", "odd2/plate_anvil"],
          text="The press makes plates, and the mixer makes alloys such as brass in a basin. Both work without steam. "
               "The MV mechanism quests below show what else these machines make."),
    gate("create_grinding", "Crushing Wheels and Millstone", 25, 5,
         [item("create:crushing_wheel", 2), item("create:millstone"), item("odd:mv_grit")],
         after=["crafters", "pbf", "odd2/firebricks"], hide_lines=True,
         text=["An iron ingot between crushing wheels, or andesite alloy in a millstone, makes the grit used in every "
               "MV mechanism. Put the item into a millstone by hand, or drop it between the wheels.",
               "To automate it, feed a millstone from a chest with a funnel and carry the grit away on a belt. For "
               "crushing wheels, run a belt between the wheels and use funnels to feed and collect the grit."]),
]
