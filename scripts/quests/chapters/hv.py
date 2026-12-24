from quest_data import gate, item, quest

TITLE = "7. High Voltage"
ICON = "gtceu:hv_machine_hull"
GROUP = "milestone2"
# The rewards of this chapter may use the stainless steel coin, which no earlier chapter pays.
COIN = "odd:stainless_steel_coin"

# This is the first slice of the tier. The slices that add gates (the ore factory, the field
# cores, Create's HV parts, Botania and Blood Magic in HV parts) put their quests here as well.
QUESTS = [
    gate("hv_hull", "HV Machine Hull", 2, 3, item("gtceu:hv_machine_hull"),
         after=["stainless", "mv/milestone"],
         text=["The first release ended with a factory that makes MV machines. HV goes on from there, and every "
               "HV machine starts as a hull.",
               "A hull takes an HV casing, which is eight stainless steel plates around a wrench, two polyethylene "
               "plates, a stainless steel plate and two gold cables. Make a few at once, because the polarizer, "
               "the forming press and the assembler below all take one."]),
    quest("stainless", "Stainless Steel", 0, 1.5, item("gtceu:stainless_steel_ingot", 16), after=["mv/milestone"],
          text=["A mixer blends six iron, one nickel, one manganese and one chromium dust into stainless steel "
                "dust, and the blast furnace smelts it into ingots. HV machines are made of it, and so are the "
                "coins of this tier.",
                "Chromium comes from chromite, which only an orechid grows, so start that supply before you "
                "build the machines."]),
    quest("hv_motor", "HV Motor", 2, 0, item("gtceu:hv_electric_motor", 2),
          after=["stainless", "odd2/magnet_supply"],
          text=["An HV motor takes a magnetic steel rod, two stainless steel rods, four double electrum wires "
                "and two double silver cables. Pistons, pumps, arms and conveyors all hide one, so make them "
                "in batches.",
                "The magnetic rod still comes from your storm farm or your Tesla coil until the polarizer below "
                "can make it."]),
    quest("hv_polarizer", "HV Polarizer", 4, 4.5, item("gtceu:hv_polarizer"), after=["hv_hull"],
          text=["The polarizer magnetizes steel rods, at 480 EU per tick, in any weather and as fast as you can "
                "feed it. Steel is too hard for a smaller one, so this is the first machine that frees you from "
                "storms and coils.",
                "It also charges certus quartz without a thunderstorm. Put a gem in and take a charged crystal "
                "out, which is all that the fluix and the logic cores wait for. One machine for each of the two "
                "jobs lets both run at once."]),
    quest("hv_press", "HV Forming Press", 7, 1.5, item("gtceu:hv_forming_press"), after=["hv_hull", "hv_motor"],
          text=["The forming press of this tier runs at 480 EU per tick, and it is the only one that can press "
                "the coin of HV. Its piston is the part that takes a motor.",
                "Keep the coin mold in its slot. The press never uses the mold up."]),
    quest("hv_assembler", "HV Assembler", 4, 1.5, item("gtceu:hv_assembler"), after=["hv_hull", "hv_motor"],
          text=["It takes two conveyor modules and two robot arms, and every one of them is built around HV "
                "motors. The assembler makes the storage component of a 16k cell, which runs at 480 EU per "
                "tick, and so it cannot be an MV one.",
                "Most HV parts have an assembler recipe that saves material, the same as at MV."]),
    quest("stainless_coin", "Stainless Steel Coin", 9, 1.5, item("odd:stainless_steel_coin", 2),
          after=["hv_press"],
          text=["The HV forming press and the coin mold press 14 stainless steel plates into one coin. Ten "
                "aluminium coins are worth one of these, and an ATM changes one for the other, so a coin costs "
                "about what the aluminium behind it costs.",
                "These coins buy the goods of the new shop chapter, Shop: High Voltage. A quest there opens "
                "once you have made the item yourself."]),
]
