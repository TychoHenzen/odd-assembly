# Starts the pack as a real game client in .run\client and checks that it loads a world.
#
# A server boot cannot find client crashes, such as a mixin that only a client applies. This
# opens a game window for a minute or two and closes it again. It plays offline and never
# touches an account. It borrows the game files that Prism Launcher downloaded, so launch
# any instance with the pack's Minecraft and Forge versions once before the first run.
#
# With a world from scripts\test-server.ps1 the client also joins a copy of that world.
# Exit code 0 means that the game got there without a crash.
#
# With -QuestFrames <folder> the run also takes nine screenshots of the quest book from inside
# the game, with the test-only scripts scripts\test-client\quest_*.js, and copies them to the
# folder. It needs the world of a test-server.ps1 boot. The scripts are in the client's
# kubejs\client_scripts for this run only.

param(
    [string]$PrismDir = (Join-Path $env:APPDATA 'PrismLauncher'),
    [string]$MultiplayerAddress = '',
    [switch]$SkipLock,
    [switch]$SpawnBoundary,
    [switch]$SpawnBoundaryRestart,
    [switch]$EvFactory,
    [ValidateSet("OddTester","OddVisitor")][string]$OfflinePlayerName = "OddTester",
    [string[]]$JvmArgs = @(),
    # The run fails when the client log has not grown for this long while the game still runs. A
    # slow load keeps writing lines, and a hung client does not.
    [int]$StallSeconds = 300,
    # An outer ceiling for the whole run, whatever the log does.
    [int]$TimeoutSeconds = 1800,
    # Prism gives an imported pack 4 GB, so the pack has to load with that.
    [int]$MaxMemoryMB = 4096,
    # A folder for the quest book frames. Without it no frame is taken.
    [string]$QuestFrames = ''
)

. (Join-Path $PSScriptRoot 'common.ps1')

$clientDir = Join-Path $RepoRoot '.run\client'
New-Item -ItemType Directory -Force $clientDir | Out-Null
if (-not $SkipLock) {
    Enter-GameLock
    # The game needs its heap and about 2 GB more for the JVM itself and the window.
    Wait-FreeMemory ($MaxMemoryMB + 2048)
}
Copy-MainDownloads $clientDir
Update-PackIndex
$versions = Get-PackVersions
$java = Find-Java17
$libraries = Join-Path $PrismDir 'libraries'

function Read-Meta([string]$Uid, [string]$Version) {
    $path = Join-Path $PrismDir "meta\$Uid\$Version.json"
    if (-not (Test-Path $path)) { throw "Prism has no $Uid $Version yet. Launch an instance with it once." }
    Get-Content $path -Raw | ConvertFrom-Json
}

. (Join-Path $PSScriptRoot 'client-libraries.ps1')

# A skyblock world counts as experimental, and the game asks about that before it opens one.
# This sets the flag that a click on "Yes" would set. The flag is one byte after its name.
function Confirm-ExperimentalWorld([string]$LevelPath) {
    $latin = [System.Text.Encoding]::GetEncoding(28591)
    $source = New-Object System.IO.Compression.GZipStream(
        [System.IO.File]::OpenRead($LevelPath), [System.IO.Compression.CompressionMode]::Decompress)
    $data = New-Object System.IO.MemoryStream
    $source.CopyTo($data)
    $source.Dispose()
    $bytes = $data.ToArray()
    $name = 'confirmedExperimentalSettings'
    $at = $latin.GetString($bytes).IndexOf($name)
    if ($at -lt 0) { throw "$LevelPath has no $name" }
    $bytes[$at + $name.Length] = 1
    $target = New-Object System.IO.Compression.GZipStream(
        [System.IO.File]::Create($LevelPath), [System.IO.Compression.CompressionMode]::Compress)
    $target.Write($bytes, 0, $bytes.Length)
    $target.Dispose()
}

$minecraft = Read-Meta 'net.minecraft' $versions.Minecraft
$forge = Read-Meta 'net.minecraftforge' $versions.Forge
$lwjgl = Read-Meta 'org.lwjgl3' $minecraft.requires[0].suggests
# A later component replaces the same library of an earlier one, as Prism does it.
$chosen = [ordered]@{}
foreach ($library in @($lwjgl.libraries) + @($minecraft.libraries) + @($forge.libraries)) {
    if (-not (Test-LibraryAllowed $library)) { continue }
    $part = $library.name -split ':'
    $chosen[(@($part[0], $part[1]) + @($part | Select-Object -Skip 3)) -join ':'] = Get-LibraryPath $library.name
}
$classPath = @($chosen.Values) + (Get-LibraryPath $minecraft.mainJar.name)
$missing = @($classPath | Where-Object { -not (Test-Path $_) })
if ($missing.Count -gt 0) { throw "Prism has not downloaded $($missing -join ', ')" }

Copy-ManualMods (Join-Path $clientDir 'mods')
Invoke-PackwizInstaller -GameDir $clientDir -Side 'client'

