"""Writes the FTB Quests outline (island through GregTech MV) into config/ftbquests/quests.

It wrote the first crude outline. Rerunning it overwrites every quest file, so
any edits made in-game with the FTB Quests editor are lost unless they are
moved into this script first. It checks every item ID against the test
server's export (.run/server/kubejs/exported/item_ids.json) when that exists.
Usage: python scripts/quests/gen_quests.py <repo root>
"""
import hashlib
import os
import sys

ROOT = sys.argv[1]
OUT = os.path.join(ROOT, "config", "ftbquests", "quests")


def qid(*parts):
    # Stable 16-hex IDs so a rerun during scaffolding does not reshuffle progress.
    return hashlib.md5("/".join(parts).encode()).hexdigest()[:16].upper()


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


GROUP_ID = qid("group", "milestone1")

# Each quest: (key, title, task, deps, x, y, description)
# task is ("item", item_id, count) or ("check",). Systems not in the pack yet use
# a checkmark and "(coming)" in the title, so the outline loads without missing items.
CHAPTERS = [
    ("island", "1. The Island", "exnihilosequentia:oak_sieve", [
        ("welcome", "Welcome to Odd Assembly", ("check",), [], 0, 0,
         "You start on a small island in the void. Everything you need comes from this island, a sieve and a lot of patience.|Falling into the void will not kill you: you drop back onto the last block you stood on. If you die anyway, your items wait in a gravestone."),
        ("logs", "Timber", ("item", "minecraft:oak_log", 8), ["welcome"], 2, 0,
         "Do not cut down your only tree without a sapling to replant."),
        ("crook", "Crook", ("item", "exnihilosequentia:wooden_crook", 1), ["logs"], 4, -1.5,
         "Breaking leaves with a crook gives more saplings and can drop silkworms."),
        ("barrel", "Composting", ("item", "exnihilosequentia:oak_barrel", 1), ["logs"], 4, 0,
         "Fill a barrel with saplings, leaves and other plant matter to compost it into dirt."),
        ("hammer", "Hammer Time", ("item", "exnihilosequentia:wooden_hammer", 1), ["logs"], 4, 1.5,
         "Hammer cobblestone into gravel, gravel into sand and sand into dust."),
        ("sieve", "Sieve", ("item", "exnihilosequentia:oak_sieve", 1), ["barrel", "hammer"], 6, 0,
         "The sieve is the heart of the island. Put a mesh in, then sift dirt, gravel, sand and dust."),
        ("string_mesh", "String Mesh", ("item", "exnihilosequentia:string_mesh", 1), ["sieve"], 8, -1,
         "The first mesh. Sifting dirt gives pebbles and seeds."),
        ("pebbles", "Pebbles to Stone", ("item", "exnihilosequentia:stone_pebble", 16), ["string_mesh"], 10, -1,
         "Four pebbles make a cobblestone, so you can finally build outward."),
        ("crucible", "Crucible", ("item", "exnihilosequentia:fired_crucible", 1), ["pebbles"], 12, -1,
         "Fire a crucible to melt cobblestone into lava. A wooden crucible turns leaves into water."),
        ("flint_mesh", "Flint Mesh", ("item", "exnihilosequentia:flint_mesh", 1), ["string_mesh"], 10, 1,
         "A better mesh. Sifting gravel with it starts giving ore pieces."),
    ]),
    ("sifting", "2. Sifting for Metal", "exnihilosequentia:iron_pieces", [
        ("iron", "Iron Pieces", ("item", "exnihilosequentia:iron_pieces", 16), [], 0, 0,
         "Sift gravel for iron pieces and combine them into ore."),
        ("copper", "Copper Pieces", ("item", "exnihilosequentia:copper_pieces", 16), [], 0, 1.5, ""),
        ("tin", "Tin Pieces", ("item", "exnihilosequentia:tin_pieces", 16), [], 0, 3, ""),
        ("iron_mesh", "Iron Mesh", ("item", "exnihilosequentia:iron_mesh", 1), ["iron"], 2, 0,
         "Iron mesh gives more and rarer drops."),
        ("bronze", "Bronze", ("item", "gtceu:bronze_ingot", 16), ["copper", "tin"], 2, 2.25,
         "Three copper and one tin make bronze, the metal of the steam age."),
        ("lead_nickel", "Lead and Nickel", ("item", "exnihilosequentia:lead_pieces", 16), ["iron_mesh"], 4, 0,
         "Placeholder: the GregTech ore unification for sifted metals is not done yet."),
    ]),
    ("steam", "3. Steam Age", "gtceu:lp_steam_solid_boiler", [
        ("tools", "GregTech Tools", ("item", "gtceu:iron_hammer", 1), [], 0, 0,
         "GregTech recipes need tools in the crafting grid: a hammer, a file, a wrench and a mortar."),
        ("wrench", "Wrench", ("item", "gtceu:bronze_wrench", 1), ["tools"], 0, 1.5,
         "Wrench machines to rotate them, set their output side or pick them up."),
        ("coke_oven", "Coke Oven", ("item", "gtceu:coke_oven", 1), ["tools"], 2, -1.5,
         "Your first multiblock. It turns logs into charcoal and coal into coke."),
        ("pbf", "Primitive Blast Furnace", ("item", "gtceu:primitive_blast_furnace", 1), ["coke_oven"], 4, -1.5,
         "Iron and coke go in, steel comes out, slowly."),
        ("steel", "Steel", ("item", "gtceu:steel_ingot", 16), ["pbf"], 6, -1.5, ""),
        ("boiler", "Steam Power", ("item", "gtceu:lp_steam_solid_boiler", 1), ["tools"], 2, 0,
         "Boilers burn fuel to make steam for steam machines. Never let a hot boiler run dry before adding water."),
        ("macerator", "Steam Macerator", ("item", "gtceu:lp_steam_macerator", 1), ["boiler"], 4, 0,
         "Grinds ore into dust for better yields."),
        ("alloy", "Steam Alloy Smelter", ("item", "gtceu:lp_steam_alloy_smelter", 1), ["boiler"], 4, 1.5, ""),
        ("forge_hammer", "Steam Forge Hammer", ("item", "gtceu:lp_steam_forge_hammer", 1), ["boiler"], 4, 3, ""),
        ("compressor", "Steam Compressor", ("item", "gtceu:lp_steam_compressor", 1), ["boiler"], 6, 1.5, ""),
        ("extractor", "Steam Extractor", ("item", "gtceu:lp_steam_extractor", 1), ["boiler"], 6, 3, ""),
        ("rubber", "Rubber", ("item", "gtceu:sticky_resin", 8), ["extractor"], 8, 3,
         "Placeholder: where rubber comes from on a skyblock island is not decided yet."),
        ("hp_boiler", "High Pressure Steam", ("item", "gtceu:hp_steam_solid_boiler", 1), ["boiler", "steel"], 8, 0,
         "Steel boilers make steam twice as fast."),
    ]),
    ("miniature", "4. Odd Assembly: Miniaturization", "compactcrafting:field_projector", [
        ("projectors", "Field Projectors", ("item", "compactcrafting:field_projector", 4), [], 0, 0,
         "Four field projectors facing each other create a miniaturization field. Blocks placed in the field and a catalyst thrown into it are compressed into something new."),
        ("first_craft", "First Miniaturization (coming)", ("check",), ["projectors"], 2, 0,
         "Placeholder: the first required miniaturization recipe is not written yet. It must be needed before MV."),
        ("turtle", "Turtle", ("item", "computercraft:turtle_normal", 1), ["first_craft"], 4, -1,
         "Turtles can place blocks and drop items, which is exactly what a miniaturization field needs."),
        ("chunky", "Chunk Controller", ("item", "advancedperipherals:chunk_controller", 1), ["turtle"], 6, -1,
         "Equip a turtle with a chunk controller and it keeps its own chunk loaded while it works."),
        ("automate", "Automated Miniaturization (coming)", ("check",), ["turtle"], 6, 1,
         "Placeholder: program a turtle to run a miniaturization recipe on its own."),
    ]),
    ("lv", "5. Low Voltage", "gtceu:lv_machine_hull", [
        ("power", "LV Power", ("item", "gtceu:lv_steam_turbine", 1), [], 0, 0,
         "A steam turbine turns steam from your boilers into LV electricity."),
        ("cable", "Cables", ("item", "gtceu:tin_single_cable", 16), ["power"], 2, -1.5,
         "Tin cable carries LV power. Uninsulated wire hurts to touch."),
        ("hull", "LV Machine Hull", ("item", "gtceu:lv_machine_hull", 1), ["power"], 2, 0, ""),
        ("motor", "Electric Motor", ("item", "gtceu:lv_electric_motor", 2), ["hull"], 4, -1.5, ""),
        ("circuit", "Basic Circuit", ("item", "gtceu:basic_electronic_circuit", 2), ["hull"], 4, 0,
         "Vacuum tubes and resistors on a resin board. Every machine from here on needs circuits."),
        ("lv_macerator", "LV Macerator", ("item", "gtceu:lv_macerator", 1), ["motor", "circuit"], 6, -1.5, ""),
        ("lv_furnace", "LV Electric Furnace", ("item", "gtceu:lv_electric_furnace", 1), ["circuit"], 6, 0, ""),
        ("wiremill", "LV Wiremill", ("item", "gtceu:lv_wiremill", 1), ["circuit"], 6, 1.5, ""),
        ("assembler", "LV Assembler", ("item", "gtceu:lv_assembler", 1), ["circuit"], 8, 0,
         "The assembler makes better circuits and most machine parts."),
        ("ebf", "Electric Blast Furnace", ("item", "gtceu:electric_blast_furnace", 1), ["assembler"], 10, -1.5,
         "Needs heat coils. It unlocks aluminium and the path to MV."),
        ("coils", "Cupronickel Coils", ("item", "gtceu:cupronickel_coil_block", 16), ["ebf"], 12, -1.5, ""),
        ("chem", "LV Chemical Reactor", ("item", "gtceu:lv_chemical_reactor", 1), ["assembler"], 10, 1.5, ""),
    ]),
    ("odd2", "6. Odd Assembly: Stranger Crafting", "minecraft:crafting_table", [
        ("extended", "Bigger Crafting Tables (coming)", ("check",), [], 0, 0,
         "Placeholder: Extended Crafting tables, with automation through Auto Tables or AE2."),
        ("lychee", "Crafting in the World (coming)", ("check",), [], 0, 1.5,
         "Placeholder: Lychee recipes made by dropping items on blocks, lightning and more."),
        ("create", "Contraptions (coming)", ("check",), [], 0, 3,
         "Placeholder: one part made by Create sequenced assembly or mechanical crafters."),
        ("botania", "Runic Altar (coming)", ("check",), [], 0, 4.5,
         "Placeholder: one part made on the Botania runic altar."),
        ("blood", "Blood Altar (coming)", ("check",), [], 0, 6,
         "Placeholder: one part made on the Blood Magic altar."),
    ]),
    ("mv", "7. Medium Voltage", "gtceu:mv_machine_hull", [
        ("aluminium", "Aluminium", ("item", "gtceu:aluminium_ingot", 16), [], 0, 0,
         "Smelted in the electric blast furnace. MV machines are built from it."),
        ("good_circuit", "Good Circuit", ("item", "gtceu:good_electronic_circuit", 2), [], 0, 1.5, ""),
        ("mv_hull", "MV Machine Hull", ("item", "gtceu:mv_machine_hull", 1), ["aluminium"], 2, 0, ""),
        ("mv_motor", "MV Motor", ("item", "gtceu:mv_electric_motor", 2), ["mv_hull"], 4, -1.5, ""),
        ("mv_assembler", "MV Assembler", ("item", "gtceu:mv_assembler", 1), ["mv_hull", "good_circuit"], 4, 0, ""),
        ("mv_circuit_assembler", "MV Circuit Assembler", ("item", "gtceu:mv_circuit_assembler", 1), ["mv_assembler"], 6, 0,
         "Integrated circuits are cheaper and smaller than electronic ones."),
        ("integrated", "Integrated Circuit", ("item", "gtceu:basic_integrated_circuit", 4), ["mv_circuit_assembler"], 8, 0, ""),
        ("mv_chem", "MV Chemical Reactor", ("item", "gtceu:mv_chemical_reactor", 1), ["mv_hull"], 4, 1.5, ""),
        ("ae2", "ME Network and Autocrafting (coming)", ("check",), ["integrated"], 10, 0,
         "Placeholder: Applied Energistics 2 arrives at MV, with tools that show why an autocraft is stuck."),
        ("milestone", "Milestone 1 Complete", ("check",), ["ae2", "mv_chem", "mv_motor"], 12, 0,
         "This is the end of the first release. Later updates continue into HV."),
    ]),
]


