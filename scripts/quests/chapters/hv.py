from quest_data import gate, item, quest

TITLE = "7. High Voltage"
ICON = "gtceu:hv_machine_hull"
GROUP = "milestone2"
# The rewards of this chapter may use the stainless steel coin, which no earlier chapter pays.
COIN = "odd:stainless_steel_coin"

# The slices that add gates (Botania and Blood Magic in HV parts) put their quests here as well.
QUESTS = [
    gate("hv_hull", "HV Machine Hull", 5.5, 3, item("gtceu:hv_machine_hull"),
         after=["stainless", "hv_casing", "mv/milestone"],
         text=["The first release ended with a factory that makes MV machines. HV goes on from there, and every "
               "HV machine starts as a hull.",
               "A hull takes an HV casing from the quest before this one, two polyethylene plates, a stainless "
               "steel plate and two gold cables. Make a few at once, because the polarizer, the forming press and "
               "the assembler below all take one."]),
    quest("stainless", "Stainless Steel", 0, 1.5, item("gtceu:stainless_steel_ingot", 16), after=["mv/milestone"],
          text=["A mixer blends six iron, one nickel, one manganese and one chromium dust into stainless steel "
                "dust, and the blast furnace smelts it into ingots. HV machines are made of it, and so are the "
                "coins of this tier.",
                "Chromium comes from chromite, which only an orechid grows, so start that supply before you "
                "build the machines."]),
    quest("hv_motor", "HV Motor", 5.5, 0, item("gtceu:hv_electric_motor", 2),
          after=["stainless", "odd2/magnet_supply"],
          text=["An HV motor takes a magnetic steel rod, two stainless steel rods, four double electrum wires "
                "and two double silver cables. Pistons, pumps, arms and conveyors all hide one, so make them "
                "in batches.",
                "The magnetic rod still comes from your storm farm or your Tesla coil until the polarizer below "
                "can make it."]),
    quest("hv_polarizer", "HV Polarizer", 7.5, 4.5, item("gtceu:hv_polarizer"), after=["hv_hull"],
          text=["The polarizer magnetizes steel rods, at 480 EU per tick, in any weather and as fast as you can "
                "feed it. Steel is too hard for a smaller one, so this is the first machine that frees you from "
                "storms and coils.",
                "It also charges certus quartz without a thunderstorm. Put a gem in and take a charged crystal "
                "out, which is all that the fluix and the logic cores wait for. One machine for each of the two "
                "jobs lets both run at once."]),
    quest("hv_press", "HV Forming Press", 10.5, 1.5, item("gtceu:hv_forming_press"), after=["hv_hull", "hv_motor"],
          text=["The forming press of this tier runs at 480 EU per tick, and it is the only one that can press "
                "the coin of HV. Its piston is the part that takes a motor.",
                "Keep the coin mold in its slot. The press never uses the mold up."]),
    quest("hv_assembler", "HV Assembler", 7.5, 1.5, item("gtceu:hv_assembler"),
          after=["hv_hull", "hv_motor", "hv_mechanism"],
          text=["It takes two conveyor modules and two robot arms, and every one of them is built around HV "
                "motors. The assembler makes the storage component of a 16k cell, which runs at 480 EU per "
                "tick, and so it cannot be an MV one.",
                "Most HV parts have an assembler recipe that saves material, the same as at MV."]),
    gate("hv_mechanism", "HV Mechanism", 5.5, 1.5, item("odd:hv_mechanism", 4), after=["stainless", "mv/milestone"],
         text=["Every HV robot arm and every HV conveyor module takes one HV mechanism, and in the arm it takes "
               "the place of one gold cable. The assembler below needs both parts.",
               "Start with a stainless steel plate. Deployers add a small stainless steel gear, a small steel "
               "spring (GregTech has no stainless one) and a gold cable, and then a press closes it. The part "
               "goes through all of this three times, one more than at MV.",
               "To automate it, take the line of three deployers and a press from the MV mechanism. Put a pattern "
               "provider next to the first deployer's belt so that it hands out plates, let the belt bring the "
               "part back to the first deployer until it has been round three times, and let a funnel with a "
               "filter take the finished mechanisms off."]),
    quest("tempered_rivets", "Tempered Rivets", 1.5, 4.5, item("odd:tempered_rivets", 8),
          after=["stainless", "steam/blaze_burner"],
          text=["Put four stainless steel bolts and one blaze powder into a basin over a blaze burner that "
                "burns blaze cake, and run a mechanical mixer on it. Four tempered rivets come out. A burner "
                "that only burns plain fuel is not hot enough, and the mixer then does nothing with them.",
                "This is the first part that needs a superheated basin. Feed the basin from a belt or a pattern "
                "provider, keep the burner supplied with blaze cake, and let a funnel take the rivets out. The "
                "next quest uses them."]),
    gate("hv_casing", "HV Machine Casing", 3.5, 4.5, item("gtceu:hv_machine_casing", 4), after=["tempered_rivets"],
         text=["GregTech no longer presses the HV casing. Lay out a 7x7 grid of mechanical crafters, fill it with "
               "32 stainless steel plates and four tempered rivets as the recipe viewer shows, and take four "
               "casings from the crafter at the end.",
               "A crafter array needs belts into its cells, so feed it from a pattern provider or a belt for the "
               "plates and another for the rivets, and let a third belt carry the casings away. A casing line "
               "thus takes a blaze burner, a mixer and a crafter array together, and the rivets must keep up "
               "with the plates."]),
    # The controller takes a hull and motors, and the stone comes from the sifting line, so the quest waits for all
    # three. The press and the assembler already take both lines from the hull and the motor, so a third pair cannot
    # avoid crossing them, and this quest hides its lines until the player points at it. The mechanism, the assembler
    # and the press fill the rows between the hull and the motor, so only the end of the row, after the coin, is clear.
    gate("ore_factory", "Ore Factory", 19, 1.5,
         [item("gtceu:raw_ilmenite"), item("gtceu:raw_scheelite")],
         after=["hv_hull", "hv_motor", "sifting/compressed_rest"], hide_lines=True,
         text=["The ore factory is a 3 by 3 by 3 cube of clean stainless steel casing around a stainless steel "
               "gearbox, with the controller in the middle of the front. Its controller takes an HV hull, two HV "
               "motors, an HV circuit, two stainless steel plates and three stainless steel gears. Put at least "
               "14 casings in the cube and swap the rest for an item input bus, an item output bus, a "
               "maintenance hatch and one or two HV energy hatches. An energy hatch below HV cannot start it.",
               "It grinds a compressed crushed stone from the sieving line into raw ore. Compressed granite gives "
               "raw ilmenite for titanium, and compressed end stone gives raw scheelite and raw tungstate for "
               "tungsten, which nothing else in the pack gives. Compressed diorite gives raw certus quartz in "
               "bulk, which the AE2 stage of this tier needs.",
               "Keep it fed with a pattern provider on the input bus, or with a conveyor from the sifting line "
               "that crushes and compresses stone, and take the ore from the output bus with a hopper or an "
               "export bus. This quest wants raw ilmenite and raw scheelite, so run granite and end stone."]),
    quest("stainless_coin", "Stainless Steel Coin", 12.5, 1.5, item("odd:stainless_steel_coin", 2),
          after=["hv_press"],
          text=["The HV forming press and the coin mold press 14 stainless steel plates into one coin. Ten "
                "aluminium coins are worth one of these, and an ATM changes one for the other, so a coin costs "
                "about what the aluminium behind it costs.",
                "These coins buy the goods of the new shop chapter, Shop: High Voltage. A quest there opens "
                "once you have made the item yourself."]),
    quest("field_catalyst", "Field Catalyst", 7.5, 7.5, item("odd:field_catalyst", 4),
          after=["hv_hull", "botania/infusion", "blood/apprentice_orb"],
          text=["Combination crafting is the first craft that fuses a Botania and a Blood Magic material. Build a "
                "crafting core, put pedestals around it, and lay a manasteel ingot on the core. A mana pearl and a "
                "reinforced slate go on two pedestals. The core fuses the three into one field catalyst.",
                "The core uses 51200 Forge Energy, 512 per tick. An MV GregTech cable that touches it gives "
                "that, because GregTech turns its EU into FE on the cable itself. "
                "To automate it, point a hopper into the core and one into each pedestal, and put a third "
                "hopper under the core to carry the catalyst away. Each catalyst starts one field, "
                "so one set of the three items makes four cores."]),
    gate("field_core", "Field Core", 9.5, 7.5, item("odd:field_core", 4), after=["field_catalyst"],
         subtitle="A field generator should come from a field",
         text=["Manasteel blocks make the casing of a 3x3x3 field, and its middle holds six HV hulls, four HV "
               "casings and a wiring harness. Throw a field catalyst into the field. It shrinks and drops four "
               "field cores.",
               "Make the catalysts without a player too: hoppers that point into the crafting core and into each "
               "of its pedestals keep them stocked, and a hopper under the core carries the catalyst away.",
               "A turtle runs this field like the cores of MV. Put the blocks and the catalysts in its chest and "
               "type field field_core. Add a number, as in field field_core 5, to stop after five fields. The "
               "turtle builds the layout itself and picks up the cores, with no player online."]),
    quest("hv_field_generator", "HV Field Generator", 11.5, 5.5, item("gtceu:hv_field_generator"),
          after=["field_core", "hv_assembler", "mv/mv_circuit_assembler", "mv/polyethylene"],
          hide_lines=True,
          text=["Every field generator from HV up takes one field core, and an assembler makes it. The EV "
                "generator and every one above it take a core too, so a factory needs dozens of them, and the "
                "field of the quest before this one is what to automate first.",
                "No crafting grid has a cell left for the core, so the hand recipes are gone."]),
]
