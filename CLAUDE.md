# Odd Assembly

Odd Assembly is a Minecraft 1.20.1 Forge skyblock modpack built on GregTech
CEu Modern, defined with packwiz. `docs/ROADMAP.md` holds the design and the
build order, split into numbered phases. Follow it, and when a spike or a test
changes the design, update the roadmap in the same commit.

## Commands

- Add a mod with `~/go/bin/packwiz.exe curseforge add <slug>`, then run
  `packwiz refresh`. Pin a mod with `packwiz pin <name>` when a newer file
  breaks a dependency.
- Boot a headless dedicated server with
  `powershell -ExecutionPolicy Bypass -File scripts\test-server.ps1`. Add
  `-Clean` after removing a mod, so its jar does not linger. The script prints
  PASS or FAIL. It reports FAIL when it finds a crash report, a mod loading
  error or any `[ERR` line in the KubeJS server log. Don't treat a roadmap
  phase as done until the script prints PASS.
  - To run server commands, call the script with `powershell -Command "& scripts\test-server.ps1
    -Commands @('list','seed')"`. With `-File`, a list arrives as one single command.
- `powershell -ExecutionPolicy Bypass -File scripts\test-turtles.ps1 -Group <basic|fields|world>`
  proves on the test server that the turtle programs and the crafts in the world work with
  no player online. Each group takes about four minutes and needs the world of an earlier
  boot. Run the groups that a change touches. `scripts/test-turtles/sites.py` builds the
  sites, and a new field gets its test from there without more work.
- Each boot writes the final recipes, the item, block and fluid IDs, the tags and
  the GregTech machines to `.run/server/kubejs/exported/`. Boot again after a
  change to `kubejs/` or `mods/`, because the two scripts below read that export.
- `python scripts/check_pack.py` checks that every ID in `kubejs/` and the quest
  files exists and that a player can reach every item a quest asks for. It exits
  with 1 on a problem and prints the nearest missing ingredients. Run it before
  marking recipe or quest changes ready for review. A draft branch may be pushed to get a fresh export.
  - It also refuses a quest that does not come after the quests whose items it cannot be done
    without (`scripts/checks/needs.py`). The line names the quest, the item and the quest it lacks. Add
    the missing quest to the `after` of the quest. The shop chapters are left out.
  - `--why <item>` prints one chain of recipes that leads to an item.
  - `--without <item>` lists everything a player loses when that item is banned.
    Use it to prove that a gate item really gates something.
  - `--gates` lists what uses each `odd:` part and which recipes go around it.
  - `--factory` counts how much of each odd craft an MV factory takes. Run it after adding
    a craft. A craft that it needs only once or twice is a toll and not a step in a supply chain.
  - `scripts/checks/recipes.py` holds one adapter per recipe type. Create, Botania,
    Blood Magic and Lychee have a module of their own next to it, which also lists
    what players do with the mod without a recipe. Add an adapter for each type that
    the check says it has no adapter for, and a test in the matching `scripts/test_checks_*.py` module.
  - `scripts/checks/world.py` lists the starting resources and what players can do
    without a recipe, such as farming and mob drops.
  - `scripts/checks/allowlist.txt` holds accepted exceptions, each with a reason.
- `python scripts/quests/gen_quests.py .` generates the quest files from the
  chapter modules in `scripts/quests/chapters/`. `scripts/quests/quest_data.py`
  documents what a quest can hold. The generator overwrites every quest file, and
  it writes nothing and exits with 1 when it finds a problem.
  - `scripts/quests/layout.py` holds the layout rules, which the generator enforces: no icons that cover
    each other at drawn size, no line under a quest, no two shown lines that cross, and every quest after
    the quests it needs (to the right, or below it when the chapter sets `DIRECTION = "down"`). A quest
    with `hide_lines=True` hides its prerequisite lines until pointed at. Only hide when the actual
    graph proves no crossing-free, forward-only drawing exists; keep the fewest hide groups and
    visible connectivity. Record an independently verifiable obstruction for each exception.
  - `scripts/quests/shop.py` lists what the shop sells, and `scripts/quests/values.py`
    holds the value of each raw material.
  - Prices and coin rewards also come from the exported recipes and
    `MasterCoinList.json`. After a recipe or coin change, boot the server first and
    then run the generator.
