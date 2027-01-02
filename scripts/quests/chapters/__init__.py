"""Lists the chapters of the quest book, and holds its settings.

Each chapter is a module in this folder. To add one, write the module and put its
name in CHAPTERS, which also sets the order of the chapters in the book.
"""

# Chapter groups as (key, title), in the order the book shows them.
GROUPS = [
    ("milestone1", "The Main Line: Island to MV"),
    ("milestone2", "The Main Line: High Voltage"),
    ("guides", "Mod Guides"),
    ("odd", "Odd Crafting"),
    ("magic", "Magic for Engineers"),
    ("shop", "Shop"),
]

CHAPTERS = [
    "island",
    "sifting",
    "steam",
    "lv",
    "mv",
    "machine_gates",
    "ae2",
    "odd2",
    "miniature",
    "electronics",
    "pocket",
    "botania",
    "blood",
    "hv",
    "ev",
    "ev_network",
    "ae2_ev",
    "ev_factory",
    "guide_create",
    "guide_turtles",
    "guide_storage",
]

BOOK_ICON = "compactcrafting:field_projector"

# Settings of the whole book, written to data.snbt.
BOOK = """{
\tdefault_autoclaim_rewards: "disabled"
\tdefault_consume_items: false
\tdefault_quest_disable_jei: false
\tdefault_quest_shape: "circle"
\tdefault_reward_team: false
\tdetection_delay: 20
\tdisable_gui: false
\tdrop_book_on_death: false
\tdrop_loot_crates: false
\temergency_items: [ ]
\temergency_items_cooldown: 300
\tgrid_scale: 0.5d
\thide_excluded_quests: false
\ticon: "%s"
\tlock_message: ""
\tloot_crate_no_drop: {
\t\tboss: 0
\t\tmonster: 600
\t\tpassive: 4000
\t}
\tpause_game: false
\tprogression_mode: "flexible"
\tshow_lock_icons: true
\ttitle: "Odd Assembly"
\tversion: 13
}
""" % BOOK_ICON
