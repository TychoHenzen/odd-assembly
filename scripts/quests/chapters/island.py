from quest_data import check, item, quest

TITLE = "1. The Island"
ICON = "exnihilosequentia:oak_sieve"
GROUP = "milestone1"
COMPACT_LAYOUT = True

QUESTS = [
    quest("welcome", "Welcome to Odd Assembly", 0, 2.25, check(),
          text=["You start on a small island in the void. Everything you need comes from this island, a sieve"
                " and a lot of patience.",
                "Falling into the void will not kill you: you drop back onto the last block you stood on. If "
                "you die anyway, your items wait in a gravestone."]),
    quest("coins", "Coins and the Shop", 2, 3, check(), after=["welcome"], icon="odd:bronze_coin",
          text=["Most quests pay you in coins. Ten coins of one tier are worth one coin of the next: bronze, steel, "
                "aluminium and so on.",
                "The shop chapters sell materials, components and handy things. Everything there costs more than making "
                "it, so use the shop for the one thing that holds you up. You can buy an item only after you have made "
                "it once.",
                "From LV on you can also mint coins yourself."]),
    quest("wallet", "Wallet and ATM", 4, 3, [item("lightmanscurrency:wallet_leather"), item("lightmanscurrency:atm")],
          after=["coins", "steam/pbf", "steam/alloy"],
          text="A wallet keeps your coins together, and an ATM changes them into larger or smaller ones. Take the coins "
               "out of the wallet before you pay in the shop."),
    quest("logs", "Timber", 2, 1.5, item("minecraft:oak_log", 8), after=["welcome"],
          text="Do not cut down your only tree without a sapling to replant."),
    quest("crook", "Crook", 4, 0, item("exnihilosequentia:wooden_crook"), after=["logs"],
          text="Breaking leaves with a crook gives more saplings and can drop silkworms."),
    quest("barrel", "Composting", 6, 0.75, item("exnihilosequentia:oak_barrel"), after=["logs"],
          text="Fill a barrel with saplings, leaves and other plant matter to compost it into dirt."),
    quest("hammer", "Hammer Time", 6, 2.25, item("exnihilosequentia:wooden_hammer"), after=["logs"],
          text="Hammer cobblestone into gravel, gravel into sand and sand into dust."),
    quest("sieve", "Sieve", 8, 1.5, item("exnihilosequentia:oak_sieve"), after=["barrel", "hammer"],
          text="The sieve is the heart of the island. Put a mesh in, then sift dirt, gravel, sand and dust."),
    quest("string_mesh", "String Mesh", 10, 1.5, item("exnihilosequentia:string_mesh"), after=["sieve"],
          text="The first mesh. Sifting dirt gives pebbles and seeds, sand gives cactus and sugar cane, and dust gives bone meal."),
    quest("pebbles", "Pebbles to Stone", 12, 2.25, item("exnihilosequentia:stone_pebble", 16), after=["string_mesh"],
          text="Four stone pebbles make a cobblestone, so you can finally build outward. Dirt also gives "
               "andesite, diorite and granite pebbles. Keep them, because these rocks hold ores of their own."),
    quest("crucible", "Crucible", 14, 3, item("exnihilosequentia:fired_crucible"), after=["pebbles"],
          text="Put a heat source such as a torch under a fired crucible to melt cobblestone into lava. A wooden "
               "crucible turns leaves into water."),
    quest("flint_mesh", "Flint Mesh", 12, 0.75, item("exnihilosequentia:flint_mesh"), after=["string_mesh"],
          text="You craft each mesh from the one before it. A better mesh keeps every drop of the weaker "
               "meshes and adds more. The flint mesh gives the first ore pieces from gravel."),
]
