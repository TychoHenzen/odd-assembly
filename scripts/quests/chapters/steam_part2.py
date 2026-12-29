from quest_data import gate, item, quest

QUESTS = [
    gate("create_press", "Press and Basin Compaction", 27, 5,
         [item("create:mechanical_press"), item("create:basin"), item("odd:mv_pressed_core")],
         after=["create_grinding"],
         text=["By hand, put two MV mechanism grits into a basin to compact them into a core. Then press the core "
               "with a mechanical press. Both steps use rotation, not steam.",
               "To automate it, feed grit from a belt into the basin, then move the compacted core under a press. "
               "Use a funnel to take the pressed core off the belt."]),
    gate("create_mixer", "Mechanical Mixer", 29, 5,
         [item("create:mechanical_mixer"), item("odd:mv_blended_core")],
         after=["create_press"],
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
