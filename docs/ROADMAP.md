# Odd Assembly roadmap

This document plans the pack from where it is now (an island start with a quest
outline to GregTech MV) up to GregTech's late tiers. It covers which mods join
at which tier, how each unusual crafting system gates progression, where every
key material comes from on a void world, and the order to build it in.

It is a draft, written on 2026-12-22, and the mod versions in it were checked
on CurseForge that day. Anything marked "needs a spike" has to be prototyped
before anyone builds on it.

## 1. Where the research disagrees with the request

Four findings change what was asked for. They come first because the rest of
the plan builds on them.

### 1.1 AllTheOres does not fit a GregTech skyblock pack

AllTheOres adds ores, raw ores, ingots, dusts, plates, gears and rods for about
twenty metals and gems. The All the Mods packs (ATM9, ATM10) use it as their
shared material system, in the role GregTech plays in a GregTech pack. This
pack already has GregTech in that role, so AllTheOres would only add
duplicates of GregTech's materials that then have to be unified away.
AllTheOres' main feature, ore generation, also does nothing in this pack's
void world. Its last 1.20.1 build is from May 2024, and it spells aluminium as
"aluminum", which breaks naive tag matching against GregTech's
`gtceu:aluminium_ingot`.

The pack gets one consistent set of metals from **Almost Unified with `gtceu`
as the preferred mod** instead. Almost Unified 0.11.0 has a 1.20.1 build and
ships a GregTech recipe unifier. It also deals with the tin, lead and aluminum
ingots that Ex Nihilo makes itself. The pack's `config/almostunified/unify.json`
puts `gtceu` first in `modPriorities` and gives the "aluminium" tags ownership
of the "aluminum" tags with `tagOwnerships`, as the ATM9 pack does.

**AllTheCompressed is a good fit**, with one limit. It adds 1x to 9x compressed
versions of cobblestone, gravel, sand, dirt, netherrack, end stone and other
vanilla blocks, which suits a sieving start. It has no config or KubeJS hook
for new blocks, so a KubeJS startup script registers compressed Ex Nihilo dust
and crushed blocks.

### 1.2 The latex chain has to be built, not installed

No 1.20.1 Forge mod does "tap a jungle tree, latex drips into a barrel, the
barrel sets into a block of latex":

- TerraFirmaGreg's tap comes from ArborFirmaCraft, which requires
  TerraFirmaCraft.
- The standalone Tree Tap mod (LobsterJonn) fills a bucket item hanging under
  the tap. It produces no fluid that could drip into a barrel.
- Ex Nihilo's barrel has no recipe that turns a fluid into a block on a timer.
  Its timed `transition` recipe turns one fluid into another, and its
  `precipitate` recipe needs an item added.

The owner chose the Ex Nihilo route, which section 6 describes: the Tree Tap
mod fills a latex bucket, and latex in a barrel plus tiny sulfur dust from
sifting precipitates into a latex block.

### 1.3 The Create chemistry addon most people mean does not run on Create 6

Destroy, the best-known Create chemistry addon, says on its CurseForge page
that it is not compatible with Create 6. The owner chose Create 6 with no
chemistry addon.

The reason for wanting a chemistry addon still stands, though. Packs that use
Create alongside GregTech, TerraFirmaGreg among them, tend to end up with
water-wheel farms as an overpowered LV and MV power source, and then every
Create mechanic is useless by HV. Section 7.4 solves both problems with
recipe design and a one-way power rule instead of an addon.

### 1.4 Compact Machines on 1.20.1 already has tunnels

Compact Machines 6.0.3 has item, fluid and energy tunnels on 1.20.1, so
tunnels are not the problem. These are the real gaps:

- There are no redstone tunnels.
- A room only runs while a player is inside it or something chunk-loads it.
  Always-loaded rooms are planned for Compact Machines 7, which is 1.21 only.
- The largest room is 13x13x13 inside, which rules out big GregTech multiblocks.
- An open bug deletes items dropped or broken near a room's ceiling.

Section 9 explains how the pack works around these gaps.

## 2. Decisions so far

The owner has already decided these:

- Minecraft 1.20.1 on Forge, with GregTech CEu Modern as the progression spine.
- A public release, on CurseForge first.
- The first milestone runs from the island start through GregTech MV.
- The unusual crafting comes from Compact Crafting (automated with CC: Tweaked
  turtles), Extended Crafting (which must be automatable), Lychee, Create,
  Botania and Blood Magic.
- Official AE2, not the AE2 UELM fork that Star Technology uses.
- Progression is rebuilt in Star Technology's style, borrowing its
  MIT-licensed scripts with attribution.
- Rubber comes from tapping jungle trees for latex, in the spirit of
  TerraFirmaGreg. Latex sets into blocks through an Ex Nihilo precipitate
  recipe with tiny sulfur dust from sifting.
- Create 6 with no chemistry addon. Create must stay useful at every tier and
  must never become a cheap power source for GregTech. Create's gates must use
  mechanical crafting and its other mechanics, not only sequenced assembly.
- AllTheOres is out, because GregTech is this pack's material system.
- Compact Machines' limits (no redstone tunnels, chunk loading, room size and
  the ceiling bug) are acceptable.
- ULV and LV get a real storage system: Functional Storage drawers, Tom's
  Simple Storage terminals, and Create item vaults as the big chest
  (section 10).
- The shop uses minted coins that players can also craft, and each item in the
  shop unlocks only after the quest where the player first makes it
  (section 11).

## 3. Design rules

Every gating choice below follows these rules. When a later idea breaks one,
change the idea, not the rule.

1. GregTech is the spine. Every metal, dust and plate is a GregTech material,
   and other mods' copies are unified into it.
2. An unusual craft must make something needed per machine or per circuit,
   not a one-off item. That way automating it is the only sensible path,
   which is the point of the system.
3. Each unusual system appears at one tier as a hand-made gate, and players
   should be able to automate it by the next tier, when the demand grows.
4. Every gate has a known automation route, and its quest says how. Turtles
   are the favoured tool wherever a system needs blocks placed or items
   dropped.
5. No gate may depend on a mechanic that only works in singleplayer, so every
   phase ends with a dedicated-server boot, and with a client boot, because some
   crashes only happen there.
6. Each tier needs a named source for every material it consumes. Section 5
   holds that list, and a tier is not done until its row is filled in.
7. Power flows from GregTech into the other systems, never the other way, so
   no other mod can become a cheap GregTech power source.

## 4. Tier ladder

The table shows what each GregTech tier adds. Section 7 explains the unusual
crafting column, and section 5 explains the resource column.

| Tier | Milestone | New resource source | Unusual crafting gates | Storage and AE2 |
|------|-----------|---------------------|------------------------|-----------|
| Steam (ULV) | M1 | Ex Nihilo sieving, compressed sieving from the iron mesh on, latex taps, anvil cracking | Clamp kiln for all bricks, deployer line for vacuum tubes, latex pools for circuit boards, Create precision mechanism for turtles | Drawers, Create item vaults, Tom's storage terminal |
| LV | M1 | GregTech sifter on sieve tables | Create LV mechanism and casing, stone insulators from a chisel in every hull, carbon slugs from a campfire in every resistor, heating coils from a miniaturization field, blast diamonds, a mana junction in each first diode | Tom's crafting terminal, drawer controller |
| MV | M1 | Diamond mesh, fluid drilling, Botania's orechid | Frames and stone insulators in every MV hull, smoked sawdust, tempered rods and forged plungers from the smoker, blast furnace and smithing table, one of four machine cores in every MV machine, wiring harness, clad steel, lightning magnets, crystal farm and lithography, runes, slates, heart valves, oiled bearings from the alchemy table, etched rods from an alchemy array, cut gaskets from the Alchemical Reaction Chamber, a brew of speed from the Botanical Brewery, metamorphic stone from a marimorphosis, Create MV mechanism and casing, Compact Machines as the capstone | First network, 1k and 4k cells, pattern providers on GT input buses |
| HV | M2 | Ore factory multiblock (Star Technology style) | Field cores for field generators, combination crafting, Create HV mechanism and casing | 16k cells, ExtendedAE basics |
| EV | M3 | Void miner tier 1 | 5x5x5 miniaturization, Terrasteel, imbued slates, Elite 7x7 table, Create EV mechanism and casing | 64k cells, GregTech ME buses and hatches |
| IV | M4 | Void miner tier 2 | Demonic slates, Ender Crafter, Botania elven trade, Create IV mechanism and casing | 256k cells, Advanced AE |
| LuV and ZPM | M5 | Void miner tier 3, rare fluid drilling | 7x7x7 miniaturization, Ultimate 9x9 table, Gaia items, ethereal slates, Create LuV and ZPM mechanisms and casings | MEGA cells, GregTech pattern buffer |
| UV and up | M6 | Endgame recipes only | Flux Crafter, singularities, Create UV mechanism and casing | Creative-adjacent cells |

## 5. Where materials come from

A void world has no ores, and GregTech's large miner needs ores in the world,
so the pack has to provide a source for every material. The table names the
source for each tier's key materials.