def task_snbt(chapter, key, task):
    tid = qid(chapter, key, "task")
    if task[0] == "check":
        return f'{{ id: "{tid}", type: "checkmark" }}'
    _, item, count = task
    count_part = f"count: {count}L, " if count > 1 else ""
    return f'{{ {count_part}id: "{tid}", item: "{item}", type: "item" }}'


def chapter_snbt(index, ch):
    key, title, icon, quests = ch
    lines = ["{",
             "\tdefault_hide_dependency_lines: false",
             '\tdefault_quest_shape: ""',
             f'\tfilename: "{key}"',
             f'\tgroup: "{GROUP_ID}"',
             f'\ticon: "{icon}"',
             f'\tid: "{qid("chapter", key)}"',
             f"\torder_index: {index}",
             "\tquest_links: [ ]",
             "\tquests: ["]
    for qkey, qtitle, task, deps, x, y, desc in quests:
        lines.append("\t\t{")
        if deps:
            dep_ids = " ".join(f'"{qid(key, d)}"' for d in deps)
            lines.append(f"\t\t\tdependencies: [{dep_ids}]")
        if desc:
            paras = desc.split("|")
            body = []
            for i, p in enumerate(paras):
                if i:
                    body.append('""')
                body.append(f'"{esc(p)}"')
            lines.append(f"\t\t\tdescription: [{' '.join(body)}]")
        lines.append(f'\t\t\tid: "{qid(key, qkey)}"')
        lines.append(f"\t\t\ttasks: [{task_snbt(key, qkey, task)}]")
        lines.append(f'\t\t\ttitle: "{esc(qtitle)}"')
        lines.append(f"\t\t\tx: {float(x)}d")
        lines.append(f"\t\t\ty: {float(y)}d")
        lines.append("\t\t}")
    lines += ["\t]", f'\ttitle: "{esc(title)}"', "}", ""]
    return "\n".join(lines)