- `python scripts/test_checks.py` tests these tools without a server.
- `python scripts/gen_fields.py` writes the miniaturization recipes and the turtle module
  `odd_fields.lua` from its table `FIELDS`. Never edit those files by hand.
- `python scripts/art/make_textures.py` draws the textures of the `odd:` items and blocks. It
  needs Pillow.
- `scripts\test-client.ps1` boots a real client in `.run/client` and joins a copy of the
  test world. Run it after every change to `mods/` and before every export, because a
  server boot does not show client crashes. It opens a game window for a few minutes.
  - It first waits at most 15 minutes for `-MaxMemoryMB` + 2 GB of free memory (6 GB by default). If
    that memory never frees, it prints `BUSY: only <n> GB of memory is free ...` and tested nothing,
    so run it again. A client that loads on a full machine takes up to 14 minutes, so it has a stall
    limit and no fixed one: `-StallSeconds` (default 300) fails the run with `FAIL: the client log did
    not grow for <n> s` when `.run/client/logs/latest.log` stops growing while the game lives.
    `-TimeoutSeconds` (default 1800) is only the outer ceiling.
  - `-QuestFrames <folder>` also saves nine screenshots of the FTB Quests book (Steam, MV and AE2,
    MV with the cursor over MV Assembler, which shows its hidden lines, the HV chapter and the Shop pages of
    HV, Steam, LV and MV) and copies them to the
    folder. Use it to judge a quest layout by eye, because `layout.py` only models the drawn size.
    It needs the world of a `test-server.ps1` boot. The test-only scripts `scripts/test-client/quest_*.js`
    do it all inside the game and are in `.run/client/kubejs/client_scripts` for that run only. Point the
    folder at a scratch folder, never at the checkout.
- `scripts\deploy-prism.ps1` builds the Prism Launcher playtest instance.

## Automated work

The issues in the GitHub Project "Odd Assembly" are the backlog, and Archon's `pbi-dispatch`
works through them. An idea enters through `dod-guard:add-backlog-idea` as a Backlog issue,
`refine-backlog-item` makes it a Todo PBI, `next-ticket` builds it on one branch,
`submit-draft-pr` opens the pull request, `review-pr` reviews it, and only `complete-pr`
merges. Nobody pushes to `main`.

Archon pushes after implementation. Before that push, run `python scripts/test_checks.py --offline`,
`ruff check scripts` and `packwiz refresh`. Commit on the issue branch and let Archon push.
Do not start a local game or block the build on an unpublished commit. Report
which hosted checks are pending. Once pushed, use the pull request's required
server job to verify the following before merge:

1. `test_checks.py` and `ruff check scripts`, always.
2. `test-server.ps1`, then `gen_quests.py .` and `check_pack.py`, after a change to `kubejs/`,
   `config/`, `defaultconfigs/`, `mods/` or `scripts/quests/`. Commit the quest files.
   The job boots every PR, runs export-backed tests and checks generated files.
   For stale quests or missing game checks on a published branch,
   run `gh workflow run ci.yml --ref <branch>`. Add the inputs below as needed.
   Run `pwsh -File scripts/hosted-export.ps1 -RunId <run-id>` to install the export for HEAD.
   Use dispatch, not pull request CI, for exports from the branch itself: pull request CI
   boots the prospective merge commit. The export can help fix stale quests or pack metadata
   even when CI is red. Run `packwiz refresh` after regenerating quests, then verify the new
   pushed commit. An export alone never counts as passing CI.
3. `test-turtles.ps1` for each group that the change touches, after a change to a recipe in the
   world, a field or a turtle program. `scripts/ci-games.ps1` selects groups by changed path.
   For any group it misses dispatch with `-f turtles=world`, `-f turtles=fields`
   or `-f turtles=basic`. Put its last line in the pull request.
4. `test-client.ps1` after a change to `mods/`, `kubejs/startup_scripts/` or `kubejs/assets/`.
   CI joins the server world on a virtual display. To repeat, dispatch with `-f client=true`. Require
   the client to reach `Reloaded EMI in`. A skipped game step proves nothing.

- The CI job `quality-guard` also wants each pull request to remove one old finding from the files it
  touches. Add focused tests to the matching `test_checks_*.py` module, splitting before it
  reaches 100 lines; import runnable cases from the test_checks.py entry point.
