from quest_data import check, item, quest

TITLE = "8. Blood Magic"
ICON = "bloodmagic:altar"
GROUP = "milestone1"

QUESTS = [
    quest("altar", "Blood Altar", 0, 0, [item("bloodmagic:altar"), item("bloodmagic:sacrificialdagger")],
          text="Stand next to the altar and use the knife. Each cut costs you health and puts life essence into the "
               "altar. Let your health grow back before you cut yourself again."),
    quest("slate", "Blank Slate", 2, 0, item("bloodmagic:blankslate", 8), after=["altar"],
          text="Put stone into an altar that holds enough life essence and wait. Hoppers and pipes can fill and empty "
               "the altar, so slates are easy to automate once you have a source of life essence."),
    quest("weak_orb", "Weak Blood Orb", 2, -1.5, item("bloodmagic:weakbloodorb"), after=["altar"],
          text="A diamond in the altar becomes an orb. The orb links you to your soul network, which stores life "
               "essence. Leave the orb in a filled altar to fill the network."),
    quest("demon_will", "Demon Will", 2, 1.5, [item("bloodmagic:soulsnare", 4), item("bloodmagic:basemonstersoul")],
          after=["altar"],
          text="String in the altar becomes a soul snare. Throw snares at a mob and then kill it, and it drops demon "
               "will."),
    quest("hellfire_forge", "Hellfire Forge", 4, 1.5, [item("bloodmagic:soulforge"), item("bloodmagic:soulgempetty")],
          after=["slate", "demon_will"],
          text="The forge crafts with demon will. Make a petty tartaric gem first, because it holds the will that you "
               "collect."),
    quest("second_tier", "A Better Altar", 4, 0, item("bloodmagic:blankrune", 8), after=["slate", "weak_orb"],
          text="Put eight blood runes in a ring around the altar, one block lower. The altar is now tier 2 and makes "
               "reinforced slates and the apprentice blood orb."),
    quest("apprentice_orb", "Apprentice Blood Orb", 6, 0,
          [item("bloodmagic:apprenticebloodorb"), item("bloodmagic:reinforcedslate", 4)], after=["second_tier"]),
    quest("third_tier", "Tier Three", 8, 0, [item("bloodmagic:blankrune", 20), item("minecraft:glowstone", 4)],
          after=["apprentice_orb"],
          text="Twenty more runes and four pillars with glowstone on top make a tier 3 altar. The Sanguine Scientiem, "
               "the mod's guide book, shows where each block goes."),
    quest("ritual_stones", "Ritual Stones", 10, 0,
          [item("bloodmagic:magicianbloodorb"), item("bloodmagic:masterritualstone"),
           item("bloodmagic:ritualstone", 36)],
          after=["third_tier"],
          text="A ritual is a pattern of ritual stones around one master ritual stone."),
    quest("inscription", "Inscription Tools", 10, 1.5,
          [item("bloodmagic:waterscribetool"), item("bloodmagic:firescribetool"), item("bloodmagic:earthscribetool"),
           item("bloodmagic:airscribetool"), item("bloodmagic:duskscribetool")],
          after=["third_tier"],
          text="Click a ritual stone with one of these tools to draw a rune on it. The tier 3 altar makes all five, "
               "and the dusk tool comes from a block of coal here. Ghast tears for the air tool come from soul sand "
               "in a sieve with a diamond mesh."),
    quest("activation", "Activation Crystal", 10, -1.5, item("bloodmagic:activationcrystalweak"), after=["third_tier"],
          text="Craft a lava crystal and put it into the tier 3 altar. The crystal starts a ritual."),
    quest("well", "Well of Suffering", 12, 0, check(), after=["ritual_stones", "inscription", "activation"],
          text=["This ritual hurts every mob near it and puts their life essence into a blood altar. Build it under a "
                "dark platform where mobs spawn, with the altar close by. The guide book shows the pattern, which "
                "needs 36 ritual stones with runes on them.",
                "Starting it costs 40000 life essence from your network, so fill a magician's orb first. After that "
                "your slates no longer cost your own blood. Tick this quest when it runs."]),
]
