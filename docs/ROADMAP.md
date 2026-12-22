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
twenty metals and gems. GregTech already has almost all of them as its own
materials, so adding AllTheOres creates duplicates that then have to be
unified away. Its main feature, ore generation, does nothing in a void world.
Its last 1.20.1 build is from May 2024, and it spells aluminium as "aluminum",
which breaks naive tag matching against GregTech's `gtceu:aluminium_ingot`.

What ATM really gets from AllTheOres is one consistent set of metals that every
mod agrees on. This pack gets that from **Almost Unified with `gtceu` as the
preferred mod**. Almost Unified 0.11.0 has a 1.20.1 build and ships a GregTech
recipe unifier. It also fixes the open problem from the first milestone, where
Ex Nihilo makes its own tin, lead and aluminum ingots. ATM9's
`config/almostunified/unify.json` shows how to map the "aluminum" tags onto
"aluminium" with `tagOwnerships`, and this pack copies that approach with
`gtceu` first in `modPriorities`.

**AllTheCompressed is a good fit**, with one limit. It adds 1x to 9x compressed
versions of cobblestone, gravel, sand, dirt, netherrack, end stone and other
vanilla blocks, which suits a sieving start. It has no config or KubeJS hook
for new blocks, so compressed Ex Nihilo dust and crushed blocks must be
registered with a KubeJS startup script.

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

Section 6 lays out a design that builds the chain from KubeJS blocks, and it
recommends building a prototype first.

### 1.3 The Create chemistry addon most people mean does not run on Create 6

Destroy, the best-known Create chemistry addon, says on its CurseForge page
that it is not compatible with Create 6. The working alternative on 1.20.1 is
Chemica (beta), which requires Create: The Factory Must Grow (TFMG). TFMG
brings its own steel and oil processing, which competes with GregTech's.
Section 10 lists this as the one open decision.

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
  TerraFirmaGreg.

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
   phase ends with a dedicated-server boot.
6. Each tier needs a named source for every material it consumes. Section 5
   holds that list, and a tier is not done until its row is filled in.

## 4. Tier ladder

The table shows what each GregTech tier adds. Section 7 explains the unusual
crafting column, and section 5 explains the resource column.

| Tier | Milestone | New resource source | Unusual crafting gates | AE2 stage |
|------|-----------|---------------------|------------------------|-----------|
| Steam (ULV) | M1 | Ex Nihilo sieving, latex taps | Create precision mechanism for turtles | none |
| LV | M1 | GregTech sifter on sieve tables | Lychee in-world crafts | none |
| MV | M1 | Compressed sieving, fluid drilling (spike) | Miniaturized frames in every MV hull, Botania elemental runes, Blood Magic slates in circuit boards, Advanced 5x5 table | First network, 1k and 4k cells, pattern providers on GT input buses |
| HV | M2 | Ore factory multiblock (Star Technology style) | Field cores for field generators, Compact Machines, combination crafting | 16k cells, ExtendedAE basics |
| EV | M3 | Void miner tier 1 | 5x5x5 miniaturization, Terrasteel, imbued slates, Elite 7x7 table | 64k cells, GregTech ME buses and hatches |
| IV | M4 | Void miner tier 2 | Demonic slates, Ender Crafter, Botania elven trade | 256k cells, Advanced AE |
| LuV and ZPM | M5 | Void miner tier 3, rare fluid drilling | 7x7x7 miniaturization, Ultimate 9x9 table, Gaia items, ethereal slates | MEGA cells, GregTech pattern buffer |
| UV and up | M6 | Endgame recipes only | Flux Crafter, singularities | Creative-adjacent cells |

## 5. Where materials come from

A void world has no ores, and GregTech's large miner needs ores in the world,
so the pack has to provide a source for every material. The table names the
source for each tier's key materials. Rows marked "spike" need a prototype.

