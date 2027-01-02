from quest_data import item, quest

QUESTS = [
    quest("kanthal", "Kanthal", 5.90625, 1.375, [item("gtceu:hot_kanthal_ingot"), item("gtceu:kanthal_ingot", 8)],
          after=["mv/ebf_mv"],
          text=["Kanthal is iron, aluminium and chromium. The electric blast furnace needs "
                "two MV energy hatches for it.",
                "The ingots come out hot, and a chemical bath is the slow way to cool them. "
                "Throw them into a pool of water "
                "instead. Each takes eight seconds, and the steam takes the pool with it after about eight ingots.",
                "The sieve gives chromium only inside rubies, which you split in an electrolyzer. "
                "An orechid grows chromite, "
                "which holds much more of it."]),
    quest("kanthal_coils", "Kanthal Coils", 5.90625, 0,
          [item("odd:kanthal_winding", 12), item("gtceu:kanthal_coil_block", 16)],
          after=["kanthal"], optional=True, size=1.25,
          text="The layout is the one of the cupronickel coil, with kanthal windings and a copper ingot as "
               "the catalyst. The blast furnace becomes hotter and wastes less energy "
               "on everything it could do before."),
]
