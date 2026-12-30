from quest_data import check, gate, item, quest, reward

TITLE = "3. Steam Age"
ICON = "gtceu:lp_steam_solid_boiler"
GROUP = "milestone1"

QUESTS = [
    quest("tools", "GregTech Tools", 0, 7.5, item("gtceu:iron_hammer"),
          after=["island/logs"],
          text="GregTech recipes need tools in the crafting grid: a hammer, a file, a wrench and a mortar."),
    quest("wrench", "Wrench", 2, 4.5, item("gtceu:bronze_wrench"), after=["odd2/plate_anvil"],
          text="Wrench machines to rotate them, set their output side or pick them up."),
    gate("coke_oven", "Coke Oven", 4, 5.25, item("gtceu:coke_oven"), after=["tools", "odd2/coke_bricks"],
         text=["The coke oven turns coal into coke oven coke and gives creosote as well. "
               "Its bricks bake over campfires, not in a "
               "furnace.",
               "To automate it, feed coal through an input bus and collect coke from an output bus. Pump creosote from "
               "the fluid output into a tank for the liquid boiler and treated wood."]),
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
               "adding water. Claim the bronze coin reward to open a 3-by-3 chunk building area."),
    quest("macerator", "Steam Macerator", 12, 7.5, item("gtceu:lp_steam_macerator"), after=["odd2/plate_anvil"],
          text="Grinds raw ore into crushed ore, which gives more metal than smelting the raw ore does."),
    quest("alloy", "Steam Alloy Smelter", 12, 5.25, item("gtceu:lp_steam_alloy_smelter"), after=["odd2/plate_anvil"],
          text="Two things go in and one comes out: bronze, glass, rubber and red alloy. It makes better use of "
               "copper and tin than a crafting grid does. With a mold it also casts plates and gears."),
    gate("rock_crusher", "Steam Rock Crusher", 13.5, 8.5, item("odd:crushed_rock", 16),
         after=["boiler", "odd2/ore_anvil", "odd2/diamonds"], hide_lines=True,
         text=["The steam rock crusher turns cobblestone into crushed rock. The forged steel plate recipe needs it, and "
               "nothing else makes this batch.",
               "To automate it, feed cobblestone from a chest into the crusher and collect crushed rock below it with "
               "a hopper. Give the crusher steam from a boiler."]),
    gate("forge_hammer", "Steam Forge Hammer", 24, 9, item("odd:forged_steel_plate", 16),
         after=["coke_oven", "rock_crusher", "steel", "odd2/diamonds"], hide_lines=True,
         text=["The forge hammer makes a forged steel plate from steel, coke oven coke and crushed rock. "
               "A crafting grid cannot "
               "make this plate.",
               "To automate it, feed all three items from filtered chests into the steam forge hammer and collect the "
               "plates from its output. Keep the coke oven and rock crusher stocked, because every plate takes both."]),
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
    gate("create_press", "Press and Basin Compaction", 27, 5,
         [item("create:mechanical_press"), item("create:basin"), item("odd:mv_pressed_core")],
         after=["create_grinding"], hide_lines=True,
         text=["By hand, put two MV mechanism grits into a basin to compact them into a core. Then press the core "
               "with a mechanical press. Both steps use rotation, not steam.",
               "To automate it, feed grit from a belt into the basin, then move the compacted core under a press. "
               "Use a funnel to take the pressed core off the belt."]),
    gate("create_mixer", "Mechanical Mixer", 29, 5,
         [item("create:mechanical_mixer"), item("odd:mv_blended_core")],
         after=["create_press"], hide_lines=True,
         text=["By hand, a mechanical mixer turns a pressed MV mechanism core and steel dust into the blended core "
               "that each MV mechanism takes. Put both ingredients in a basin under the mixer and give it rotation.",
               "To automate it, feed the ingredients into the basin with funnels and use a funnel to return the "
               "blended cores to a belt."]),
    quest("fan", "Encased Fan", 6, 13.5, item("create:encased_fan"), after=["water_wheel"],
          text=["Air that blows through water washes crushed ore. It gives purified ore, and every other piece gives two "
                "nuggets as well, which an ore washer does not do.",
                "Air that blows through soul fire turns sand into soul sand. To automate either one, run a belt past "
                "the front of the fan and let a funnel put the results into a chest."]),
    quest("vault", "Item Vault", 4, 12, item("create:item_vault", 4), after=["andesite_alloy", "odd2/plate_anvil"],
          text=["Vaults are the pack's big chests, and they are made of bronze plates here. Place them next to each "
                "other and they join into one inventory, up to three blocks wide, three blocks high and nine blocks "
                "long.",
                "Connect Tom's inventory connector to a vault, and your storage terminal shows what it holds."]),
    quest("blaze_burner", "Catch a Blaze", 16, 15.75, item("create:blaze_burner"), after=["mechanical_press"],
          text=["Mixing brass needs heat. Craft an empty blaze burner, let a blaze doll make a blaze in a barrel of "
                "lava, and click the blaze with the empty burner.",
                "The caught blaze heats a basin above it while you feed it coal or charcoal."]),
    quest("crafters", "Mechanical Crafters", 20, 10.5,
          [item("create:brass_casing"), item("create:mechanical_crafter", 3)], after=["mechanical_press"],
          text="Mechanical crafters join into a crafting grid that can be larger than 3x3. Use a wrench to point them "
               "all along one path, and give them rotation."),
    quest("saw_deployer", "Saw and Deployer", 16, 12, [item("create:mechanical_saw"), item("create:deployer")],
          after=["mechanical_press"],
          text="A saw cuts whole trees when it moves on a contraption, and it cuts wood when it stands still. A "
               "deployer uses an item just as a player does."),
    gate("lv_casing", "LV Machine Casing", 25.75, 15.75, item("gtceu:lv_machine_casing", 2),
          after=["crafters", "steel", "fan", "island/crucible"], hide_lines=True,
          text=["Every LV machine has a casing inside. The casing line uses a spout, an encased fan and a five by five "
                "wall of mechanical crafters. One craft gives two casings for sixteen steel plates, so each still "
                "costs eight plates.",
                "Feed a belt of steel plates under a spout supplied with 100 mB of lava, then through the fan's air "
                "stream over water. The washed plate is quenched and ready for the crafter array.",
                "Build a wall of five by five crafters, and point them all along one path that ends at a chest. The "
                "recipe leaves four cells empty. Put a crafter slot cover on each of those, and put one quenched plate "
                "in the top-left recipe cell.",
                "The wall needs 50 stress units for each RPM. Four water wheels run it at 8 RPM, and it also works "
                "more slowly on one.",
                "To automate it, use funnels to feed the spout belt and route its quenched plates back to the crafter "
                "array. Feed the other crafter cells from behind; the wall starts when every cell is full."]),
    quest("precision", "Precision Mechanism", 18, 10.5, item("create:precision_mechanism"), after=["saw_deployer"],
          text=["Turtles need precision mechanisms here, and turtles run most of the odd machines in this pack.",
                "Start with a gold plate. A deployer has to put a cogwheel, a large cogwheel and an iron nugget on it, "
                "and it needs all of that five times. Now and then the part breaks and you get scrap.",
                "To automate it, set three deployers above a belt, one for each item. Let the belt run in a loop, and "
                "let a funnel with a filter take the finished mechanisms off."]),
    quest("lv_mechanism", "LV Mechanism", 20, 7.5, item("odd:lv_mechanism", 4),
          after=["precision", "rubber", "steel", "lv/cable"],
          text=["Every LV robot arm and every LV conveyor module needs one of these, so your first assembler takes "
                "four.",
                "Start with a steel plate. Deployers add a small steel gear, a small steel spring and a tin cable, and "
                "then a press finishes the part. It never breaks.",
                "To automate it, set three deployers and a press in one line above a belt. Give each deployer its "
                "item with a funnel or a hopper, and put steel plates on the start of the belt. The part goes past "
                "each machine only once, so the belt needs no loop."]),
    quest("hp_boiler", "High Pressure Steam", 16, 6, item("gtceu:hp_steam_solid_boiler"), after=["boiler", "steel"],
          text="Steel boilers make steam twice as fast.", hide_lines=True),
    quest("drawer_upgrades", "Bigger Drawers", 4, 1.5,
          [item("functionalstorage:copper_upgrade"), item("functionalstorage:gold_upgrade")], after=["wrench"],
          text="Upgrades let a drawer hold more. The copper upgrade is made of bronze plates here, and the "
               "gold upgrade is made of wrought iron plates."),
    quest("steel_drawers", "Steel Drawers", 16, 0, item("functionalstorage:diamond_upgrade"),
          after=["steel", "drawer_upgrades"],
          text="The diamond upgrade is made of steel plates here, and it needs a gold upgrade."),
]
