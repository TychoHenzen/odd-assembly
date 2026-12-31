"""Controller quests that use EV 7x7 crafting."""
from quest_data import gate, item

CONTROLLER_QUESTS = [
    gate("elite_table", "The Elite 7x7 Table", 7.5, 4.5, item("extendedcrafting:elite_table"),
         after=["ev_hull", "ev_motor", "printed_epoxy_board", "emitters_and_sensors"],
         hide_lines=True,
         text=["The Elite table is the EV 7x7 table. Its recipe viewer entries make the assembly line controller "
               "from EV casings, motors, circuits, emitters, a robot arm and a sensor, and the cleanroom controller "
               "from EV casings, motors, circuits, printed epoxy boards and Terrasteel.",
               "Craft each controller here by hand first. The 7x7 pattern can then run in an Elite Auto Table or "
               "an Applied Extended Crafting assembler with a matching processing pattern; keep the ingredients "
               "supplied and route each controller to a separate chest."]),
    gate("assembly_line", "Assembly Line Controller", 9.5, 3, item("gtceu:assembly_line"),
         after=["elite_table", "ev_mechanism", "emitters_and_sensors"],
         hide_lines=True,
         text=["The Elite 7x7 table makes the assembly line controller. Its recipe needs EV casings, EV motors, "
               "EV circuits, EV emitters, an EV robot arm and an EV sensor. Make the robot arm on the EV mechanism "
               "line, then automate the table with the Elite Auto Table or a compatible Applied Extended Crafting "
               "assembler as described in The Elite 7x7 Table."]),
    gate("cleanroom", "Cleanroom Controller", 9.5, 6, item("gtceu:cleanroom"),
         after=["elite_table", "printed_epoxy_board", "terrasteel"],
         hide_lines=True,
         text=["The Elite 7x7 table makes the cleanroom controller from EV casings, EV motors, EV circuits, "
               "printed epoxy boards and Terrasteel. Automate its pattern with the Elite Auto Table or a compatible "
               "Applied Extended Crafting assembler, and route the controller to the cleanroom build."]),
]