$quickPlay = ''
$goal = if ($MultiplayerAddress) { 'Connected to server' } else { 'Sound engine started' }
$world = Join-Path $RepoRoot '.run\server\world'
$save = Join-Path $clientDir 'saves\test'
if ($MultiplayerAddress) {
    $quickPlay = "--quickPlayMultiplayer $MultiplayerAddress"
}
elseif (Test-Path $save) { Remove-Item -Recurse -Force $save }
if (-not $MultiplayerAddress -and (Test-Path $world)) {
    New-Item -ItemType Directory -Force (Split-Path $save) | Out-Null
    Copy-Item -Recurse $world $save
    Confirm-ExperimentalWorld (Join-Path $save 'level.dat')
    $quickPlay = '--quickPlaySingleplayer test'
    # EMI logs this last, after it has loaded every mod's recipes in the world.
    $goal = 'Reloaded EMI in'
}
# Without this file the game waits for a click on its first screens.
$options = Join-Path $clientDir 'options.txt'
if (-not (Test-Path $options)) {
    Write-Utf8NoBom $options "onboardAccessibility:false`nskipMultiplayerWarning:true`npauseOnLostFocus:false`nsoundCategory_master:0.0`n"
}

$frameScripts = Join-Path $clientDir 'kubejs\client_scripts'
$frameSources = @(Get-ChildItem (Join-Path $PSScriptRoot 'test-client') -Filter 'quest_*.js')
$spawnBoundarySources = @(Get-ChildItem (Join-Path $PSScriptRoot 'test-client') -Filter 'spawn_boundary*.js')
$frameLog = Join-Path $clientDir 'logs\kubejs\client.log'
$evSources = @(Get-ChildItem (Join-Path $PSScriptRoot "test-client") -Filter "ev_factory*.js")
if ($EvFactory) {
    if (!$MultiplayerAddress -or $QuestFrames -or $SpawnBoundary) { throw "EV factory requires exclusive dedicated mode" }
    New-Item -ItemType Directory -Force $frameScripts | Out-Null
    $evSources | Copy-Item -Destination $frameScripts
    if (Test-Path $frameLog) { Remove-Item $frameLog -Force }
    $goal = "ODD_EV_PLAYER DONE"
}
if ($SpawnBoundary) {
    New-Item -ItemType Directory -Force $frameScripts | Out-Null
    $spawnBoundarySources | Copy-Item -Destination $frameScripts
    if (-not $SpawnBoundaryRestart) {
        Remove-Item (Join-Path $clientDir 'screenshots\odd-spawn-*.png') -ErrorAction SilentlyContinue
    }
    if (Test-Path $frameLog) { Remove-Item $frameLog -Force }
    $quickPlay += ' --width 1600 --height 900'
    $goal = if ($SpawnBoundaryRestart) { 'ODD_SPAWN_BOUNDARY PERSISTED' } else { 'ODD_SPAWN_BOUNDARY DONE' }
}
if ($QuestFrames) {
    if (-not $quickPlay) { throw '-QuestFrames needs the world of a test-server.ps1 boot' }
    New-Item -ItemType Directory -Force $QuestFrames | Out-Null
    New-Item -ItemType Directory -Force $frameScripts | Out-Null
    $frameSources | Copy-Item -Destination $frameScripts
    Remove-Item (Join-Path $clientDir 'screenshots\odd-frame-*.png') -ErrorAction SilentlyContinue
    if (Test-Path $frameLog) { Remove-Item $frameLog -Force }
    # A window big enough for a whole chapter.
    $quickPlay += ' --width 1600 --height 900'
    # A readable gui scale and no tutorial toast over the book.
    $kept = @(Get-Content $options | Where-Object { $_ -notmatch '^(guiScale|tutorialStep):' })
    Write-Utf8NoBom $options ((($kept + @('guiScale:2', 'tutorialStep:none')) -join "`n") + "`n")
    $goal = 'ODD_QUEST_FRAMES DONE'
}

$gameArgs = $forge.minecraftArguments
$values = @{
    auth_player_name = $OfflinePlayerName; version_name = $versions.Minecraft; game_directory = "`"$clientDir`""
    assets_root = "`"$(Join-Path $PrismDir 'assets')`""; assets_index_name = $minecraft.assetIndex.id
    auth_uuid = '00000000000000000000000000000000'; auth_access_token = '0'; user_type = 'legacy'; version_type = 'release'
}
foreach ($key in $values.Keys) { $gameArgs = $gameArgs.Replace("`${$key}", $values[$key]) }