DATA = """{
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
\ticon: "compactcrafting:field_projector"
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
"""

os.makedirs(os.path.join(OUT, "chapters"), exist_ok=True)


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


write(os.path.join(OUT, "data.snbt"), DATA)
write(os.path.join(OUT, "chapter_groups.snbt"),
      "{\n\tchapter_groups: [\n\t\t{ id: \"%s\", title: \"Milestone 1: Island to MV\" }\n\t]\n}\n" % GROUP_ID)
for i, ch in enumerate(CHAPTERS):
    write(os.path.join(OUT, "chapters", ch[0] + ".snbt"), chapter_snbt(i, ch))

# Sanity checks: dependency keys exist, items exist in the exported registry, ASCII only.
ids_path = os.path.join(ROOT, ".run", "server", "kubejs", "exported", "item_ids.json")
import json
known = set(json.load(open(ids_path))["ids"]) if os.path.exists(ids_path) else None
problems = []
for key, title, icon, quests in CHAPTERS:
    keys = {q[0] for q in quests}
    items = [icon] + [q[2][1] for q in quests if q[2][0] == "item"]
    for q in quests:
        for d in q[3]:
            if d not in keys:
                problems.append(f"{key}/{q[0]}: unknown dependency {d}")
    if known is not None:
        problems += [f"{key}: unknown item {it}" for it in items if it not in known]
for root, _, files in os.walk(OUT):
    for fn in files:
        if any(ord(c) > 127 for c in open(os.path.join(root, fn), encoding="utf-8").read()):
            problems.append(f"non-ASCII text in {fn}")
print("quests:", sum(len(c[3]) for c in CHAPTERS), "chapters:", len(CHAPTERS))
print("problems:", problems or "none")