- A worktree works without setup. The scripts copy Forge and the mods from the main checkout.
- Keep local test games sequential. Leave other packs running. On `BUSY` or a paging
  failure (errno 1455), use the hosted checks above. Never ask the owner to close Minecraft.
- `index.toml`, the hash in `pack.toml` and the files in `config/ftbquests/quests/` are generated.
  On a merge conflict in them, take either side and run `packwiz refresh` and `gen_quests.py`
  (after a boot) again. Never merge them by hand.
- A recipe change must keep `docs/ROADMAP.md` true, and `--gates` and `--factory` show whether
  an odd craft still matters. Say in the pull request what they printed for the items you changed.
- Judge a recipe against what GregTech ships. Read the mod's own recipe before you remove
  it, and name in the pull request what the player loses.

## Gotchas on this machine

- Never run `packwiz-installer.jar` directly. It pops up an error dialog on
  the owner's screen and hangs. The scripts run it through the bootstrap jar.
- `scripts\deploy-prism.ps1` writes to `%APPDATA%\PrismLauncher`, so run it in
  the owner's terminal with `run_in_terminal`, not in the sandboxed shell.
- `.gitattributes` sets `* -text`, so files stay byte-exact and packwiz
  hashes match on every clone. Never convert line endings.
- Some mods block automatic downloads through the CurseForge API. Their jars
  live in `manual-mods/`, and `manual-mods/README.md` lists them. When
  `packwiz curseforge add` reports such a mod, stop and ask the owner to download the
  jar and to confirm that its license allows it in git.
- List files that only tests use in `.packwizignore` so they stay out of the
  pack. Never list pack content (`config/`, `kubejs/`, `mods/`,
  `defaultconfigs/`) there.
- GregTech puts back a recycling recipe (such as `gtceu:macerator/macerate_wheat`)
  that a KubeJS script removes, because it generates those after the scripts run.
  `check_pack.py` reports each one.

- CC: Tweaked comes from Modrinth and is pinned, because CurseForge's newest 1.20.1
  file crashes with Create 6.

- LycheeJS turns a plain string in `block_in`, `source_block` or `target_block` into an
  empty predicate, without an error. Write `{ blocks: ['id'] }`.
- Lychee's recipes that tick at random do nothing without the mod Kiwi.
- Compact Machines deletes items outside of a registered room, and its dimension is 48
  blocks high. The test command `odd_test_room` makes a room without a player.

## Conventions

- Server configs that every new world must start with go in `defaultconfigs/`. A
  world that already exists keeps its own copy in `serverconfig/`.
- Change sieve drops only in `SIEVE_TABLES` in `kubejs/server_scripts/sifting.js`. The
  recipes for sieves, compressed blocks and the GregTech sifter all come from it. A block
  can have at most nine drops.
- To hide an item from JEI and EMI, add it to the `c:hidden_from_recipe_viewers` tag.
- KubeJS items, blocks and fluids that the pack adds use the `odd:` namespace.
- Recipes go in `kubejs/server_scripts/`, one file per system, such as
  `create.js`, `botania.js` or `coins.js`.
- Files in `kubejs/data/` act as a data pack. It holds the recipes that KubeJS cannot
  write, such as Compact Crafting's, and the turtle programs in
  `computercraft/lua/rom/`. The programs share `modules/turtle/odd.lua`.
- `turtle.place()` only clicks blocks in the tag `computercraft:turtle_can_use`. Add
  a block there when a program has to click it.
- Scripts borrowed from Star Technology are MIT-licensed. Keep its license
  notice in a comment at the top of each borrowed file.
- FTB Quests 2001.4 writes SNBT. An item task looks like
  `{ count: 4L, id: "...", item: "minecraft:x", type: "item" }`, and quest IDs
  are 16 hex characters that start with 0 to 7. FTB Quests cannot read higher
  ones, so it swaps them for random IDs and drops the dependencies on them.
- A quest needs text. `gate`, `route` and `challenge` in `quest_data.py` set the shape that
  tells the player what kind of quest it is. A challenge names the problem, at least two
  designs and how they fail.
- Keep a quest's key once players have the quest. The key decides its ID, and the
  ID holds the players' progress.
- Command rewards in quests must set `elevate_perms: true`, or they fail for
  non-operators on a server.