| Tier | Key materials | Source |
|------|---------------|--------|
| Steam | Iron, copper, tin, gold, lead, nickel, zinc, silver, coal, redstone | Ex Nihilo sieve drops, unified to GregTech raw ore |
| Steam | Rubber | Latex taps on jungle trees (section 6) |
| LV | Aluminium, sulfur, saltpeter, gems (ruby, sapphire, apatite, lapis) | Custom sieve tables by mesh tier, run in the GregTech LV sifter for bulk |
| MV | Silicon, chrome (from ruby), platinum, oil | Silicon from sand chemistry, platinum from sieving with a diamond mesh, oil from the fluid drilling rig (spike) |
| HV | Titanium (rutile, ilmenite), tungsten precursors, certus quartz | An ore factory multiblock that turns compressed crushed stone into GregTech ores, adapted from Star Technology |
| EV | Tungsten, iridium, osmium, platinum group | Void miner tier 1 (a KubeJS GregTech multiblock) and platinum group sludge chemistry |
| IV | Naquadah, europium, rare earths | Void miner tier 2 |
| LuV and up | Trinium, neutronium precursors, rare fluids | Void miner tier 3 and fluid drilling in other dimensions |

Two resource questions are still open:

- **Fluid drilling (needs a spike, Medium risk).** GregTech stores fluid veins
  per chunk, so they probably exist in a void world. Nobody has confirmed that
  the rig works without real bedrock under it. If it does not, oil will come
  from a KubeJS recipe instead.
- **Nether and End access (Medium risk).** Skyblock Builder can generate void
  Nether and End dimensions. Netherrack and end stone come from Ex Nihilo
  barrel recipes, and blazes and endermen come from Ex Nihilo dolls. The plan
  assumes those dimensions stay void, and how players first reach the End is
  not designed yet.

## 6. Latex and rubber

The goal is that a player taps a jungle tree, latex drips into a basin, the
latex sets into a block, and the block is processed into rubber. This replaces
GregTech's rubber trees as the early rubber source.

The recommended design uses two KubeJS blocks with random ticks, and it needs
a spike:

1. A **tree tap** block attaches to the side of a jungle log. On each random
   tick it checks that the log belongs to a natural tree, which in practice
   means jungle leaves within a few blocks above. If so, it adds latex to the
   block below it.
2. A **latex basin** block sits under the tap, and its block state counts from
   empty to full. When it is full, further random ticks set the latex, and the
   basin then holds a **latex block** that a player or turtle collects by using
   the basin.
3. The latex block is processed into GregTech raw rubber
   (`gtceu:raw_rubber_dust`). A furnace gives a low yield by hand, and the
   steam or LV extractor gives a higher one. From HV on, GregTech's
   styrene-butadiene chemistry takes over as the bulk source.

If the spike fails, there are two fallback designs:

- A Lychee `dripstone_dripping` recipe, where a pointed dripstone hanging under
  a jungle log drips into the basin. This needs no random-tick code, but it
  cannot tell a natural tree from a placed log.
- An Ex Nihilo route, where latex in a barrel turns into a "coagulated latex"
  fluid through a timed `transition` recipe, and a `precipitate` recipe with a
  pinch of dust makes the block. This uses an existing mod, but the player has
  to add an item, so the barrel does not set on its own.

Players get jungle saplings by sieving dirt with the string mesh. The pack
gives no source for GregTech rubber saplings, so latex stays the only early
route to rubber.

The prototype should show four things: a tap on a natural jungle tree fills a
basin within a few minutes per block, a tap on a placed log never fills a
basin, taps and basins work on a dedicated server, and a turtle can collect
the latex block.

## 7. What each unusual system is for

Each system below lists its gates by tier, the item it makes and how players
automate it. Item IDs that start with `odd:` are new KubeJS items. Every other
ID was checked against the pack's item export.

### 7.1 Compact Crafting (miniaturization fields)

- **MV:** an `odd:miniaturized_frame` goes into every MV machine hull
  (`gtceu:mv_machine_hull`). Its recipe is a 3x3x3 field of steel frame boxes
  around a redstone core, plus a catalyst. Players build the first few by
  hand, and then one turtle places the pattern and throws the catalyst, which
  is the automation the quest teaches.
- **HV:** Compact Machines blocks are crafted in a field (section 9). An
  `odd:field_core` goes into every field generator from HV up
  (`gtceu:hv_field_generator` and higher), because a field generator should
  come from a field.
- **EV:** recipes grow to 5x5x5 with several layers, so the turtle program has
  to place layers in order.
- **LuV and up:** 7x7x7 recipes make quantum parts, such as an ingredient of
  `gtceu:quantum_eye`.

Players automate fields with turtles that carry an Advanced Peripherals chunk
controller. The Match Field Proxy gives a redstone signal when the pattern is
complete, so a turtle can check it before throwing the catalyst. The output
drops as an item, and a hopper or the turtle picks it up.