| Tier | Key materials | Source |
|------|---------------|--------|
| Steam | Iron, copper, tin, gold, lead, nickel, zinc, silver, coal, redstone | Ex Nihilo sieve drops, unified to GregTech raw ore |
| Steam | Rubber | Latex taps on jungle trees (section 6) |
| LV | Aluminium, sulfur, saltpeter, gems (ruby, sapphire, apatite, lapis) | Custom sieve tables by mesh tier, run in the GregTech LV sifter for bulk |
| MV | Silicon, chrome, platinum, nickel, oil | Silicon from sand chemistry, chrome from ruby or the orechid's chromite, platinum from a diamond mesh or the orechid's cooperite, oil from the fluid drilling rig |
| HV | Titanium (rutile, ilmenite), tungsten precursors, certus quartz | An ore factory multiblock that turns compressed crushed stone into GregTech ores, adapted from Star Technology |
| EV | Tungsten, iridium, osmium, platinum group | Void miner tier 1 (a KubeJS GregTech multiblock) and platinum group sludge chemistry |
| IV | Naquadah, europium, rare earths | Void miner tier 2 |
| LuV and up | Trinium, neutronium precursors, rare fluids | Void miner tier 3 and fluid drilling in other dimensions |

**The HV ore factory** is a KubeJS GregTech multiblock (`kubejs/startup_scripts/ore_factory.js`, recipes in
`kubejs/server_scripts/ore_factory.js`). It is a 3 by 3 by 3 cube of clean stainless steel casing around a
stainless steel gearbox, with item input and output buses, a maintenance hatch and an energy hatch. Its recipes
cost 480 EU per tick, so it needs an HV energy hatch. One compressed crushed stone gives the raw ores of that
stone in 20 seconds: granite gives ilmenite (titanium) and magnetite, end stone gives scheelite and tungstate
(tungsten, which nothing else in the pack gives), and diorite gives certus quartz in bulk and quartzite. The
amounts are a first guess for the playtest. The controller takes an HV hull, two HV motors, an HV circuit,
two stainless steel plates and three stainless steel gears. It adds no sieve drop and no compressed block, and
sieves, the sifter and the orechid give what they gave before. Its quest is in the HV chapter.

The sieve tables are in `kubejs/server_scripts/sifting.js`. Each mesh keeps the
drops of the weaker meshes and adds its own:

| Block | String mesh | Flint mesh adds | Iron mesh adds | Diamond mesh adds |
|-------|-------------|-----------------|----------------|-------------------|
| Gravel | Flint | Coal, iron, copper, tin, zinc and lead pieces | Diamond, raw emerald | More metal and gems |
| Sand | Cactus, sugar cane, cocoa | Gold and silver pieces, raw salt, raw saltpeter | Raw nether quartz, raw apatite | More metal, quartz and apatite |
| Dust | Bone meal, gunpowder, tiny sulfur dust | Redstone, raw sulfur, raw lapis, nickel pieces | Glowstone, blaze powder | More redstone and nickel |
| Crushed andesite | - | Raw stibnite (antimony), raw pyrolusite (manganese) | Aluminium pieces, raw bauxite (gallium), raw realgar (arsenic), raw graphite | More of the iron mesh's drops |
| Crushed diorite | Amethyst | More amethyst | Raw certus quartz, raw sapphire, raw cobaltite, raw vanadium magnetite | Platinum pieces |
| Crushed granite | - | Raw cassiterite (tin), raw tetrahedrite (copper), raw ruby | Uranium pieces | More uranium and ruby |

Crushed netherrack and crushed end stone keep Ex Nihilo's own drops, and so do
dirt, leaves, soul sand and every block that is sifted in water.

Dirt gives pebbles of andesite, diorite and granite. In bulk, players make
these rocks from cobblestone and nether quartz, and a GregTech rock breaker
makes them from MV on.

**The orechid is the second MV ore source.** It turns stone into ore for 17500 mana a
block. On plain stone it gives thirteen GregTech ores, four of which no sieve gives:
garnierite, chromite, molybdenite and cooperite. On deepslate it keeps vanilla's ores. The
pack replaces the pixie dust in its recipe, which only the elves of a later tier sell.

**Fluid drilling works over the void.** GregTech picks a fluid vein for every 8
by 8 chunks from the world seed and the biome, and it never looks at the blocks
below. A survey of 1024 veins on the test server found a fluid in every one:
84% held a kind of oil and 16% held natural gas. An MV fluid drilling rig that
stood over the void at height 100 formed and pumped light oil into its output
hatch. The rig is therefore the MV oil source, and `check_pack.py` knows it. A
client test must still confirm that a player can build and run the rig by hand.
Prospectors show fluid veins only from HV on, so at MV players try a spot.

One resource question is still open:

- **Nether and End access (Medium risk).** Skyblock Builder can generate void
  Nether and End dimensions. Netherrack and end stone come from Ex Nihilo
  barrel recipes, and blazes and endermen come from Ex Nihilo dolls. The plan
  assumes those dimensions stay void, and how players first reach the End is
  not designed yet.

## 6. Latex and rubber

Players tap jungle trees for latex, let the latex set into a block in an Ex
Nihilo barrel, and process the block into rubber. This replaces GregTech's
rubber trees, and the pack gives no source for GregTech rubber saplings or logs.
`kubejs/startup_scripts/latex.js` registers the fluid and the block, and
`kubejs/server_scripts/latex.js` holds the recipes:

1. A player gets jungle saplings by sieving dirt with the string mesh.
2. A tap from the Tree Tap mod hangs on a jungle log with a bucket under it. The
   bucket fills with `odd:latex` in two minutes, and a click with an empty bucket
   takes the latex.
3. The player or a turtle pours the bucket into an Ex Nihilo barrel. One
   `gtceu:tiny_sulfur_dust` sets the latex into an `odd:latex_block`. Tiny sulfur
   comes from sifting dust.
4. The latex block becomes GregTech raw rubber (`gtceu:raw_rubber_dust`) or
   sticky resin (`gtceu:sticky_resin`):

| Recipe | Result for one latex block |
|--------|----------------------------|
| Furnace | 3 raw rubber |
| Steam or LV extractor | 8 raw rubber |
| Crafting | 4 sticky resin |

One sticky resin gives 2 raw rubber in an extractor, so both ways through the
extractor give the same amount. The pack removes GregTech's recipes that make raw
rubber or resin from slime balls, because Create makes slime balls from flour and
dye. From HV on, GregTech's styrene-butadiene chemistry takes over as the bulk
source.

**The spike succeeded, so the pack needs no tap block of its own.** On the
dedicated server a tap on a jungle log filled a latex bucket. A turtle then took
the full bucket, poured it into a barrel, dropped in the sulfur and picked up the
latex block, three times in a row. The turtle gets its empty buckets back and
needs no fuel. The spike also found two problems:

- Tree Tap throws the full bucket into the world. A script puts it into the
  inventory of whoever clicked instead, so a turtle keeps it.
- A turtle may only use blocks in the `computercraft:turtle_can_use` tag, so the
  pack adds the Ex Nihilo barrels to it.

A client test must still confirm how the tap, the hanging bucket, the fluid and
the block look, that a player's click puts the latex bucket in their hand or
inventory, and that JEI and EMI show the tap and barrel recipes.

## 7. What each unusual system is for

Each system below lists its gates by tier, the item it makes and how players
automate it. Item IDs that start with `odd:` are new KubeJS items. Every other
ID was checked against the pack's item export.

### 7.1 Compact Crafting (miniaturization fields)

Every field up to MV is a 3x3x3 cube. `scripts/gen_fields.py` holds all layouts, and
writes the recipes and the module that the turtle program reads.

| Tier | Field | What goes in | What comes out | Who needs it |
|------|-------|--------------|----------------|--------------|
| LV | `cupronickel_coil` | 12 windings, 8 bronze frame boxes, 3 firebricks, tin alloy ingot | 6 coils | The blast furnace (16) and thermal cores |
| LV | `miniaturized_frame` | 26 steel frame boxes, redstone block, ender pearl | 4 frames | Every MV hull |
| MV | `forge_core` | 4 MV hulls, harness, 10 clad steel, 8 steel frame boxes, 4 gearboxes, LV piston | 4 cores | Machines that hit, cut and press |
| MV | `thermal_core` | 4 MV hulls, harness, 10 clad steel, 8 firebricks, 4 coils, blaze powder | 4 cores | Machines that burn and melt |
| MV | `reaction_core` | 4 MV hulls, harness, 10 fluid tanks, 8 mana glass, 4 solid casings, blank slate | 4 cores | Machines that stir and split fluids |
| MV | `logic_core` | 4 MV hulls, harness, 10 redstone blocks, 8 quartz glass, 4 computers, charged certus | 4 cores | Assemblers, engravers, scanners |
| MV | `kanthal_coil` | 12 kanthal windings, 8 aluminium frame boxes, 3 firebricks, copper ingot | 6 coils | A better blast furnace |
| MV | `machine_tiny` to `machine_maximum` | 26 walls, a block that sets the size, pocket anchor | 1 room | Compact Machines (section 9) |
| HV | `field_core` | 16 manasteel blocks, 6 HV hulls, 4 HV casings, harness, field catalyst | 4 cores | Every field generator from HV up |
| EV | `ev_motor_core` | 5x5x5 layers of titanium frames, EV hulls and a wiring harness, field catalyst | 2 cores | Every EV electric motor |

