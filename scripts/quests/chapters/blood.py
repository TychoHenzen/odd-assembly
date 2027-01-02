from quest_data import check, item, quest

TITLE = "Blood Magic"
ICON = "bloodmagic:altar"
GROUP = "magic"
COMPACT_LAYOUT = True

QUESTS = [
    quest("altar", "Blood Altar", 0, 1.5, [item("bloodmagic:altar"), item("bloodmagic:sacrificialdagger")],
          after=["steam/pbf", "steam/alloy"],
          text="Stand next to the altar and use the knife. Each cut costs you health and puts life essence into the "
               "altar. Let your health grow back before you cut yourself again."),
    quest("slate", "Blank Slate", 2.75, 1.5, item("bloodmagic:blankslate", 8), after=["altar"],
          text="Put stone into an altar that holds 1000 life essence and wait. One cut with the knife gives 200. Every "
               "circuit board from MV on is pressed from a slate."),
    quest("heart_valve", "Heart Valve", 1.5, -0.25, item("odd:heart_valve", 2), after=["altar", "steam/rubber"],
          text=["Lay a rubber ring in the altar and it begins to beat. Each valve takes 500 life essence, and "
                "every MV pump "
                "has two of them.",
                "Slates and valves want the same altar. It only holds one item at a time, so a pipe that brings "
                "stone and "
                "rings in turn needs an answer to the question what comes out next. A second altar is the lazy answer, "
                "and a good one."]),
    quest("slate_line", "Automate the Slates", 4.25, 1.5, check(), after=["slate"],
          text=["Phenolic circuit boards need blank slates. An assembler presses one slate, wood pulp and glue into "
                "two bare boards. An MV electronic circuit therefore costs 500 life essence, and an MV "
                "integrated circuit costs half of that, because one board makes two.",
                "A pipe or a hopper puts stone into the altar, and a pipe with a filter for blank slates takes them "
                "out. Let the altar take one stone at a time.",
                "Your own blood is enough for the first boards. Before you make circuits in bulk, build the Well of "
                "Suffering, which gives 500 life essence for each zombie. Tick this quest when slates come out "
                "without you."]),
    quest("weak_orb", "Weak Blood Orb", 2.75, 0.25, item("bloodmagic:weakbloodorb"), after=["altar", "odd2/diamonds"],
          text="A diamond in the altar becomes an orb. The orb links you to your soul network, which stores life "
               "essence. Leave the orb in a filled altar to fill the network."),
    quest("demon_will", "Demon Will", 1.5, 2.75, [item("bloodmagic:soulsnare", 4), item("bloodmagic:basemonstersoul")],
          after=["altar"],
          text="String in the altar becomes a soul snare. Throw snares at a mob and then kill it, and it drops demon "
               "will."),
    quest("hellfire_forge", "Hellfire Forge", 4.25, 2.75,
          [item("bloodmagic:soulforge"), item("bloodmagic:soulgempetty")],
          after=["slate", "demon_will"],
          text="The forge crafts with demon will. Make a petty tartaric gem first, because it holds the will that you "
               "collect."),
    quest("second_tier", "A Better Altar", 4.25, 0.25, item("bloodmagic:blankrune", 8), after=["slate", "weak_orb"],
          text="Put eight blood runes in a ring around the altar, one block lower. The altar is now tier 2 and makes "
               "reinforced slates and the apprentice blood orb."),
    quest("apprentice_orb", "Apprentice Blood Orb", 5.75, 0.25,
          [item("bloodmagic:apprenticebloodorb"), item("bloodmagic:reinforcedslate", 4)], after=["second_tier"],
          text="Reinforced slates come from blank ones in a tier 2 altar. The apprentice orb holds five times as much "
               "life "
               "essence as the weak one."),
    quest("third_tier", "Tier Three", 7.25, 0.25, [item("bloodmagic:blankrune", 20), item("minecraft:glowstone", 4)],
          after=["apprentice_orb"],
          text="Twenty more runes and four pillars with glowstone on top make a tier 3 altar. The Sanguine Scientiem, "
               "the mod's guide book, shows where each block goes."),
    quest("ritual_stones", "Ritual Stones", 8.75, 2.75,
          [item("bloodmagic:magicianbloodorb"), item("bloodmagic:masterritualstone"),
           item("bloodmagic:ritualstone", 36)],
          after=["third_tier"],
          text="A ritual is a pattern of ritual stones around one master ritual stone."),
    quest("inscription", "Inscription Tools", 8.75, -0.25,
          [item("bloodmagic:waterscribetool"), item("bloodmagic:firescribetool"), item("bloodmagic:earthscribetool"),
           item("bloodmagic:airscribetool"), item("bloodmagic:duskscribetool")],
          after=["third_tier", "sifting/diamond_mesh"],
          text="Click a ritual stone with one of these tools to draw a rune on it. The tier 3 altar makes all five, "
               "and the dusk tool comes from a block of coal here. Ghast tears for the air tool come from soul sand "
               "in a sieve with a diamond mesh."),
    quest("diviner", "Dusk Ritual Diviner", 10.25, -0.25, item("bloodmagic:ritualdivinerdusk"), after=["inscription"],
          text="The diviner places ritual stones for you, with their runes on them. Choose a ritual with it and click "
               "the master ritual stone until every stone stands. It takes imbued slates here, which a tier 3 altar "
               "makes."),
    quest("activation", "Activation Crystal", 8.75, 1, item("bloodmagic:activationcrystalweak"), after=["third_tier"],
          text="Craft a lava crystal and put it into the tier 3 altar. The crystal starts a ritual."),
    quest("well", "Well of Suffering", 10.25, 1, check(), after=["ritual_stones", "inscription", "activation"],
          text=["This ritual hurts every mob near it and puts their life essence into a blood altar. Build it under a "
                "dark platform where mobs spawn, with the altar close by. It needs 36 ritual stones with runes on "
                "them, and the dusk ritual diviner sets them for you.",
                "Starting it costs 40000 life essence from your network, so fill a magician's orb first. After that "
                "your slates no longer cost your own blood. Tick this quest when it runs."]),
]
