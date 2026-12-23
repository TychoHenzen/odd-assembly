# Odd Assembly

Odd Assembly is a Minecraft 1.20.1 Forge skyblock modpack built around
GregTech CEu Modern, in the style of Star Technology's progression. Its
unusual crafting is meant to be automated. You run Compact Crafting fields
with CC: Tweaked turtles and feed Extended Crafting tables from AE2. The pack
also uses Lychee in-world recipes, Create, Botania and Blood Magic.

The pack is defined with [packwiz](https://packwiz.infra.link/). Mod entries
live in `mods/`, and `pack.toml` sets the Minecraft and Forge versions.

## Playtesting in Prism Launcher

1. Download the jars listed in `manual-mods/README.md` into `manual-mods/`.
   The authors of those mods don't allow automatic downloads, so you have to
   fetch the jars yourself.
2. From a terminal in this folder, run the deploy script, `scripts\deploy-prism.ps1`:

   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\deploy-prism.ps1
   ```

3. Restart Prism Launcher, or press F5 in it, and launch "Odd Assembly (dev)".

Each time you launch, Prism re-syncs mods and configs from the folder you ran
the deploy script in. After the first deploy, run `scripts\deploy-prism.ps1`
again only when the Minecraft or Forge version changes or you add a new manual
download.

## Testing a dedicated server

```powershell
powershell -ExecutionPolicy Bypass -File scripts\test-server.ps1 -Clean
```

The script installs Forge and the server-side mods into `.run/server`, boots
the server headless and prints PASS or FAIL. It fails if the server does not
reach "Done", if a crash report appears, or if KubeJS logs errors. The server
needs several GB of free memory, so close other Minecraft instances first.

After that, `scripts\test-turtles.ps1` runs the pack's turtle programs on the same server
with no player online. It takes about four minutes.

## Tooling

You need packwiz (`go install github.com/packwiz/packwiz@latest`) and a Java 17
JDK. The scripts look for Java 17 under `C:\Program Files`, or you can set
`JAVA17_HOME` to point at one.