$argsPath = Join-Path $clientDir 'java_args.txt'
$classpathText = $classPath -join [IO.Path]::PathSeparator
$lines = $JvmArgs + @("-Xms1G", "-Xmx$($MaxMemoryMB)M", '-cp', "`"$classpathText`"", $forge.mainClass, $gameArgs, $quickPlay)
Write-Utf8NoBom $argsPath (($lines -join "`n") -replace '\\', '/')

$logPath = Join-Path $clientDir 'logs\latest.log'
if (Test-Path $logPath) { Remove-Item $logPath -Force }
$crashDir = Join-Path $clientDir 'crash-reports'
$crashesBefore = @(Get-ChildItem $crashDir -ErrorAction SilentlyContinue).Count
$proc = Start-Process $java -ArgumentList '@java_args.txt' -WorkingDirectory $clientDir -PassThru -NoNewWindow `
    -RedirectStandardOutput (Join-Path $clientDir 'stdout.txt') -RedirectStandardError (Join-Path $clientDir 'stderr.txt')
$null = $proc.Handle
$watch = [System.Diagnostics.Stopwatch]::StartNew()
$result = "FAIL: the client did not get to '$goal' in $TimeoutSeconds s"
# The size is read through an open handle, because a file that another process writes can show an old
# size in its directory entry.
function Get-LogSize([string]$Path) {
    try {
        $stream = [System.IO.File]::Open($Path, 'Open', 'Read', 'ReadWrite, Delete')
        try { return $stream.Length } finally { $stream.Dispose() }
    }
    catch { return -1 }
}
$logSize = -1
$lastGrowth = [System.Diagnostics.Stopwatch]::StartNew()
try {
    while ($watch.Elapsed.TotalSeconds -lt $TimeoutSeconds) {
        Start-Sleep -Seconds 2
        if ($proc.HasExited) { $result = "FAIL: the game closed with exit code $($proc.ExitCode)"; break }
        if (@(Get-ChildItem $crashDir -ErrorAction SilentlyContinue).Count -gt $crashesBefore) { $result = 'FAIL: the game crashed'; break }
        if (($QuestFrames -or $SpawnBoundary -or $EvFactory) -and (Test-Path $frameLog) -and
            (Select-String -Path $frameLog -Pattern 'ODD_QUEST_FRAMES FAILED|ODD_SPAWN_BOUNDARY FAILED|ODD_EV_PLAYER FAILED|\[ERROR\]' -Quiet)) {
            $result = "FAIL: the frame script failed, see $frameLog"; break
        }
        $goalLog = if ($QuestFrames -or $SpawnBoundary -or $EvFactory) { $frameLog } else { $logPath }
        if ((Test-Path $goalLog) -and (Select-String -Path $goalLog -SimpleMatch $goal -Quiet)) {
            Start-Sleep -Seconds 10
            $crashed = $proc.HasExited -or @(Get-ChildItem $crashDir -ErrorAction SilentlyContinue).Count -gt $crashesBefore
            $result = if ($crashed) { 'FAIL: the game crashed after it loaded' } else { "PASS: the client got to '$goal'" }
            break
        }
        $size = Get-LogSize $logPath
        if ($size -ne $logSize) { $logSize = $size; $lastGrowth.Restart() }
        elseif ($lastGrowth.Elapsed.TotalSeconds -ge $StallSeconds) {
            $result = "FAIL: the client log did not grow for $([int]$lastGrowth.Elapsed.TotalSeconds) s"; break
        }
    }
}
finally {
    if (-not $proc.HasExited) { $proc.Kill(); $proc.WaitForExit() }
    $frameSources | ForEach-Object { Remove-Item (Join-Path $frameScripts $_.Name) -Force -ErrorAction SilentlyContinue }
    if ($EvFactory) { $evSources | ForEach-Object { Remove-Item (Join-Path $frameScripts $_.Name) -Force -ErrorAction SilentlyContinue } }
    if ($SpawnBoundary) {
        foreach ($source in $spawnBoundarySources) {
            Remove-Item (Join-Path $frameScripts $source.Name) -Force -ErrorAction SilentlyContinue
        }
    }
}
if ($QuestFrames) {
    $frames = @(Get-ChildItem (Join-Path $clientDir 'screenshots') -Filter 'odd-frame-*.png' -ErrorAction SilentlyContinue)
    $frames | Copy-Item -Destination $QuestFrames
    Write-Host "Copied $($frames.Count) frames to $QuestFrames"
    if ($frames.Count -ne 9 -and $result -like 'PASS*') { $result = "FAIL: $($frames.Count) of 9 frames" }
}
if ($SpawnBoundary -and -not $SpawnBoundaryRestart) {
    $frames = @(Get-ChildItem (Join-Path $clientDir 'screenshots') -Filter 'odd-spawn-*.png' -ErrorAction SilentlyContinue)
    Write-Host "Saved $($frames.Count) spawn wall frames in .run/client/screenshots"
    if ($frames.Count -ne 4 -and $result -like 'PASS*') { $result = "FAIL: $($frames.Count) of 4 spawn wall frames" }
}
Write-Host "$result (after $([int]$watch.Elapsed.TotalSeconds) s). Logs: $logPath"
if ($result -notlike 'PASS*') { exit 1 }
