from quest_data import item, quest

TITLE = "5. Low Voltage"
ICON = "gtceu:lv_machine_hull"
GROUP = "milestone1"

QUESTS = [
    quest("power", "LV Power", 0, 0, item("gtceu:lv_steam_turbine"),
          after=["steam/lv_casing"],
          text="A steam turbine turns steam from your boilers into LV electricity."),
    quest("cable", "Cables", 2, -1.5, item("gtceu:tin_single_cable", 16), after=["power"],
          text="Tin cable carries LV power. Uninsulated wire hurts to touch."),
    quest("hull", "LV Machine Hull", 2, 0, item("gtceu:lv_machine_hull"), after=["power"],
          text="Every LV machine starts with a hull, and every hull takes a casing from your mechanical crafters."),
    quest("motor", "Electric Motor", 4, -1.5, item("gtceu:lv_electric_motor", 2), after=["hull"]),
    quest("circuit", "Basic Circuit", 4, 0, item("gtceu:basic_electronic_circuit", 2), after=["hull"],
          text="Vacuum tubes and resistors on a resin board. Every machine from here on needs circuits."),
    quest("lv_macerator", "LV Macerator", 6, -1.5, item("gtceu:lv_macerator"), after=["motor", "circuit"]),
    quest("lv_furnace", "LV Electric Furnace", 6, 0, item("gtceu:lv_electric_furnace"), after=["circuit"]),
    quest("wiremill", "LV Wiremill", 6, 1.5, item("gtceu:lv_wiremill"), after=["circuit"]),
    quest("assembler", "LV Assembler", 8, 0, item("gtceu:lv_assembler"),
          after=["motor", "circuit", "steam/lv_mechanism"],
          text="The assembler makes better circuits and most machine parts. Its two robot arms and two conveyor "
               "modules take one LV mechanism each."),
    quest("ebf", "Electric Blast Furnace", 10, -1.5, item("gtceu:electric_blast_furnace"), after=["assembler"],
          text="The electric blast furnace needs heating coils. It smelts aluminium, which every MV machine is made of."),
    quest("coils", "Cupronickel Coils", 12, -1.5, item("gtceu:cupronickel_coil_block", 16), after=["ebf"]),
    quest("chem", "LV Chemical Reactor", 10, 1.5, item("gtceu:lv_chemical_reactor"), after=["assembler"]),
    quest("sifter", "LV Sifter", 6, 3, item("gtceu:lv_sifter"), after=["motor", "circuit"],
          text=["The sifter sieves without you. It gives the same drops as a sieve, and it takes compressed "
                "blocks too.",
                "Put a mesh in the second input slot. The sifter does not use the mesh up, but a better mesh "
                "gives better drops, just as it does in a sieve."]),
    quest("crafting_terminal", "Crafting Terminal", 8, 3, item("toms_storage:ts.crafting_terminal"), after=["circuit"],
          text="This terminal has a crafting grid that takes its ingredients straight from your storage."),
    quest("controller", "Storage Controller", 8, 1.5, item("functionalstorage:storage_controller"), after=["circuit"],
          text="Link drawers to the controller with the linking tool. The controller sorts whatever you put "
               "into it, so one pipe can fill all of your drawers."),
    quest("create_motor", "Rotation from Electricity", 6, 4.5, item("createaddition:electric_motor"),
          after=["motor", "circuit"],
          text=["This motor turns LV power into rotation for Create. Connect a GregTech cable to it and set the speed "
                "on its side. Mechanical crafters make it.",
                "Power only flows this way in this pack. Nothing turns rotation back into electricity. One motor on "
                "one amp of LV power is worth about 23 large water wheels, so build your Create factory on motors "
                "from here on."]),
    quest("aluminium_ore", "Aluminium Ore", 12, 0, item("gtceu:raw_aluminium", 16), after=["ebf"],
          text="Crushed andesite gives aluminium pieces with an iron mesh or better, and four pieces make one "
               "raw aluminium. Macerate raw aluminium instead of smelting it at once, because you get more "
               "metal that way."),
    quest("diode_ores", "Gallium and Arsenic", 10, 0, [item("gtceu:raw_realgar", 4), item("gtceu:raw_sphalerite", 4)],
          after=["assembler"],
          text="The diodes in good circuits are made of gallium arsenide. Realgar from crushed andesite gives "
               "arsenic in a centrifuge. Sphalerite, which you make from zinc pieces, gives a little gallium in "
               "an electrolyzer. Refined bauxite gives gallium too."),
    quest("mint", "Mint Your Own Coins", 10, 4.5, [item("gtceu:lv_forming_press"), item("odd:coin_mold"), item("odd:steel_coin", 8)],
          after=["assembler"],
          text=["Shape an empty mold with a file to get a coin mold. A forming press with this mold turns bronze plates "
                "into bronze coins and steel plates into steel coins. The mold is not used up.",
                "Each tier has its own coin, made of its own metal in a forming press of its own voltage. All coins cost "
                "about the same for their worth, so mint the metal that you have too much of."]),
]