`MV_CORES` in `compact_crafting.js` says which core each MV machine takes. Hatches, buses,
buffers, transformers and AE2's blocks keep the plain hull, because players need them by
the dozen.

- **HV:** an `odd:field_core` goes into every field generator from HV up
  (`gtceu:hv_field_generator` and higher), because a field generator should
  come from a field. `field_generators.js` adds one core to the assembler and assembly
  line recipe of each tier, and removes the hand recipes, which have no cell left for it.
  `scripts/checks/field_core.py` fails `check_pack.py` when a recipe of such a machine
  takes no core. The catalyst of the field is the `odd:field_catalyst` of section 7.2. The
  values of both fields (amounts, times) are starting values that a playtest settles.
- **EV:** the `ev_motor_core` recipe is a 5x5x5 field with five layers. Every EV
  electric motor recipe takes a core, and the turtle program places each layer
  in order.
- **LuV and up:** 7x7x7 recipes make quantum parts, such as an ingredient of
  `gtceu:quantum_eye`.

Players automate fields with turtles that carry an Advanced Peripherals chunk
controller. The Match Field Proxy gives a redstone signal while the pattern is
complete or shrinking, so a turtle can check it before throwing the catalyst and
can see when the field is done. The turtle picks up the output.

Every turtle in the pack knows seven programs: `field`, `tend`, `dip`, `blast`, `strike`,
`runes` and `latex`. `frames`, `diamonds` and `certus` are short names for three of their
jobs. They are Lua files in `kubejs/data/computercraft/lua/rom`, and the comment at the top
of each one describes its layout. On the test server they ran every field, kiln, pool and
blast with no player online, and the frame turtle went on after a restart.

The recipes are data files in `kubejs/data/odd/recipes/compact_crafting/`, because
KubeJS cannot create this recipe type. The pack removes four of the mod's example
recipes, which made diamonds from glass or iron and would bypass section 7.3.

### 7.2 Extended Crafting

- **MV:** the Advanced 5x5 table makes the AE2 ME Controller and ME Drive. The table
  takes a block of aluminium instead of gold, so it belongs to MV. The basic table and
  its auto table are within reach at LV.
- **MV:** the same table makes the wiring harness, which is the middle of every machine
  core field, and the pocket anchor of section 9. With 25 cells they do not fit a molecular
  assembler, so they need an auto table or Applied Extended Crafting's assembler.
- **HV:** combination crafting on the pedestal altar fuses Botania and Blood
  Magic materials into hybrid items, starting with the field core's catalyst. A manasteel
  ingot on the crafting core, and a mana pearl and a reinforced slate on its pedestals, give
  one `odd:field_catalyst`. The core runs on 51200 Forge Energy at 512 per tick, which a
  GregTech cable of MV gives directly (the pack keeps GregTech's native EU to FE on, and its
  energy converters off, so the cable touches the core). Hoppers feed the core and the
  pedestals, so the craft automates. Other combination recipes are later slices.
- **EV:** the Elite 7x7 table makes the GregTech assembly line controller
  (`gtceu:assembly_line`) from EV casings, motors, circuits, emitters, a robot
  arm and a sensor, and the cleanroom (`gtceu:cleanroom`) from EV casings,
  motors, circuits, printed epoxy boards and Terrasteel. The Elite Auto Table
  and Applied Extended Crafting assembler can repeat these recipes.
- **IV:** the Ender Crafter makes timed recipes for AE2 storage components.
- **LuV:** the Ultimate 9x9 table makes fusion reactor controllers
  (`gtceu:luv_fusion_reactor`).
- **UV:** the Flux Crafter and singularities make endgame items.

The mod puts nether stars into every auto table, and nobody fights the Wither at
MV. The basic auto table takes LV circuits instead, and the advanced one takes MV
circuits. Singularities are switched off in `config/extendedcrafting-common.toml`
until UV.

Players automate tables with an Auto Table, which pulls from a chest directly
above it, or with Applied Extended Crafting 1.2.0, which adds an AE2
assembler for every table tier driven by processing patterns.

### 7.3 Lychee in-world crafting

Each craft is a different automation problem. `kubejs/server_scripts/lychee.js` holds them:

| Tier | Craft | Replaces | The problem |
|------|-------|----------|-------------|
| Steam | An anvil cracks compressed gravel, andesite, diorite and granite into crushed ore | - (an extra route) | Lift the anvil again |
| Steam | An anvil flattens a metal block into 8 plates (10 metals) | - (an extra route) | The same, with spare anvils |
| MV | An anvil flattens a coal block into 8 carbon sheets, and every craft of MV casings takes 4 | - (new part) | The same, and the coal block comes from nine coal |
| Steam | Smoke from campfires bakes coke oven bricks, firebricks and mud | The furnace and crafting recipes of both bricks | Blocks finish at random times |
| Steam | A pool of latex coats wood plates and thin cables, creosote soaks planks | Every other resin circuit board recipe | The pool empties by chance |
| LV | A blast turns 2 coal blocks into a diamond | - | Exact amounts, blast-proof tools |
| MV | A blast welds aluminium and steel into 3 clad steel | New item | The same, with two inputs |
| MV | Lightning magnetizes steel rods and charges certus quartz | The MV polarizer for steel | Storms are rare |
| MV | A Tesla coil magnetizes steel rods for 8000 FE, and its recipe takes one magnetic steel rod, so the first coil costs a storm | The MV polarizer for steel | Power |
| MV | Dripstone grows crystals on a crystal bed | Gallium arsenide in the silicon boule | Slow, and needs a loaded chunk |
| MV | A pool or a spout coats wafers, light in water develops them | Plain wafers in the laser engraver | Light, and telling wet from dry |
| MV | Water quenches hot kanthal | - (next to the chemical bath) | The pool empties by chance |

Lychee needs the mod Kiwi for the crafts that tick at random. Smoke reaches two layers of
bricks, so kilns grow wide. An item sinks in a pool, so the hole must be one block deep. One
lightning strike changes at most 16 items and destroys the rest. Explosives are GregTech's
powderbarrels, because TNT needs toluene, and only a flint and steel lights them.

LycheeJS turns a plain string in `block_in`, `source_block` or `target_block` into an empty
predicate. Write `{ blocks: ['id'] }` instead. `check_pack.py` fails on an empty one.

### 7.4 Create

Create has two problems in GregTech packs. Once players can turn rotation into
electricity, water wheels and windmills become a free, overpowered LV and MV
power source. Then, because GregTech machines do every Create recipe faster,
Create stops mattering by HV. TerraFirmaGreg shows both problems. A third
problem is that packs use only sequenced assembly, and mechanical crafters
rarely make anything beyond Create's own crushing wheels. The pack avoids all
three with four rules:

1. Power only flows from GregTech into Create. The pack removes every recipe
   that turns rotation into electricity. The alternator from Create Crafts &
   Additions is the only such device in the pack, and it is hidden from JEI and
   EMI. Crafts & Additions' electric motor stays. GregTech machines never run on
   rotation.
2. Create's own power sources stay small. Water wheels, windmills and steam
   engines stay in for the steam era, but the pack lowers their stress
   capacity in `defaultconfigs/create-server.toml`, as the table below shows. A
   Create factory past LV therefore needs electric motors, which makes it a
   consumer of GregTech power.
3. Every tier needs parts that only Create makes, and they come from several
   Create mechanics, not just one. The list below names them.
4. Each tier's Create recipes get bigger or longer, so a player's Create
   factory has to grow with every tier instead of going idle.

Forge copies that file into each new world, in single player and on a server. A
world that already exists keeps its old values. A clean boot of the test server
loaded these values:

| Source | Create's value | Pack's value | Stress units it gives |
|--------|----------------|--------------|-----------------------|
| Water wheel | 32 | 16 | 128 |
| Large water wheel | 128 | 48 | 192 |
| Windmill | 512 | 64 | At most 1024, with 128 sails |
| Steam engine | 1024 | 64 | About 1024 at full heat |
| Electric motor | 64 | 64 | About 4350 on one amp of LV, at most 16384 |

One water wheel runs exactly one mixer at its lowest working speed of 32 RPM, so
an early wheel is worth building. Replacing one LV motor takes 34 water wheels or
23 large ones. The first playtest must still confirm that this feels right.

Each Create mechanic has its own job:

- **Sequenced assembly** makes one mechanism per tier: the precision mechanism at
  steam, `odd:lv_mechanism`, `odd:mv_mechanism` and so on up to `odd:uv_mechanism`.
  The deployer inputs are that tier's small gear, small spring and cable, on that tier's
  plate. LV goes through the line once, MV twice and HV three times. GregTech has no
  stainless steel small spring, so HV takes the small steel spring. Each tier's robot arm and conveyor
  module needs its mechanism, for example `gtceu:hv_robot_arm`. In the robot arm it takes
  the place of one cable, which it contains. The precision mechanism goes into CC:
  Tweaked turtles, which ties Create to the turtle theme from the start.
- **Crushing wheels and the millstone** make the grit for every MV mechanism.
  Either machine grinds the input by hand, and belts, funnels and a chest automate
  the line. The Steam Age quest teaches both routes.
