from quest_data import challenge, check, fluid, gate, item, quest, reward  # noqa: F401

QUESTS = [
    quest("drilling_rig", "Oil from the Void", 12, 4.75, item("gtceu:mv_fluid_drilling_rig"),
          after=["mv_chem", "mv_assembler"],
          text=["There is no ground below your island, but the fluid drilling rig still finds fluid there. "
                "Build it anywhere over the void. It needs an MV energy hatch and an output hatch.",
                "The vein below decides what you get. Every vein is 128 blocks wide, and most of them hold oil. "
                "If yours holds natural gas, build the rig 128 blocks further on.",
                "A prospector shows fluid veins only from HV on, so at MV you have to try a spot."]),
    quest("mv_ores", "Ores for MV", -2, 13, [item("gtceu:raw_cobaltite", 4), item("gtceu:raw_vanadium_magnetite", 4)],
          after=["sifting/iron_mesh"],
          text="Crushed diorite gives cobaltite and vanadium magnetite with an iron mesh or better. An orechid finds them "
               "too."),
    quest("platinum", "Platinum", 0, 13.75, item("gtceu:raw_platinum", 4),
          after=["mv_ores", "sifting/diamond_mesh", "sifting/rocks"],
          text="In the sieve, only a diamond mesh gives platinum pieces, and only from crushed diorite. Sift it compressed, "
               "because the pieces are rare."),
    quest("mv_storage", "Advanced Storage", 5.75, 1,
          [item("functionalstorage:netherite_upgrade"), item("toms_storage:ts.adv_wireless_terminal")],
          after=["good_circuit", "aluminium", "steam/steel_drawers", "sifting/terminal"], optional=True,
          text="The last drawer upgrade and the long range wireless terminal need aluminium plates and MV "
               "circuits here."),
]
