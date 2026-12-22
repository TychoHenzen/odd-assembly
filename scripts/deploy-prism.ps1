# Creates or updates a Prism Launcher instance that plays this pack straight from the repo.
#
# Run it from a normal terminal (not from a sandboxed app), because it writes to
# %APPDATA%\PrismLauncher. Restart Prism, or press F5 in it, to see a new instance.
#
# The instance gets a pre-launch command that re-syncs mods and configs from this
# repo every time you press Launch, so after the first deploy you only need to
# rerun this script when pack.toml changes Minecraft or Forge versions or when a
# new manual download is added.

param(
    [string]$InstanceName = 'Odd Assembly (dev)',
    [string]$PrismDir = (Join-Path $env:APPDATA 'PrismLauncher'),
    [int]$MaxMemoryMB = 8192
)

. (Join-Path $PSScriptRoot 'common.ps1')

if (-not (Test-Path $PrismDir)) { throw "Prism Launcher data folder not found at $PrismDir" }

Update-PackIndex
Initialize-Bootstrap
$versions = Get-PackVersions
$java = Find-Java17

$instDir = Join-Path $PrismDir "instances\$InstanceName"
$mcDir = Join-Path $instDir 'minecraft'
New-Item -ItemType Directory -Force $mcDir | Out-Null

$mmcPack = [ordered]@{
    components = @(
        [ordered]@{ uid = 'org.lwjgl3'; version = '3.3.1'; dependencyOnly = $true },
        [ordered]@{ uid = 'net.minecraft'; version = $versions.Minecraft; important = $true },
        [ordered]@{ uid = 'net.minecraftforge'; version = $versions.Forge }
    )
    formatVersion = 1
}
Write-Utf8NoBom (Join-Path $instDir 'mmc-pack.json') ($mmcPack | ConvertTo-Json -Depth 5)

# packwiz-installer installs into the current directory unless told otherwise, so pass
# the instance's minecraft folder explicitly. Prism expands $INST_JAVA and $INST_MC_DIR.
$preLaunch = ("`"`$INST_JAVA`" -jar `"$BootstrapJar`" --bootstrap-main-jar `"$MainJar`" -g -s client " +
    "--pack-folder `"`$INST_MC_DIR`" `"$(Get-PackUri)`"") -replace '\\', '/'
# instance.cfg is a Qt INI file: a value with quotes inside must itself be quoted, with
# each inner quote escaped, or Qt strips the quotes and glues the arguments together.
$preLaunchIni = '"' + ($preLaunch -replace '"', '\"') + '"'
$cfg = @"
[General]
ConfigVersion=1.2
InstanceType=OneSix
name=$InstanceName
iconKey=default
OverrideJavaLocation=true
JavaPath=$($java -replace '\\', '/')
AutomaticJava=false
OverrideMemory=true
MinMemAlloc=2048
MaxMemAlloc=$MaxMemoryMB
OverrideCommands=true
PreLaunchCommand=$preLaunchIni
LogPrePostOutput=true
"@
Write-Utf8NoBom (Join-Path $instDir 'instance.cfg') $cfg

Copy-ManualMods (Join-Path $mcDir 'mods')
Invoke-PackwizInstaller -GameDir $mcDir -Side 'client'

Write-Host "Instance ready: $instDir"
Write-Host 'Restart Prism Launcher (or press F5) to see it, then press Launch.'