- **Basin compacting and the mechanical press** turn that grit into a pressed
  core. A basin compacts two grits; a press finishes the core. Both outputs are
  needed for each MV mechanism, so an automated line has to carry items between
  the basin and press.
- **Mechanical mixing** blends the pressed core with steel dust. Every MV
  mechanism takes the resulting core, so a basin and mixer line supplies the
  mechanism line. The Steam Age quest teaches the hand setup and automation.
- **Mechanical crafting** makes each voltage tier's machine casing, from
  `gtceu:lv_machine_casing` up, which every single-block GregTech machine
  needs. Before the LV and MV crafter walls, a spout heats one steel or aluminium
  plate with 100 mB of lava and an encased fan quenches it through water.
  LV takes 21 cells of a 5x5 grid and gives two casings for 16 steel plates.
  MV fills a 6x6 grid and gives three casings for 24 aluminium plates, four LV-extruded long steel rods and four carbon
  sheets from a falling anvil. Because each craft consumes one quenched plate, removing filling or washing
  stops both casing recipes. The grid grows
  to 9x9 at IV and beyond, so players need wider crafter arrays fed by belts. HV fills a
  7x7 grid with 32 stainless steel plates and four tempered rivets (see superheated mixing)
  and gives four casings, so a casing line runs a blaze burner, a mixer and a crafter array. This differs from
  Extended Crafting, whose tables make one-off controllers (section 7.2),
  because casings are needed in bulk.
- **Fan processing** gives Create-only intermediate steps. Washing GregTech's
  crushed ore gives purified ore and bonus nuggets from steam on. Create itself haunts
  sand into soul sand.
- **Superheated mixing** in a basin over a blaze burner fed with blaze cake
  makes one catalyst or alloy per tier from HV on. Each tier's catalyst is
  picked when that tier is built. HV makes tempered rivets from four stainless steel bolts
  and one blaze powder (four rivets), and a basin over a plain burner does nothing with them.
- **Mechanical saws** cut aluminium rods into the shafts every MV motor needs.
  The saw has a hand route on a depot and a belt-fed automation route.
- **Deployers** place gold foil on every phenolic printed circuit board.
  **Item drains** empty glue buckets and leave glue beads for those
  boards. Each has a hand route and a belt-fed automation route.
- **Fan haunting** turns certus quartz dust into the silica used by printed
  boards, with soul fire under the fan.
- **Contraptions** with mechanical saws and harvesters run the jungle and
  sapling farms that the latex chain and the sieves depend on.
- **Item vaults** are the pack's large chests (section 10).

Before LV, Create's mechanical press and mixer also give a kinetic route to
early plates and bronze, next to GregTech's steam machines. Once AE2 exists,
players feed Create lines from pattern providers.

### 7.5 Botania

Floral fertilizer grows the mystical flowers on a void world, and it only needs
bone meal and dyes. Endoflames that burn coal make the first mana. The pack
removes the mana fluxfield, because it turns mana into Forge Energy.

- **MV:** the four elemental runes from the runic altar go into MV emitters and
  sensors. An emitter sends, so `gtceu:mv_emitter` takes fire and air. A sensor
  receives, so `gtceu:mv_sensor` takes water and earth. Only an assembler makes the
  emitter, because its recipe no longer fits a crafting grid. An LV assembler is enough.
- **MV:** a mana pool turns a small pile of gallium arsenide into four
  `odd:doped_junction` for 4000 mana, so mana makes the rare gallium go four times as far. A
  junction takes the place of the gallium arsenide in the four stock diode recipes. The two
  stock silicon wafer recipes (`diode_polyethylene_wafer` and `diode_polyethylene_annealed_wafer`)
  stay as GregTech ships them, need no junction and no mana, and give 2 and 4 diodes. Gallium
  arsenide goes into no assembler recipe directly.
- **MV:** the Botanical Brewery brews a vial of speed (a nether wart, sugar and redstone dust
  in a vial of mana glass), and every `gtceu:mv_electric_pump` takes one. Only an assembler
  makes the pump, because its grid has no room for the vial. A hopper cannot fill the
  brewery, but a turtle can click the items into it, and `botania:brewery` is in the tag of
  blocks that turtles may use.
- **MV:** a marimorphosis turns stone into one of eight kinds of metamorphic stone, by the biome
  around it. The tag `odd:metamorphic_stones` holds all eight, and every `gtceu:mv_machine_hull`
  takes one block of any of them. In the crafting grid the stone takes the place of one wrought
  iron plate, because the assembler recipe asks for polyethylene and the MV chemical reactor
  that makes it needs hulls.
- **HV:** the seasonal runes go into HV emitters and sensors, and manasteel
  makes the field core's casing.
- **EV:** Terrasteel from the Terrestrial Agglomeration Plate goes into EV
  emitters and sensors.
- **IV:** elven trade through the Alfheim portal makes elementium parts.
- **LuV:** Gaia spirits from the Gaia Guardian fight go into LuV field
  generators.

The runic altar cannot take hopper or pipe input. The turtle program `runes` clicks the
items onto the altar, starts it with a Wand of the Forest and takes the runes. The altar
tosses the runes up, so three blocks around the space above it keep them in reach. The
test server made all four runes this way, with mana added by commands. A mana spreader
gives the mana in play, 5200 for each craft. Applied Botanics stores mana in
AE2.

### 7.6 Blood Magic

Blood Magic slates go into GregTech circuit boards, one slate grade per
board tier, so every circuit costs blood:

- **MV:** blank slates go into the bare phenolic board (`gtceu:phenolic_circuit_board`).
  An LV assembler presses one slate, two smoked sawdust and 100 mB of glue into two
  blanks. Three more LV assembler steps add 250 mB of molten resin, 100 mB of
  fermented mash and 100 mB of scrubbed air, one fluid per step. A brewery and
  fermenter supply the mash; a gas collector and air scrubber supply the air.
  The chemical reactor then etches each bare board into a
  `gtceu:phenolic_printed_circuit_board` with GregTech's own amounts, two tufts of
  glass wool, and no slate.
  No hand recipe is left.
- **MV:** a rubber ring in the altar becomes an `odd:heart_valve` for 500 life essence.
  Every MV pump takes two. The MV chemical reactor, mixer, centrifuge, ore washer and
  chemical bath take pumps in place of plain motors.
- **HV:** reinforced slates go into plastic boards
  (`gtceu:plastic_printed_circuit_board`).
- **EV:** imbued slates go into epoxy boards
  (`gtceu:epoxy_printed_circuit_board`).
- **IV:** demonic slates go into fiber-reinforced boards.
- **LuV:** ethereal slates go into multilayer fiber-reinforced boards.

The blood altar takes items and fluids through pipes and hoppers, so it
automates easily. Life essence comes from a Well of Suffering next to a mob
farm, and the BloodMagic AE2 Addition mod connects the altar to AE2.

The Well of Suffering needs dusk runes. The mod makes the dusk tool in a tier 4
altar, which needs bloodstone from dungeons, so the pack makes it in a tier 3
altar like the other inscription tools. The dusk ritual diviner, which places the
ritual's 36 stones, takes imbued slates from the same altar instead of demonic ones.

Three more stations of the mod gate the MV machine parts. Each makes one part, and each has
a gate quest in the MV chapter that says how to do it by hand and how to automate it:

- **MV:** the alchemy table makes four `odd:oiled_bearing` from two steel rings and plant oil
  for 500 life essence, with a weak blood orb in its slot. Every `gtceu:mv_electric_motor`
  takes one, next to its tempered rod (section 7.10).
- **MV:** an alchemy array turns an aluminium rod and a slate vial into an `odd:etched_rod`,
  and every `gtceu:mv_electric_piston` takes one in place of an aluminium rod. The forged
  plunger of section 7.10 takes the place of the other rod, so a piston has no plain rod left. A
  turtle draws the array again for each craft, because an array works once.
- **MV:** the Alchemical Reaction Chamber cuts a rubber plate into an `odd:cut_gasket` with a
  cutting fluid, and every `gtceu:mv_electric_pump` takes one besides its two heart valves and
  its two bundles of plant fibre (section 7.11).

GregTech's own recipes for the motor and the piston are gone. Only an assembler makes the motor
and the pump, because the crafting grid has no cell left for the new parts. The piston keeps a
grid recipe, and it takes the etched rod and the forged plunger like the assembler recipe does.
The recipes of the motor and the piston are in `kubejs/server_scripts/stations.js`, and the
pump is in `blood_magic.js`.

The three forms above, the brewery and the marimorphosis of section 7.5 are in the table `FORMS`
of `scripts/checks/forms.py`, as `alchemy table`, `alchemy array`, `reaction chamber`,
`botania brewery` and `botania marimorphosis`, so the rules of section 7.11 hold for them.
`python scripts/check_pack.py --form NAME` takes every recipe of one form out and lists the
quest items that a player loses. `check_pack.py` fails when one of the five stops taking away a
quest item, or when the MV factory takes fewer than 10 crafts of it. After a boot,
`scripts/test_forms_export.py` also names the quest item that each of the five takes away: the
motor, the MV assembler, the pump for the chamber and for the brewery, and the hull.
A marimorphosis only gives chances, so its recipes have no price and the factory counts no craft
of them. Its crafts are the blocks of metamorphic stone that the hulls use up, which
`chance_crafts` in `scripts/checks/factory.py` counts.

