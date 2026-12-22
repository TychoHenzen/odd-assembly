# Manually downloaded mods

Some mods opt out of the CurseForge API, so packwiz-installer cannot download
them. The CurseForge app still installs them for players, so this only
affects the dev instance and the test server.

Save each jar below into this folder with exactly the file name shown. The
deploy and server-test scripts copy every jar here into the mods folder
before packwiz-installer runs, and packwiz-installer accepts a file that is
already present with the right hash.

| Mod | File name | Download page |
|-----|-----------|---------------|
| Compact Crafting Fork | compactcrafting-4.0.6.jar | https://www.curseforge.com/minecraft/mc-mods/compact-crafting-fork/files/8014568 |

The jars themselves are ignored by git.