### 7.2 Extended Crafting

- **MV:** the Advanced 5x5 table makes the AE2 ME Controller and ME Drive.
- **HV:** combination crafting on the pedestal altar fuses Botania and Blood
  Magic materials into hybrid items, starting with the field core's catalyst.
- **EV:** the Elite 7x7 table makes the GregTech assembly line controller
  (`gtceu:assembly_line`) and the cleanroom (`gtceu:cleanroom`).
- **IV:** the Ender Crafter makes timed recipes for AE2 storage components.
- **LuV:** the Ultimate 9x9 table makes fusion reactor controllers
  (`gtceu:luv_fusion_reactor`).
- **UV:** the Flux Crafter and singularities make endgame items.

Players automate tables with an Auto Table, which pulls from a chest directly
above it, or with Applied Extended Crafting 1.2.0, which adds an AE2
assembler for every table tier driven by processing patterns.

### 7.3 Lychee in-world crafting

- **Steam:** a falling anvil crushes compressed gravel into crushed ore bits,
  as a small early bonus.
- **LV:** coal blocks caught in a TNT blast become industrial diamonds. This is
  the slow early route to the diamond mesh, until GregTech's implosion
  compressor takes over.
- **MV:** certus quartz on a lightning rod in a storm becomes charged certus
  for AE2, until GregTech's polarizer takes over at HV.
- **Later tiers:** dripstone dripping and item-inside-fluid recipes make
  special fluids and catalysts, chosen per tier.

Players automate these with dispensers, droppers and turtles, which drop items
and place TNT. Lightning needs a lightning rod and thunder, or a Channeling
trident.

### 7.4 Create

- **Steam:** the precision mechanism, made by sequenced assembly, is required
  for CC: Tweaked turtles and for the LV robot arm (`gtceu:lv_robot_arm`).
  This ties Create to the turtle theme from the start.
- **LV and MV:** Create's mechanical press and mixer give a kinetic route to
  early plates and alloys, next to the steam route.
- **HV and up:** this depends on decision D1 in section 10.

Create is automation by nature, so sequenced assembly runs on belt loops with
deployers.

### 7.5 Botania

- **MV:** the four elemental runes from the runic altar go into MV emitters and
  sensors (`gtceu:mv_emitter`, `gtceu:mv_sensor`).
- **HV:** the seasonal runes go into HV emitters and sensors, and manasteel
  makes the field core's casing.
- **EV:** Terrasteel from the Terrestrial Agglomeration Plate goes into EV
  emitters and sensors.
- **IV:** elven trade through the Alfheim portal makes elementium parts.
- **LuV:** Gaia spirits from the Gaia Guardian fight go into LuV field
  generators.

The runic altar cannot take hopper or pipe input. To automate it, something
drops the inputs onto the altar, a dispenser holding a Wand of the Forest
starts the craft, and a Hopperhock collects the rune. A turtle can do all
three steps, which matches the turtle theme. Applied Botanics stores mana in
AE2.

### 7.6 Blood Magic

Blood Magic slates go into GregTech printed circuit boards, one slate grade per
board tier, so every circuit costs blood:

- **MV:** blank slates go into phenolic boards
  (`gtceu:phenolic_printed_circuit_board`).
- **HV:** reinforced slates go into plastic boards
  (`gtceu:plastic_printed_circuit_board`).
- **EV:** imbued slates go into epoxy boards
  (`gtceu:epoxy_printed_circuit_board`).
- **IV:** demonic slates go into fiber-reinforced boards.
- **LuV:** ethereal slates go into multilayer fiber-reinforced boards.

The blood altar takes items and fluids through pipes and hoppers, so it
automates easily. Life essence comes from a Well of Suffering next to a mob
farm, and the BloodMagic AE2 Addition mod connects the altar to AE2.

Slates in every board from MV on may be too much early (Medium risk). The
first playtest should check how much blood MV circuits need, and if it is too
much, MV can start with a smaller cost.

### 7.7 AE2

AE2 tiering follows Star Technology's model of one cell size per voltage tier.
Star Technology built that model on the UELM fork, so its scripts need
adapting rather than copying.

- **MV:** the first network. The ME Controller and Drive come from the 5x5
  table, and processors are made in the GregTech forming press and assembler
  instead of the inscriber. 1k and 4k cells are available. Autocrafting works
  by putting pattern providers next to GregTech machines' ordinary input buses.