A blank slate costs 1000 life essence, so MV circuits cost this much:

| MV circuit | Life essence |
|------------|--------------|
| `gtceu:good_electronic_circuit` | 500 |
| `gtceu:good_integrated_circuit` | 250 |

A cut with the sacrificial knife gives 200 life essence, and the Well of Suffering gives
500 for each zombie. One zombie therefore pays for one or two circuits (Low risk). The
first playtest should confirm that this feels right.

### 7.7 AE2

AE2 tiering follows Star Technology's model of one cell size per voltage tier.
Star Technology built that model on the UELM fork, so `ae2.js` takes over the idea and
writes its own recipes. The parts of an addon take a processor or a GregTech circuit of
their tier.

- **MV:** the first network. The ME Controller and Drive come from the 5x5
  table, and processors are made in the GregTech forming press and assembler
  instead of the inscriber, which is removed. The silicon print goes on an
  `odd:developed_wafer`, so each processor takes one, and a piece of charged redstone from the charger
  (section 7.12). 1k and 4k cells are available.
  Autocrafting works by putting pattern providers next to GregTech machines' ordinary
  input buses. A void world has no meteorites, so a mixer makes sky stone dust and a
  forming press makes the processor presses.
  Every pattern provider takes an AE2 facade (any block's) in the middle of its recipe,
  so the facade craft is a gate that a factory meets once per automated machine. A molecular
  assembler makes facades without a player.
- **HV:** 16k cells, Applied Flux and ExtendedAE basics, such as the extended pattern
  provider. A polarizer charges certus quartz.
- **EV:** 64k cells, the assembler matrix, singularities, and GregTech's own ME input and
  output buses and hatches, which are EV parts in GregTech 7.5.3.
- **IV:** 256k cells and Advanced AE's quantum computer.
- **LuV and up:** GregTech's ME pattern buffer, which is a LuV part, and MEGA cells: 1M at
  LuV, 4M at ZPM, 16M at UV, 64M and 256M at UHV.

Rule 7 removes every block that makes power for the network: the vibration chamber, the
crystal resonance generator and the blood generator. A GregTech cable on an energy
acceptor powers it instead.

From MV on, the pack includes four tools for finding autocrafting
bottlenecks: AE2 Crafting Time (stall alerts, blocked inputs and time
estimates), AE2: Crafting Tree, AE2 Network Analyser and AE2 Crafting
Optimizer.

This changes the first milestone's requirements. They said GregTech's ME
hatches must be usable at MV, but that cannot hold, because the hatches are EV
parts. The new requirement is that MV autocrafting works through pattern
providers on GregTech input buses, and that ME hatches arrive at EV.

### 7.8 What the odd crafts cost a factory

Rule 2 says that an odd craft must be needed per machine or per circuit. This table proves
it with numbers. `python scripts/check_pack.py --factory` computes them for 60 MV machines, a
blast furnace, 64 MV circuits and a first ME network, along the cheapest recipe of every item, so run it again
after a recipe change.

| Craft | Amount | Automated by |
|-------|--------|--------------|
| Latex blocks set in barrels | 165 | Turtle program `latex` |
| Boards dipped in latex | 158 | `dip boards`, or a Create pump with an open pipe |
| Firebricks from the kiln | 28 (and 32 or more for the primitive blast furnace) | `tend fire`, or deployers and drills |
| Magnetic steel rods | 188 | Tesla coils, `strike steel` |
| Clad steel | 60 (5 blasts) | `blast clad` with an advanced turtle |
| Frames | 66 (16 fields) | `field miniaturized_frame` |
| Stone insulators | 132 (two in each of the 66 MV hulls) | A mechanical chisel with its filter on the insulator |
| Coils | 24 (4 fields) | `field cupronickel_coil` |
| Machine cores | 60 (15 fields) | `field forge_core` and so on |
| Wiring harnesses | 15 | Advanced auto table |
| MV mechanisms | 63 | Deployer line |
| Doped junctions | 56 (14 piles, 56000 mana) | Dropper and hopper on a mana pool |
| Slates and heart valves | 62 and 36 (80000 life essence) | Pipes on the altar, Well of Suffering |
| Oiled bearings | 46 crafts for 186 | Hoppers on the alchemy table |
| Etched rods | 50 | A turtle that draws an alchemy array again for each rod |
| Cut gaskets | 18 | Hoppers on the Alchemical Reaction Chamber |
| Vials of the brew of speed | 18 | A turtle that clicks the ingredients into the brewery |
| Metamorphic stone | 66 | A turtle around a marimorphosis, with a cobblestone generator |
| Developed wafers | 161 | Create spout and a lit stream, or two pools |
| Silicon seeds | 80 (40 grown clusters) | `tend crystals` |
| Carbon slugs baked on a campfire | 141 (one in every four resistors) | `bake` with a turtle on a campfire |
| Smoked sawdust | 116 (two in every pair of phenolic boards) | Hoppers around a smoker |
| Tempered rods | 186 (one in every MV motor) | Hoppers around a blast furnace |
| Forged plungers | 50 (one in every MV piston) | A molecular assembler with a smithing pattern |
| Charged redstone | 140 (one in every processor) | Hoppers around a charger |
| Fluix crystals grown in water | 38 crafts of 2, with 34 more for certus quartz | `soak`, a turtle over a pit of water |
| Smooth sky stone | 24 (12 in every controller) | `heat`, a turtle with a charged entropy manipulator |

Each pile gives four doped junctions for 4,000 mana. The earlier 137-junction example needs
35 whole piles (140,000 mana), not 34.

Vacuum tubes are missing, because integrated circuits replace them once the laser engraver
runs. Until then each LV circuit takes two, and only a deployer line makes them.

`check_pack.py --gates` lists every `odd:` part with its users, and every recipe that goes
around it. The ways around are the phosphorus doped wafers, which need an HV blast furnace, and
the stock silicon wafer diodes, which skip the doped junction on purpose.

### 7.9 Chiseling

Rechiseled adds the chisel, a hand tool that turns a block into another variant of the same
group, and Rechiseled: Create adds the mechanical chisel. It works like Create's mechanical saw:
a shaft turns it, a belt, a funnel or a dropped item feeds it, and a filter picks the variant.
Both mods read their groups from data files, not from recipes, so `check_pack.py` reads the
pack's own groups from `kubejs/data/*/chiseling_recipes` (`scripts/checks/rechiseled.py`).

| Tier | Gate | Item | Amount | Hand route | Automation |
|------|------|------|--------|------------|------------|
| LV | Stone insulators | `odd:stone_insulator` | 2 in every LV hull, one beside each cable | Chisel on a block of smooth stone, one block for one insulator | Mechanical chisel, filter on the insulator |
| MV | Stone insulators | `odd:stone_insulator` | 2 in every MV hull, next to the frame | The same | The same, because the 66 hulls of a factory take 132 |

The insulator is a block, because a chisel only works on blocks, and it looks like the stack of
ribbed discs that holds a wire on a power pole. Nothing but the chisel makes it: no stonecutter,
saw or crafting grid recipe has it as a result. The group holds smooth stone and the insulator, so
the chisel also turns an insulator back into smooth stone. Smooth stone is cheap, so the gate is the act
of chiseling, and not the stone. A turtle cannot work the chisel's screen, so a turtle program cannot
replace the mechanical chisel. The chisel's decorative variants stay free. Steam hulls are bricks and
take no insulator. `scripts/test-turtles.ps1 -Group world` drops 8 smooth stone on a filtered
mechanical chisel and expects exactly 8 insulators and nothing else.

### 7.10 The vanilla stations

The furnace, the crafting grid and the GregTech machines make everything that the blast furnace, the
smoker, the campfire and the smithing table make, so a player could skip all four. Each of them now
makes one part that goes into a part of every machine, and no other station makes it. The recipes
are in `kubejs/server_scripts/stations.js`. Removing a station's whole recipe type still leaves
the other three gates standing, and `scripts/checks/stations.py` proves each one after a boot: it takes
away every recipe of the type, names the quest items that a player loses, and counts the factory's crafts
of the pack's own recipes on that station, which must be at least ten (the bar of rule 2).

| Tier | Station | Part | Where it goes | Hand route | Automation |
|------|---------|------|---------------|------------|------------|
| LV | Campfire | `odd:carbon_slug` | Every GregTech resistor, so every circuit. Coal dust and carbon dust no longer make one. | Charcoal dust on a lit campfire, four at a time, 30 seconds each | `bake`, a turtle on a lit campfire. The campfire is in the tag `computercraft:turtle_can_use`. |
| MV | Smoker | `odd:smoked_sawdust` | 2 in every pair of phenolic boards, next to the blank slate | Wood dust and fuel in a smoker, 5 seconds each | A hopper above, a hopper below and a hopper at the side for fuel |
| MV | Blast furnace | `odd:tempered_rod` | 1 in every MV electric motor, in place of one aluminium rod | An aluminium rod and fuel in a blast furnace, 5 seconds | The same hoppers as the smoker |
| MV | Smithing table | `odd:forged_plunger` | 1 in every MV electric piston, in place of one aluminium rod | A steel bolt as the template, an aluminium rod and an aluminium plate | A molecular assembler with a smithing pattern, because a smithing table has no inventory |

The campfire's slug is the LV gate, because a resistor is the first part that every circuit has
in bulk. The other three sit at MV, which is the last tier that the pack has built. HV and later
stations belong to the tier issues. A steel bolt takes the place of the smithing template, which no
void world contains. The quest book has a gear-shaped gate quest for each station, in the LV and MV
chapters, that teaches the hand route and the automation. `scripts/test-turtles.ps1 -Group world`
runs a smoker and a blast furnace on hoppers with four items each, and a `bake` turtle on a
campfire with four dust, and expects four of each part. The smithing table is the one gate that only
an AE2 pattern automates, and that is the owner's choice (issue 29): a molecular assembler with a
smithing pattern is the route, and the owner asked for it to be proven on the server. The same group
builds a small ME network (a creative energy cell, a drive with a cell, a crafting storage, a pattern
provider holding the smithing pattern, a molecular assembler and an interface with a crafting card
that keeps 4 plungers in stock, fed from a chest by a hopper) and expects 4 forged plungers in the
interface. Nothing else on that network can make one.

### 7.11 More forms of crafting

A form of crafting is a station, a tool or a mechanic in the world that has recipes of its own.
`python scripts/check_pack.py --form NAME` takes every recipe of one form out of the pack and
lists the quest items that a player can no longer reach. Before this change, none of the six existing forms
below lost one: the hammer, the crook, the crucible, composting, the barrel that sets a fluid solid
and the falling anvil were all one of two routes to the same result, or a way to a thing that nothing
needed. All nine now make a part that a machine or a circuit takes by the dozen, and no other recipe
makes it. `check_pack.py --factory` counts the crafts of each form in the MV factory, and
`scripts/checks/forms.py` holds the recipe types of each. The bar is 10 crafts, because
section 7 calls a craft that a factory needs once or twice a toll. `check_pack.py` fails when one
of the forms in `forms.py` stops losing a player a quest item or falls under the bar, and when a form that gated
before (`scripts/checks/old_forms.py`) stops gating.

| Tier | Form | Part | Where it goes | Hand route | Automation |
|------|------|------|---------------|------------|------------|
| MV | Hammer | `odd:glass_wool`, 4 from a block of glass | 2 in every printed phenolic board | Break a block of glass with a hammer | A Create deployer that holds a hammer |
| MV | Crook | `odd:plant_fibre`, 1 from every second jungle leaf | 2 in every MV pump, which only an assembler makes (section 7.6) | Break jungle leaves with a crook | A deployer that holds a crook, and a replanting deployer |
| MV | Crucible | `odd:molten_resin`, 250 mB from a sticky resin | 250 mB in every pair of bare phenolic boards | A fired crucible over a heat source | A hopper from the resin line, a pipe out |
| ME | Barrel, fluid on fluid | `odd:salt_crust` from sea water under lava | 1 in every AE2 processor | Fill a barrel with sea water and pour lava on it | Barrels in a row, a hopper below |
| MV | Compost barrel | 162 dirt in two `allthecompressed:dirt_2x` | 1 in every crystal bed | Compost leaves, saplings and flowers | A hopper under a sapling farm, or a turtle |
| MV | Falling anvil | `odd:carbon_sheet`, 8 from a coal block | 4 in every craft of MV casings (3 casings) | Drop an anvil on a coal block | A piston or a deployer that lifts the anvil again |
| LV → MV | Packer | `odd:packed_core_lid`, from clad steel, a fluid tank or a redstone block | 6 in every MV core | Compact the core material in an LV packer | Feed its input bus from a chest or belt and route its output bus to a drawer |
| LV → MV | Fluid heater | `odd:core_steam`, 1000 mB from water | 1000 mB for every canned core corner | Heat water in an LV fluid heater | Pipe water in and core steam out to the canner |
| LV → MV | Canner | `odd:canned_core_corner`, from frames, firebricks, a coil block or glass with core steam | 4 in every MV core | Can core material with 1000 mB of core steam | Feed materials by chest or belt, pipe in steam and route the output bus to a drawer |


The island holds 55 dirt and 26 grass blocks that drop dirt, so `scripts/checks/world.py` counts
81 dirt as a finite supply and not as an endless one. A crystal bed takes two blocks of 81 dirt, so
it is out of reach without a barrel. Two ways around the
barrel are gone: Ex Nihilo's sifting of coarse dirt into more dirt than it takes, and GregTech's
macerator recipe that turns bio chaff into dirt. `scripts/quests/values.py` prices dirt through the
barrel, as eight leaves, so the factory counts the barrel's crafts.

The quests that teach them are gear shaped gates in the chapter of the tier that needs the part:
Glass Wool, Molten Resin, Carbon Sheet and Plant Fibre in 5. Medium Voltage, Salt Crust in 6. ME
Network and A Block of Soil in Crystals, Light and Chips. Each has a second paragraph that starts
"To automate it". The automation setups are described in the quests and were not run on a test
server, because `test-turtles.ps1` has no site for them yet.

### 7.12 AE2's charger, its crafts in water and the entropy manipulator

Three more forms of crafting gate the ME network at MV, with the same rule as section 7.11: each
makes a part that the network takes by the dozen, and no other recipe makes it. They are
`charger`, `crafts in water` and `entropy manipulator` in `scripts/checks/forms.py`, and
`scripts/checks/ae2.py` reads the entropy manipulator's recipes, which no check read before.
The recipes are in `kubejs/server_scripts/ae2_forms.js`.

| Tier | Form | Part | Where it goes | Hand route | Automation |
|------|------|------|---------------|------------|------------|
| MV | Charger | `appflux:charged_redstone`, 1 from a redstone dust | 1 in every AE2 processor, so 140 | Put a dust into a charger, powered from the network or a crank | Hoppers above and below a charger on a powered network |
| MV | Crafts in water | `ae2:fluix_crystal`, 2 from a charged certus, a redstone and a nether quartz | 4 in a drive and 4 in a controller, and fluix dust in every core of a provider or an interface | Throw the three items into water | `soak`, a turtle over a pit of water |
| MV | Entropy manipulator | `ae2:smooth_sky_stone_block`, heated from a block of sky stone | 12 in every controller | Place a block of sky stone, right click it with a charged manipulator, mine it | `heat`, a turtle with a pickaxe and a chest of manipulator and blocks |

What changed for a player:

- Processors take charged redstone in place of redstone dust. Applied Flux's own charger recipe
  from a redstone crystal stays, and the HV energy processor still takes it.
- The charged certus of section 7.7 stays with lightning at MV and the polarizer at HV, so the
  charger gates something else.
- Three recipes made fluix without the water: Create's mixer and the two reaction chamber
  recipes of Advanced AE. They are removed. The reaction chamber's recipe for charged redstone is
  removed as well. Its charged certus recipe stays, because charged certus is not part of this
  section.
- A furnace no longer smooths sky stone. The entropy manipulator heats a block of sky stone into
  smooth sky stone with a right click, which a turtle can do. A manipulator holds about 130 uses and
  a charger fills it again. The manipulator takes a fluix crystal and an engineering processor, so
  a player has used the water and the processors first.
- AE2's recipe that cools a block of grass into dirt is removed, because it made dirt without a
  compost barrel (section 7.11). The other entropy recipes stay, and `check_pack.py --factory`
  counts them with the form, which is why cobblestone heated into stone shows up under it.

The quests are gear shaped gates in 6. ME Network: Fluix Crystals, Charged Redstone and Smooth
Sky Stone. Each has a second paragraph that starts "To automate it". The world group of
`scripts/test-turtles.ps1` runs all three setups with no player online: a charger between two
hoppers, `soak` and `heat`.

## 8. Ores, unification and compression

Every metal exists once. Vanilla keeps iron, copper and gold, and GregTech owns
all the others.

- Almost Unified converts recipes to the preferred item (section 1.1).
- `kubejs/server_scripts/materials.js` removes the recipes for Ex Nihilo's own
  ingots and nuggets, and hides these items and its raw ores with the
  `c:hidden_from_recipe_viewers` tag, which JEI and EMI both follow.
- The same script hides the metals, sheets and rods of Create, Crafts & Additions
  and Blood Magic that Almost Unified turns into GregTech's. Create's sturdy sheet
  is GregTech's obsidian plate.
- Four Ex Nihilo pieces craft into one raw ore, which then gives GregTech's
  usual byproducts. Zinc pieces make raw sphalerite and uranium pieces make raw
  uraninite, because GregTech has no raw ore of those metals.
- Aluminium pieces make raw aluminium and not raw bauxite. Splitting bauxite
  needs an MV electrolyzer, and MV machines need aluminium. Bauxite is a sieve
  drop of its own, as a source of gallium.
- AllTheCompressed covers gravel and sand. The pack adds `odd:compressed_dust`
  and compressed versions of crushed andesite, diorite, granite, netherrack and
  end stone. Only the first level exists, because no recipe uses a higher one.
- A compressed block takes nine blocks, needs at least an iron mesh and gives
  eight times the drops in one sift. Ex Nihilo ignores the item count of a sieve
  result, so the script writes several rolls for each drop instead.
- The GregTech sifter runs the same tables at LV, from the same data. The mesh is
  an input that is not used up, so a sifter needs a better mesh for better
  drops, just as a sieve does. A startup script gives the sifter two inputs and
  nine outputs, so a block can have at most nine drops.

## 9. Compact Machines

Compact Machines is the capstone of MV and of milestone 1. No later recipe needs a room,
because of the limits on size and loading.

- The `odd:pocket_anchor` takes one thing from every odd system: the four machine cores,
  developed wafers, doped junctions, heart valves, charged certus, an MV emitter and MV
  sensors. The 5x5 table makes four of them at once. It must not take the MV field
  generator, whose superconductor needs an HV blast furnace.
- A wall takes one GregTech facade cover (any block's) in the middle of 8 polished
  deepslate and makes 8 walls, so a room asks for 4 covers.
- A room is 26 walls and one block in a miniaturization field, with an anchor as the
  catalyst. Copper, iron, gold, aluminium, diamond and netherite blocks set the size.
- **Loading is solved.** No room is larger than its chunk, and a turtle with a chunk
  controller keeps the chunk of its room loaded. On the test server a turtle dipped cables in
  a large room with no player online. The pack needs no ChickenChunks. The machine block
  outside needs a loaded chunk as well.
- A large room is 9 blocks wide and high inside. This is exactly the space that a small
  field with its four projectors takes.
- Items, fluids and energy use the built-in tunnels. The energy tunnel carries FE, which
  GregTech machines do not take, so a room with GregTech machines gets steam and a turbine.
- Redstone has no tunnel, so signals cross through AE2: a level emitter inside the room,
  connected over an AE2 Quantum Network Bridge.
- The dimension has a fixed time of midnight and no weather. Wafers need lamps there, and
  lightning crafts do not work.
- The quests warn about the redstone, the loading and the bug near the ceiling. The mod
  deletes every item outside of a room.

## 10. Storage before AE2

Players need better storage than chests at ULV and LV, before AE2 arrives at
MV. Three things cover it:

- **Functional Storage 1.2.14** provides drawers. Its compacting drawers suit
  the many dusts, nuggets and blocks a sieving start produces, and its storage
  controller links nearby drawers into one inventory.
- **Tom's Simple Storage 1.7.1** provides terminals. Its inventory connector
  joins chests, vaults and drawers into one network, and its storage and
  crafting terminals let players search and craft from all of them at once.
- **Create's item vault** is the big chest that a terminal sits on. A vault
  is a multiblock up to 3 by 3 across and 9 long, with 20 slots per block, so
  the largest vault holds 1620 stacks in one inventory. It replaces Colossal
  Chests, which players report causes lag and world corruption. The item silo
  from Create Connected is an upright vault with the same price.

Sophisticated Storage was tried and removed, because it overlaps with
Functional Storage and has no large multiblock chest.

The storage tiers follow GregTech's tiers:

- **ULV:** wooden drawers and Tom's storage terminal with the inventory
  connector.
- **Steam:** item vaults, made with bronze plates, and the first three drawer
  upgrades. They keep the mod's names, but the copper upgrade uses bronze, the
  gold upgrade uses wrought iron and the diamond upgrade uses steel.
- **LV:** Tom's crafting terminal, Tom's wireless terminal and the drawer
  controllers need LV circuits.
- **MV:** the netherite drawer upgrade and Tom's advanced wireless terminal need
  aluminium and MV circuits. The mods ask for a smithing template there, which
  no void world contains.
- **MV:** AE2 takes over as the main network, because neither mod can
  autocraft. AE2 storage buses read drawers and vaults, so players keep their
  storage and attach it to the network.

## 11. Shop and coins

The shop uses real minted coins, so players can earn coins from quests or
make them. Lithic Coins, which has the tiered and hard-to-craft coins the owner
liked, requires TerraFirmaCraft and Firmalife, so the pack builds the same idea
on Lightman's Currency instead.

**Coins.** Lightman's Currency lets a pack replace its coin list in
`config/lightmanscurrency/MasterCoinList.json`. The pack defines one coin per
GregTech tier, each made of that tier's signature material: bronze at steam,
steel at LV, aluminium at MV, stainless steel at HV, titanium at EV,
tungstensteel at IV, and so on up the tiers. Lightman's own coin mint is
turned off with its `canMint` setting. Instead, each coin is pressed in a
GregTech forming press of its own voltage tier with an `odd:coin_mold`, so
making a coin takes that tier's power and material processing. The bronze coin is
the exception: steam has no forming press, so an LV press makes it at ULV power, and
steam players earn their coins from quests. The coin chain
also sets the exchange rate between tiers, which the pack starts at 10 coins
of one tier to 1 of the next. Lightman's wallets and ATM give change between
tiers.

**Shop quests.** Each shop item is a repeatable FTB Quests quest that takes
coins and gives the item. Each buy quest depends on the quest where the
player first makes that item, so the shop never sells something the player
has not made. The shop chapters are linear, because in FTB Quests' default flexible
mode a player can pay for a quest that is still locked. The rewards are plain items
and not commands, so buying needs no operator rights, and a team gets each one once.

What an unusual craft makes is not for sale, such as hulls, mechanisms, runes, slates,
manasteel, livingrock and Lychee's diamonds. Their materials are cheap, so buying them
would be easier than automating them, against rule 2 in section 3. An item that only
contains one of them, such as a circuit, can be for sale.

Each page sells every raw material and crafting part that a quest asks for, such as sticky
resin, MV emitters and MV sensors, unless a reason keeps it out: coins, because buying coins
with coins makes money from nothing, hot ingots, which cool into the plain ingot that the shop
sells, what the electronics chapter makes from wafers and junctions, the unusual crafts
above, and the field generators of HV and above, because each takes a field core, and buying one
would skip the field. GregTech machines and multiblock parts are no goods either, because each holds a hull,
which a factory must make by the dozen (section 3, rule 2). `scripts/quests/goods.py` says what
counts as a raw material or a part and lists the reasons, and the generator fails for a quest
whose good no page sells and no reason keeps out. Tools, storage and other handy blocks, such as
Create's mixer and basin, stay a hand-picked list that does not grow. An item sold earlier stays on
its page, and a new item goes to the page of the earliest tier at which the player can make it.

**Balance.** Because coins can be crafted, a coin's value is the material cost
of minting it, and every price follows from that:

1. A value table gives each shop item and each coin a cost in raw materials.
2. An item's price is its value times a markup, starting at 1.5. The markup
   means that buying an item always costs more than making it, so the shop
   turns a surplus of one material into a bottleneck material at a loss, but
   it never replaces production.
3. The markup also prevents loops. Because the shop only sells and never buys,
   a player cannot buy a coin metal and mint it back into more coins than they
   paid.
4. Quest rewards pay coins worth a set share of the quest's own material cost,
   starting at 25 percent, so quests give a head start without paying for
   the next tier. The smallest reward is one bronze coin.
5. An ATM changes every coin into the others, so money is worth what the cheapest
   coin costs to mint. The stainless steel coin takes 14 stainless steel plates in an HV
   forming press, which is what ten aluminium coins cost. The generator fails when minting another tier's coin costs
   over 15 percent more than that.
6. Lightman's own coin mint, chocolate coins, coin loot, villager trades and starting
   coins are all off, so quests and presses are the only sources of coins.
7. A tier's price never changes when a later tier adds recipes. An item that a player can make
   up to MV keeps its MV cost, and only an item that needs HV power takes its cost from the
   HV recipes. The shops and quests before HV pay no coin above aluminium, because a player
   holds no stainless steel coin yet.

**The generator.** `scripts/quests/values.py` holds the value of each raw material, and
`scripts/checks/costs.py` works out every other cost from the exported recipes, with
power, mana and blood included. A drop that comes by chance counts for its average
amount. `scripts/quests/shop.py` lists what each tier sells. One run of
`gen_quests.py` turns these into the shop chapters and the coin rewards, and it fails
when an item has no cost or when no quest asks for it.

Result: Lightman's Currency 2.3.0.6 accepts the custom coin list on a server boot, so
the fallback of plain KubeJS coins is not needed. The wallet and ATM screens need a
client test.

GregTech's arc furnace made 16 steel out of a maintenance hatch that takes 8, which would
have been free money. `materials.js` fixes this for the hatch and for minecarts.

## 12. Mods to add, by phase

The versions are the latest 1.20.1 Forge files on CurseForge as of 2026-12-22.

| Phase | Mod | Version | Note |
|-------|-----|---------|------|
| done | Functional Storage | 1.2.14 | Drawers, with Titanium 3.8.37 |
| done | Tom's Simple Storage | 1.7.1 | Terminals |
| done | Almost Unified | 0.11.0 (beta) | GregTech first |
| done | AllTheCompressed | 3.0.2 | Vanilla blocks only |
| done | Lychee | 5.2.1 | With LycheeJS 0.2.1 |
| done | Tree Tap | 0.5.0 | Latex buckets (section 6) |
| done | Create | 6.0.8 | With KubeJS Create 2001.3.0-build.8. It needs CC: Tweaked 1.115.1 |
| done | Create Crafts & Additions | 1.3.3 | Electric motor only, alternator removed |
| done | Create Connected, Slice & Dice | 1.2.4, 3.6.0 | Create 6 addons, with Kotlin for Forge 4.13.0 |
| done | Extended Crafting | 6.0.10 | Last build tagged Forge, with Cucumber 7.0.16 |
| done | Botania | 1.20.1-456 | With Patchouli 85 and Curios 5.14.1 |
| done | Blood Magic | 3.3.8-50 | With KubeJS Addon - Blood Magic 1.0.3 |
| done | AE2 | 15.4.12 | Official, not UELM |
| done | ExtendedAE | 1.4.22 | |
| done | MEGA Cells | 2.4.6 | |
| done | AE2 Things | 1.2.1 | From 2023, boots with AE2 15.4.12 |
| done | Applied Flux | 1.4.1 | |
| done | Advanced AE | 1.3.6 | |
| done | AE2 Wireless Terminals | 15.3.3 | |
| done | AE2 Import Export Card | 1.3.0 | |
| done | ME Requester | 1.2.1 | |
| done | AE Infinity Booster | 2.1.2 | |
| done | Applied Botanics | 1.5.2 | |
| done | BloodMagic AE2 Addition | 1.0.4 | |
| done | Applied Extended Crafting | 1.2.0 | |
| done | AE2 Crafting Time | 1.4.1 | Bottleneck tool |
| done | AE2: Crafting Tree | 1.1.1 | Bottleneck tool |
| done | AE2 Network Analyser | 1.0.6 | Bottleneck tool, old but used by Star Technology |
| done | AE2 Crafting Optimizer | 3.0.3 | Bottleneck tool |
| done | AE2: EMI Quick Fill, EMI Patternizer | 1.0.1 each | Help with encoding patterns. EMI Patternizer is client only, because it crashes a server |
| done | Lightman's Currency | 2.3.0.6 | Coins and wallets (section 11) |
| done | LDLib | 1.0.52.a | Replaces the 1.0.40.b inside GregTech, which loads an EMI class too early and crashes every client with EMI 1.1.24 |
| done | Kiwi | 11.10.3 | Lychee's crafts that tick at random need it |
| done | Compact Machines | 6.0.3 | Section 9 |
| done | Rechiseled, Rechiseled: Create | 1.3.0, 1.1.1 | The chisel and the mechanical chisel (section 7.9). They need SuperMartijn642's Core Lib 1.1.29, Config Lib 1.1.8.1 and Fusion 1.3.18.1 |

CC: Tweaked comes from Modrinth, because CurseForge has no 1.20.1 file newer than
1.113.1, and that version crashes with Create 6. KubeJS Botania 1.4.0 is not in
the pack, because it fails to read Botania's brew recipes. Scripts write Botania
recipes as plain JSON instead.

## 13. Build order

A phase is done when the dedicated-server test passes, FTB Quests loads with no
missing items, and the client launches through the Prism dev instance. Each
phase is committed and pushed once those checks pass.

### Phase 1: one material system

1. Add Almost Unified and set it up as in section 8. This is done when the
   recipe viewer shows one tin, one lead and one aluminium, and every Ex Nihilo
   piece crafts into GregTech raw ore.
2. Add AllTheCompressed, the KubeJS compressed blocks and the compressed sieve
   tables. This is done when compressed gravel sieves to multiplied drops.
3. Add the LV sifter recipes that mirror the sieve tables.
4. Rewrite the storage mods' recipes to the tiers in section 10.

### Phase 2: the first unusual gates, which finishes milestone 1

1. Build the latex chain from section 6. This is done, except for the client
   test.
2. Add Lychee, Create, Extended Crafting, Botania and Blood Magic, and apply the
   Create power rules from section 7.4. This is done, and so is the bronze item
   vault recipe.
3. Write the steam, LV and MV gates from section 7, with their quests. This is done,
   except for the client test. The recipes of the 5x5 table wait for AE2 in phase 3.
4. Write the turtle programs and a test that runs them without anyone watching. This is
   done, and `scripts\test-turtles.ps1` runs the test.

### Phase 3: AE2 at MV

1. Add AE2 and the phase 3 mods from section 12, then boot the server. This is done.
2. Adapt Star Technology's AE2 tiering scripts for MV and HV, with MIT
   attribution. This is done for every tier, together with the quests.
3. Check the bottleneck tools on a real stall: with one machine unpowered, AE2
   Crafting Time should name the blocked input. This needs a client, so it is still open.

### Phase 4: shop, quests and the milestone 1 release

1. Add Lightman's Currency, the GregTech coin chain, the coin mold
   recipes and the shop quest generator (section 11). This is done.
2. Replace the last "(coming)" quests, for AE2 and the shop, and add coin rewards.
   This is done.
3. Export the CurseForge zip, import it into the CurseForge app, and play the
   first hour on a fresh world. Then release milestone 1 as an alpha. The export works,
   but the import and the playtest are still open.

### Phase 4b: depth from Steam to MV

The first version of the gates was too thin: miniaturization had one recipe, and most odd
crafts made a single item once. This phase put them into the supply chains.

1. Spike every mechanic on a live server first. This is done.
2. Write the crafts of sections 7.1 to 7.6 and prove with `--factory` that a factory needs
   them in bulk. This is done.
3. Rebuild the quest book. Gates are gears, alternative routes are diamonds that join in an
   any-one-of quest, and automation challenges are hexagons. Each challenge names the problem, at
   least two designs and how each one fails. Every quest opens after the quests whose items it cannot
   be done without, in any chapter, and `check_pack.py` refuses a quest that does not. This is done.
4. Test every turtle program and every craft in the world without a player. This is done, in the
   three groups of `scripts\test-turtles.ps1`.
5. Give the big mods their own chapters, in the group "Mod Guides" right after the main line.
   Botania, Blood Magic and AE2 had one. Create, the turtles of CC: Tweaked, and the storage mods
   with Extended Crafting's tables (`guide_create`, `guide_turtles` and `guide_storage` in
   `scripts/quests/chapters/`) now have one each. A guide teaches the parts of its mod that a
   factory here uses and that no other chapter asks for, so it never asks for an item that a main
   line quest asks for, and the quests that exist today keep their chapter and key. This is done.

### Phase 5 onward: one milestone per tier

Done for HV so far: the chapter `7. High Voltage` follows "Milestone 1 Complete", with stainless steel, the HV
hull, motor, polarizer, forming press and assembler, and the stainless steel coin. The AE2
chapter goes on with the 16k cell and the extended pattern provider, and the shop chapter
"Shop: High Voltage" sells for stainless steel coins. This is the first slice of the tier.
Create's HV parts are in: the HV mechanism, tempered rivets and the HV casing each have a quest
and a recipe. The ore factory is in too: it is the source of titanium, tungsten and certus quartz in bulk, and its
quest asks for raw ilmenite and raw scheelite. The field core is done as well: the field catalyst from combination
crafting, the field `field_core` (`field field_core` on a turtle), the core in every field generator from HV up, and
the quests for the catalyst, the core and the HV field generator. The other gate (Botania and Blood Magic in HV
parts) adds its own quests to the chapter.

Each later milestone (HV, EV, IV, LuV to ZPM, UV) follows the same pattern:

1. Fill in that tier's row in section 5 and build its resource source.
2. Add that tier's gates from section 7 and their automation quests.
3. Add that tier's AE2 stage.
4. Add that tier's Create mechanism, machine casing and, from HV on, its
   superheated mixing recipe.
5. Playtest the tier on a dedicated server before release.

## 14. Risks

- **Medium:** Create's stress capacities need tuning so that early water wheels
  are worth building but cannot carry a factory past LV. The first playtest
  settles this.
- **Low:** a server boot accepts the custom coin chain, but only a client can show
  that wallets and the ATM exchange the coins.
- **Medium:** shop prices and coin rewards need tuning against real crafting
  costs. The value table and the generator script make each retune one run.
- **Low:** Blood Magic slates in every circuit board may be too grindy at MV. Section
  7.6 has the cost per circuit, and the first playtest confirms it.
- **Low:** the test server places the turtles, the proxy and the projectors with
  commands. A client test must confirm that a player can build each site from its quest.
- **Medium:** nobody has played the new Steam to MV chain from start to end. The times of the
  kiln and the crystal farm depend on random ticks, and only a playtest shows whether
  they feel slow or tedious. The number of beds, campfires and seeds is easy to change.
- **Low:** the Create designs in the quests (drills on a gantry, a pump with an open pipe, a lit
  stream) follow how the mods work, but only the turtle designs ran in a test.
- **Medium:** CurseForge may object to the CC: Tweaked jar from Modrinth, which the
  export bundles with the pack. The first upload settles this.
- **Medium:** Extended Crafting 6.0.10 is the last Forge-tagged build, because
  6.0.11 is tagged NeoForge only, so the pack stays on 6.0.10.
- **Medium:** GregTech 7.5.3 is tagged beta on CurseForge, so every GregTech
  upgrade gets a full server boot before it is merged.
- **Low:** Star Technology's custom GregTech machines are KubeJS machines and
  should work on upstream GregTech, but each one gets a boot test when it is
  adapted.
