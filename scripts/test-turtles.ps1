# Proves the pack's turtle programs on the dedicated server, with no player online. The
# programs are in kubejs/data/computercraft/lua/rom. Exit code 0 means that each turtle made
# its items. The test ends as soon as the turtles are done.
#
# The function build in test-turtles/datapack puts one site per program over the void, and
# then only the turtles' chunk controllers keep the chunks loaded. The test also restarts
# the frames turtle in the middle of its work.

param([int]$WaitSeconds = 180)

. (Join-Path $PSScriptRoot 'common.ps1')

$source = Join-Path $PSScriptRoot 'test-turtles'
$world = Join-Path $RepoRoot '.run\server\world'
if (-not (Test-Path $world)) { throw 'There is no test world yet. Run scripts\test-server.ps1 first.' }

$pack = Join-Path $world 'datapacks\odd_test'
if (Test-Path $pack) { Remove-Item -Recurse -Force $pack }
New-Item -ItemType Directory -Force (Split-Path $pack) | Out-Null
Copy-Item -Recurse (Join-Path $source 'datapack') $pack

$computers = Join-Path $world 'computercraft\computer'
$turtles = 901, 902, 903, 904, 905
foreach ($id in $turtles) {
    $folder = Join-Path $computers $id
    if (Test-Path $folder) { Remove-Item -Recurse -Force $folder }
    New-Item -ItemType Directory -Force $folder | Out-Null
    Copy-Item (Join-Path $source 'startup.lua') $folder
}

function Read-TurtleLog($id) {
    # The cast matters, because matching against a missing log would count as true.
    [string](Get-Content (Join-Path $computers "$id\log.txt") -Raw -ErrorAction SilentlyContinue)
}
# The server script runs these blocks until they return true.
$allStarted = { -not ($turtles | Where-Object { (Read-TurtleLog $_) -notmatch 'start ' }) }
$framesPlacing = {
    # Long enough for the turtle to place a part of the pattern.
    Start-Sleep -Seconds 10
    $true
}
# frames never ends by itself, so two fields after the restart count as done.
$allDone = {
    $logs = $turtles | ForEach-Object { Read-TurtleLog $_ }
    if ("$logs" -match '(?m)^(failed|ERROR)') { return $true }
    (Read-TurtleLog 901) -match 'Field 2 gave' -and (Read-TurtleLog 902) -match 'end diamonds' -and
        (Read-TurtleLog 903) -match 'end runes earth' -and (Read-TurtleLog 904) -match 'end latex' -and
        (Read-TurtleLog 905) -match 'end certus'
}
$commands = @('function odd_test:load', $allStarted, 'forceload remove all', $framesPlacing, 'computercraft shutdown #901', 'computercraft turn-on #901', $allDone)
# The anvil needs a moment to land.
$commands += @('function odd_test:anvil', { Start-Sleep -Seconds 4; $true })
$chests = [ordered]@{
    '4008 104 4007' = @('odd:miniaturized_frame', 8)
    '4018 101 4001' = @('minecraft:diamond', 8)
    '4026 100 4003' = @('botania:rune_fire', 2), @('botania:rune_air', 2), @('botania:rune_water', 2), @('botania:rune_earth', 2)
    '4026 100 4011' = @('odd:latex_block', 3)
    '4014 100 4011' = @('ae2:charged_certus_quartz_crystal', 48)
}
$commands += $chests.Keys | ForEach-Object { "data get block $_ Items" }
$commands += 'execute as @e[type=minecraft:item,x=4021,y=100,z=4011,distance=..6] run data get entity @s Item'
& (Join-Path $PSScriptRoot 'test-server.ps1') -Commands $commands -WaitSeconds $WaitSeconds -CommandSeconds 1
if ($LASTEXITCODE -ne 0) { exit 1 }

# Later boots of this world must not build the site again or run the turtles.
Remove-Item -Recurse -Force $pack

$log = Get-Content (Join-Path $RepoRoot '.run\server\logs\latest.log')
foreach ($id in $turtles) {
    Write-Host "Turtle ${id}:"
    Get-Content (Join-Path $computers "$id\log.txt") -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  $_" }
}
$failures = @()
foreach ($chest in $chests.Keys) {
    $x, $y, $z = $chest -split ' '
    $line = $log | Where-Object { $_ -match "\b$x, $y, $z has the following block data" } | Select-Object -Last 1
    # One chest may hold several kinds, and a single pair arrives here as a flat list.
    $wanted = $chests[$chest]
    if ($wanted[0] -is [string]) { $wanted = , $wanted }
    foreach ($pair in $wanted) {
        $count = 0
        [regex]::Matches("$line", "id: `"$($pair[0])`", Count: (\d+)b") | ForEach-Object { $count += [int]$_.Groups[1].Value }
        Write-Host "  $($pair[0]): $count, wanted at least $($pair[1])"
        if ($count -lt $pair[1]) { $failures += "$($pair[0]) came out $count times" }
    }
}
$ore = $log | Select-String -Pattern 'has the following entity data: .*gtceu:crushed_\w+_ore' | Select-Object -Last 1
if ($ore) { Write-Host "  Anvil: $(($ore.Line -split 'data: ')[1])" } else { $failures += 'the anvil made no crushed ore' }

if ($failures.Count -gt 0) {
    Write-Host "FAIL: $($failures -join '; ')"
    exit 1
}
Write-Host 'PASS: every turtle program made its items'
exit 0