- **HV:** 16k cells and ExtendedAE basics, such as the extended pattern
  provider.
- **EV:** 64k cells and GregTech's own ME input and output buses and hatches,
  which are EV parts in GregTech 7.5.3.
- **IV:** 256k cells and Advanced AE's quantum computer.
- **LuV and up:** MEGA cells and GregTech's ME pattern buffer, which is a LuV
  part.

From MV on, the pack includes four tools for finding autocrafting
bottlenecks: AE2 Crafting Time (stall alerts, blocked inputs and time
estimates), AE2: Crafting Tree, AE2 Network Analyser and AE2 Crafting
Optimizer.

This changes the first milestone's requirements. They said GregTech's ME
hatches must be usable at MV, but that cannot hold, because the hatches are EV
parts. The new requirement is that MV autocrafting works through pattern
providers on GregTech input buses, and that ME hatches arrive at EV.

## 8. Ores, unification and compression

1. Add Almost Unified with `gtceu` first in `modPriorities`, and map the
   "aluminum" tags to "aluminium" with `tagOwnerships`, following ATM9.
2. Remove Ex Nihilo's own ingots and nuggets from recipes and from the recipe
   viewer.
3. Rewrite Ex Nihilo's piece recipes so four pieces craft into GregTech raw
   ore, which then gives GregTech's usual processing byproducts.
4. Add AllTheCompressed for vanilla blocks, and register compressed dust and
   compressed crushed blocks in KubeJS.
5. Add sieve recipes for compressed gravel and sand that give about eight times
   the drops. Gate them behind the iron mesh, so compression pays off from MV.
6. Add GregTech sifter recipes that mirror the sieve tables, so the LV sifter
   becomes the bulk sieving machine.

## 9. Compact Machines

Compact Machines is an optional HV convenience for building compact factories.
It is not a required gate, because of its room-size and loading limits.

- Compact Machines blocks are crafted in a miniaturization field, which ties
  them to section 7.1.
- Items, fluids and energy use the built-in tunnels.
- Redstone has no tunnel, so signals cross between a room and the world
  through AE2: a level emitter inside the room, connected over an AE2 Quantum
  Network Bridge.
- Rooms need chunk loading. The first test is whether FTB Chunks can force-load
  chunks in the Compact Machines dimension, which needs a spike. If it cannot,
  the pack adds ChickenChunks, and players put a loader inside each room.
- The Compact Machines quest warns players not to drop or break items near a
  room's ceiling, because of the open bug.

## 10. Open decisions

**D1 is which Create chemistry addon to use.** There are three options:

- **Create 6 with no chemistry addon (recommended).** GregTech already has a
  full chemistry line, and every other Create addon in this plan needs Create
  6. This keeps Create in its role as the kinetic and assembly system, and a
  chemistry addon can join later if Chemica leaves beta.
- **Create 6 with Chemica and TFMG.** This puts chemistry and oil inside
  Create, but Chemica is beta, and TFMG adds its own steel and oil processing
  that competes with GregTech's.
- **Create 0.5.1 with Destroy.** Destroy's chemistry is the most complete, but
  it pins an old Create, so the current versions of Crafts & Additions,
  Enchantment Industry, New Age and Numismatics are lost.

**D2 is how the shop works.** The recommendation is Star Technology's design:
a KubeJS coin item, coins as quest rewards, and repeatable quests that take
coins and give items. It needs no extra mod and works on servers. Command
rewards must set `elevate_perms: true`, or non-operators cannot buy them on a
server. Create Numismatics can join later for player-run shops. The shop sells
catch-up materials and quality-of-life items, and never a way past a gate.

## 11. Mods to add, by phase

The versions are the latest 1.20.1 Forge files on CurseForge as of 2026-12-22.

