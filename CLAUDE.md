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
- Each boot writes every registered item ID to
  `.run/server/kubejs/exported/item_ids.json`. Check every item ID in a
  recipe, quest or doc against that file before committing it.
- `scripts/quests/gen_quests.py` generates the quest files from Python data
  and checks their item IDs against the export.
- `scripts\deploy-prism.ps1` builds the Prism Launcher playtest instance.

## Gotchas on this machine

- Never run `packwiz-installer.jar` directly. It pops up an error dialog on
  the owner's screen and hangs. The scripts run it through the bootstrap jar.
- `scripts\deploy-prism.ps1` writes to `%APPDATA%\PrismLauncher`, so run it in
  the owner's terminal with `run_in_terminal`, not in the sandboxed shell.
- If the owner's Minecraft is running, a second JVM can fail with "paging file
  too small" (errno 1455). When a boot fails that way, ask the owner to close
  the game rather than retrying.
- `.gitattributes` sets `* -text`, so files stay byte-exact and packwiz
  hashes match on every clone. Never convert line endings.
- Some mods block automatic downloads through the CurseForge API. Their jars
  live in `manual-mods/`, which git ignores, and `manual-mods/README.md` lists
  them. When `packwiz curseforge add` reports such a mod, add it to that table
  and ask the owner to download the jar.
- List files that only tests use in `.packwizignore` so they stay out of the
  pack. Never list pack content (`config/`, `kubejs/`, `mods/`,
  `defaultconfigs/`) there.

## Conventions

- KubeJS items, blocks and fluids that the pack adds use the `odd:` namespace.
- Recipes go in `kubejs/server_scripts/`, one file per system, such as
  `create.js`, `botania.js` or `shop.js`.
- Scripts borrowed from Star Technology are MIT-licensed. Keep its license
  notice in a comment at the top of each borrowed file.
- FTB Quests 2001.4 writes SNBT. An item task looks like
  `{ count: 4L, id: "...", item: "minecraft:x", type: "item" }`, and quest IDs
  are 16 hex characters.
- Command rewards in quests must set `elevate_perms: true`, or they fail for
  non-operators on a server.
