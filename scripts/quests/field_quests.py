"""The quests of the field core line, which sit in the High Voltage chapter.

chapters/hv.py appends them to its QUESTS. They live here because that chapter would otherwise
pass the 100 line limit of the quality gate. A quest key still belongs to the chapter, so
these are hv/field_catalyst, hv/field_core and hv/hv_field_generator.
"""
from quest_data import gate, item, quest

FIELD_QUESTS = [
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
          after=["field_core", "hv_assembler", "mv/mv_circuit_assembler", "mv/polyethylene", "plastic_board"],
          hide_lines=True,
          text=["Every field generator from HV up takes one field core, and an assembler makes it. The EV "
                "generator and every one above it take a core too, so a factory needs dozens of them, and the "
                "field of the quest before this one is what to automate first.",
                "No crafting grid has a cell left for the core, so the hand recipes are gone.",
                "For power to smelt Nichrome coils, use the HV transformer. Before a cleanroom, cut LPIC "
                "wafers with ordinary water in an HV cutter to make the transformer's chips."]),
]