| Phase | Mod | Version | Note |
|-------|-----|---------|------|
| 1 | Almost Unified | 0.11.0 (beta) | GregTech first |
| 1 | AllTheCompressed | 3.0.2 | Vanilla blocks only |
| 2 | Lychee | 5.2.1 | |
| 2 | Create | 6.0.8 | |
| 2 | Extended Crafting | 6.0.10 | Last build tagged Forge |
| 2 | Botania | 1.20.1-456 | KubeJS Botania 1.4.0 needs a boot check |
| 2 | Blood Magic | 3.3.8-50 | Plus KubeJS Addon - Blood Magic 1.0.3 |
| 3 | AE2 | 15.4.12 | Official, not UELM |
| 3 | ExtendedAE | 1.4.22 | |
| 3 | MEGA Cells | 2.4.6 | |
| 3 | AE2 Things | 1.2.1 | From 2023, needs a boot check against AE2 15.4.12 |
| 3 | Applied Flux | 1.4.1 | |
| 3 | Advanced AE | 1.3.6 | |
| 3 | AE2 Wireless Terminals | 15.3.3 | |
| 3 | AE2 Import Export Card | 1.3.0 | |
| 3 | ME Requester | 1.2.1 | |
| 3 | AE Infinity Booster | 2.1.2 | |
| 3 | Applied Botanics | 1.5.2 | |
| 3 | BloodMagic AE2 Addition | 1.0.4 | |
| 3 | Applied Extended Crafting | 1.2.0 | |
| 3 | AE2 Crafting Time | 1.4.1 | Bottleneck tool |
| 3 | AE2: Crafting Tree | 1.1.1 | Bottleneck tool |
| 3 | AE2 Network Analyser | 1.0.6 | Bottleneck tool, old but used by Star Technology |
| 3 | AE2 Crafting Optimizer | 3.0.3 | Bottleneck tool, needs a boot check |
| 3 | AE2: EMI Quick Fill, EMI Patternizer | 1.0.1 each | Help with encoding patterns |
| 4 | Create Crafts & Additions, Create Connected, Slice & Dice | latest | Create 6 addons, if D1 picks Create 6 |
| 5 | Compact Machines | 6.0.3 | Plus ChickenChunks only if the spike fails |

## 12. Build order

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

### Phase 2: the first unusual gates, which finishes milestone 1

1. Run the latex spike from section 6. If the random-tick design fails its
   checks, stop and choose a fallback before going on.
2. Add Lychee, Create, Extended Crafting, Botania and Blood Magic, then boot
   the server to confirm they load together.
3. Write the MV gates from section 7: the miniaturized frame, the precision
   mechanism for turtles, the 5x5 table recipes, the elemental runes, the blank
   slates and the Lychee crafts.
4. Write a test turtle program that runs the miniaturized frame recipe without
   anyone watching, and keep it in the repo's test folder.

### Phase 3: AE2 at MV

1. Add AE2 and the phase 3 mods from section 11, then boot the server.
2. Adapt Star Technology's AE2 tiering scripts for MV and HV, with MIT
   attribution.
3. Check the bottleneck tools on a real stall: with one machine unpowered, AE2
   Crafting Time should name the blocked input.

### Phase 4: shop, quests and the milestone 1 release

1. Add the coin item and the shop chapter (D2).
2. Replace the "(coming)" quests with real ones, and add coin rewards.
3. Export the CurseForge zip, import it into the CurseForge app, and play the
   first hour on a fresh world. Then release milestone 1 as an alpha.

### Phase 5 onward: one milestone per tier

Each later milestone (HV, EV, IV, LuV to ZPM, UV) follows the same pattern:

1. Fill in that tier's row in section 5 and build its resource source.
2. Add that tier's gates from section 7 and their automation quests.
3. Add that tier's AE2 stage.
4. At HV, add Compact Machines and, if D1 allows, the Create addons.
5. Playtest the tier on a dedicated server before release.

## 13. Risks

- **High:** the latex random-tick design may be slow, laggy or hard to limit
  to natural trees. The spike settles this before any rubber recipe changes.
- **Medium:** Blood Magic slates in every circuit board may be too grindy at
  MV. The first playtest settles this.
- **Medium:** AE2 Things 1.2.1 and KubeJS Botania 1.4.0 may not load with the
  current AE2 and Botania. The phase boots settle this, and either can be
  dropped without changing the design.
- **Medium:** Extended Crafting 6.0.10 is the last Forge-tagged build, because
  6.0.11 is tagged NeoForge only, so the pack stays on 6.0.10.
- **Medium:** GregTech 7.5.3 is tagged beta on CurseForge, so every GregTech
  upgrade gets a full server boot before it is merged.
- **Low:** Star Technology's custom GregTech machines are KubeJS machines and
  should work on upstream GregTech, but each one gets a boot test when it is
  adapted.
