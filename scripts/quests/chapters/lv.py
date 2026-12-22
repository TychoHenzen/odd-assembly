from quest_data import item, quest

TITLE = "5. Low Voltage"
ICON = "gtceu:lv_machine_hull"
GROUP = "milestone1"

QUESTS = [
    quest("power", "LV Power", 0, 0, item("gtceu:lv_steam_turbine"),
          text="A steam turbine turns steam from your boilers into LV electricity."),
    quest("cable", "Cables", 2, -1.5, item("gtceu:tin_single_cable", 16), after=["power"],
          text="Tin cable carries LV power. Uninsulated wire hurts to touch."),
    quest("hull", "LV Machine Hull", 2, 0, item("gtceu:lv_machine_hull"), after=["power"]),
    quest("motor", "Electric Motor", 4, -1.5, item("gtceu:lv_electric_motor", 2), after=["hull"]),
    quest("circuit", "Basic Circuit", 4, 0, item("gtceu:basic_electronic_circuit", 2), after=["hull"],
          text="Vacuum tubes and resistors on a resin board. Every machine from here on needs circuits."),
    quest("lv_macerator", "LV Macerator", 6, -1.5, item("gtceu:lv_macerator"), after=["motor", "circuit"]),
    quest("lv_furnace", "LV Electric Furnace", 6, 0, item("gtceu:lv_electric_furnace"), after=["circuit"]),
    quest("wiremill", "LV Wiremill", 6, 1.5, item("gtceu:lv_wiremill"), after=["circuit"]),
    quest("assembler", "LV Assembler", 8, 0, item("gtceu:lv_assembler"), after=["circuit"],
          text="The assembler makes better circuits and most machine parts."),
    quest("ebf", "Electric Blast Furnace", 10, -1.5, item("gtceu:electric_blast_furnace"), after=["assembler"],
          text="Needs heat coils. It unlocks aluminium and the path to MV."),
    quest("coils", "Cupronickel Coils", 12, -1.5, item("gtceu:cupronickel_coil_block", 16), after=["ebf"]),
    quest("chem", "LV Chemical Reactor", 10, 1.5, item("gtceu:lv_chemical_reactor"), after=["assembler"]),
]
