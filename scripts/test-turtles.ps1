# Proves the pack's turtle programs and its crafts in the world on the dedicated server, with
# no player online. The programs are in kubejs/data/computercraft/lua/rom. Exit code 0 means
# that everything made its items. The test ends as soon as the turtles are done.
#
#   -Group basic    frames, diamonds, runes, latex, certus, and a restart of a turtle
#   -Group fields   one site for each kind of miniaturization field
#   -Group world    kilns, pools, dripstone, blasts, lightning, anvils (steel plates, ore and carbon sheets),
#                   wafers, a mechanical chisel, a smoker, a blast furnace, a campfire, a smithing table,
#                   AE2's charger, fluix grown in water and the entropy manipulator
#
# test-turtles/sites.py builds the sites of a group over the void. After that only the
# turtles' chunk controllers keep the chunks loaded.

param([ValidateSet('basic', 'fields', 'world')][string]$Group = 'basic',
    [int]$WaitSeconds = 240, [int]$MaxMemoryMB = 6144)

. (Join-Path $PSScriptRoot 'common.ps1')

$source = Join-Path $PSScriptRoot 'test-turtles'
$world = Join-Path $RepoRoot '.run\server\world'
if (-not (Test-Path $world)) { throw 'There is no test world yet. Run scripts\test-server.ps1 first.' }

$pack = Join-Path $world 'datapacks\odd_test'
if (Test-Path $pack) { Remove-Item -Recurse -Force $pack }
New-Item -ItemType Directory -Force (Split-Path $pack) | Out-Null
Copy-Item -Recurse (Join-Path $source 'datapack') $pack
$plan = python (Join-Path $source 'sites.py') $Group (Join-Path $pack 'data\odd_test\functions') | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'sites.py failed' }

$computers = Join-Path $world 'computercraft\computer'
$serverLog = Join-Path $RepoRoot '.run/server/logs/latest.log'
. (Join-Path $source 'fixture-run.ps1')
$mainTurtles = @($plan.turtles | Where-Object { $_.id -ne 906 })
# These are only this disposable test suite's turtle IDs.
Clear-FixtureReady @(901..906 + 910..930)
foreach ($turtle in $plan.turtles) {
    $folder = Join-Path $computers $turtle.id
    if (Test-Path $folder) { Remove-Item -Recurse -Force $folder }
    New-Item -ItemType Directory -Force $folder | Out-Null
    Copy-Item (Join-Path $source 'startup.lua') $folder
    Write-Utf8NoBom (Join-Path $folder 'jobs.txt') (($turtle.jobs -join "`n") + "`n")
}

function Read-TurtleLog($id) {
    # The cast matters, because matching against a missing log would count as true.
    [string](Get-Content (Join-Path $computers "$id\log.txt") -Raw -ErrorAction SilentlyContinue)
}
# The server script runs these blocks until they return true.
$allStarted = {
    -not ($mainTurtles | Where-Object { (Read-TurtleLog $_.id) -notmatch 'start ' })
}
$allDone = {
    foreach ($turtle in $mainTurtles) {
        $text = Read-TurtleLog $turtle.id
        if ($text -match '(?m)^(failed|ERROR)') { return $true }
        if ($text -notmatch [regex]::Escape($turtle.done)) { return $false }
    }
    $true
}
$commands = @('odd_test_room')
if ($Group -eq 'basic') { $commands += Boundary-Commands }
$commands += @('function odd_test:load',
    { Confirm-FixtureReady "ODD_TURTLE_FIXTURE READY $Group" @($mainTurtles.id) }, $allStarted)
$commands += @('forceload remove all', 'execute in compactmachines:compact_world run forceload remove all')
if ($Group -eq 'basic') {
    # Long enough for the frames turtle to place a part of the pattern, and then it restarts.
    $commands += @({ Start-Sleep -Seconds 10; $true }, 'computercraft shutdown #901', 'computercraft turn-on #901')
}
# Independent controller/factory sites are below y96 and at y237..243;
# World turtles occupy y244+. Run the real probes while turtles are working,
# but still require every turtle completion and all chest/ground evidence.
if ($Group -eq 'world') {
    $commands += @('forceload add 0 0',
        'execute if score origin odd_test matches 1 run odd_test_ev_controllers',
        { Select-String -Path $serverLog -Pattern 'ODD_EV_CONTROLLERS (DONE|FAIL)' -Quiet },
        'execute if score origin odd_test matches 1 run odd_test_ev_factory',
        { Select-String -Path $serverLog -Pattern 'ODD_EV_FACTORY_TEST (DONE|FAIL)' -Quiet },
        'forceload remove 0 0')
}
$commands += $allDone
if ($Group -eq 'basic') { $commands += 'function odd_test:anvil' }
# Anvils need a moment to land, and items to come to rest.
$commands += { Start-Sleep -Seconds 4; $true }
$commands += $plan.chests | ForEach-Object { "$($_.inside)data get block $($_.at) $($_.path)" }
foreach ($spot in $plan.ground) {
    $x, $y, $z = $spot.at -split ' '
    # The drops of an anvil slide up to four blocks from the block, so their entries set a wider reach.
    $reach = if ($spot.reach) { $spot.reach } else { 3 }
    $commands += "say ground $($spot.at)"
    $commands += "execute as @e[type=minecraft:item,x=$x,y=$y,z=$z,distance=..$reach] run data get entity @s Item"
}
# The world keeps its rules for the next boot.
$commands += @('say ground end', 'gamerule randomTickSpeed 3', 'gamerule doDaylightCycle true')
$commands += $mainTurtles | ForEach-Object { "computercraft shutdown #$($_.id)" }
$groupWaitSeconds = if ($Group -in @('fields', 'world')) { [Math]::Max($WaitSeconds, 600) } else { $WaitSeconds }
& (Join-Path $PSScriptRoot 'test-server.ps1') -Commands $commands -WaitSeconds $groupWaitSeconds -CommandSeconds 1 -MaxMemoryMB $MaxMemoryMB
$serverExit = $LASTEXITCODE
Clear-FixtureReady @($plan.turtles.id)
if ($serverExit -ne 0) { exit 1 }

# Later boots of this world must not build the sites again or run the turtles.
Remove-Item -Recurse -Force $pack

$log = Get-Content (Join-Path $RepoRoot '.run\server\logs\latest.log')
if (-not ($log -match 'ODD_TURTLE_ORIGIN verified starter chunk 0,0')) { throw 'Starter origin was not verified' }
foreach ($turtle in $plan.turtles) {
    Write-Host "Turtle $($turtle.id):"
    Get-Content (Join-Path $computers "$($turtle.id)\log.txt") -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  $_" }
}
$failures = @()
if ($Group -eq 'world') {
    $evidence = $log | Where-Object { $_ -match 'ODD_EV_CONTROLLERS' }
    $evidence | ForEach-Object { Write-Host $_ }
    foreach ($target in @('gtceu:assembly_line', 'gtceu:cleanroom')) {
        foreach ($stage in @('CRAFTED', 'PLACED', 'FORMED')) {
            if (-not ($evidence -match "ODD_EV_CONTROLLERS $stage $target")) { $failures += "$target $stage missing" }
        }
    }
    if (-not ($evidence -match 'ODD_EV_CONTROLLERS DONE')) { $failures += 'EV controllers did not both form' }
    $factory = $log | Where-Object { $_ -match 'ODD_EV_FACTORY' }
    $factory | ForEach-Object { Write-Host $_ }
    foreach ($marker in @('KEYS dust oxygen oxide antimony sulfur', 'BOUND 27A216D3E970F6C3')) {
        if (-not ($factory -match [regex]::Escape("ODD_EV_FACTORY $marker"))) {
            $failures += "EV task marker missing: $marker"
        }
    }
    foreach ($marker in @('FORMED', 'DISCONNECTED_NEGATIVE', 'MANUAL_DEPOSIT_NEGATIVE_ALL3',
            'MISSING_OXYGEN_NEGATIVE', 'STOCK_FROM_ME dust=1 oxygen=3000',
            'NATIVE_INPUT_CONSUMED dust=1 oxygen=3000', 'NATIVE_OUTPUT_PENDING oxide=1 antimony=3 sulfur=2000',
            'NO_RECEIPT_NEGATIVE', 'BANKED_IN_ACTUAL_CELLS oxide=1 antimony=3 sulfur=2000', 'ONE_BATCH',
            'ORDINARY_STOCK_FROM_ME dust=1 oxygen=3000', 'ORDINARY_NATIVE_INPUT_CONSUMED dust=1 oxygen=3000',
            'ORDINARY_NATIVE_FINISH tick=', 'ORDINARY_OXIDE_RECEIPT delta=1 tick=', 'ORDINARY_ANTIMONY_RECEIPT delta=3 tick=', 'ORDINARY_SULFUR_RECEIPT delta=2000 tick=',
            'ORDINARY_WITNESS oxide=1 antimony=3 sulfur=2000', 'ORDINARY_ONE_BATCH', 'DONE')) {
        if (-not ($factory -match [regex]::Escape("ODD_EV_FACTORY_TEST $marker"))) {
            $failures += "EV factory native marker missing: $marker"
        }
    }
    if ($factory -match 'ODD_EV_FACTORY_TEST FAIL') { $failures += 'EV factory fixture failed' }
}
if ($Group -eq 'basic') { $failures += Boundary-Failures $log }
if ($Group -eq 'fields') {
    $evLog = Read-TurtleLog 917
    foreach ($marker in @('PASS field batch argument validation', 'Field 1 gave 2 odd:ev_motor_core.',
                          'Field 2 gave 2 odd:ev_motor_core.', 'end field ev_motor_core 2')) {
        if ($evLog -notmatch [regex]::Escape($marker)) { $failures += "missing EV turtle evidence: $marker" }
    }
}
foreach ($chest in $plan.chests) {
    $x, $y, $z = $chest.at -split ' '
    $line = $log | Where-Object { $_ -match "\b$x, $y, $z has the following block data" } | Select-Object -Last 1
    foreach ($want in $chest.wants) {
        $count = 0
        [regex]::Matches("$line", "id: `"$($want.item)`", Count: (\d+)b") | ForEach-Object { $count += [int]$_.Groups[1].Value }
        # An AE2 interface writes a stack as {"#c": "ae2:i", "#": 4L, id: "..."}.
        [regex]::Matches("$line", "`"#`": (\d+)L, id: `"$($want.item)`"") | ForEach-Object { $count += [int]$_.Groups[1].Value }
        Write-Host "  $($want.item): $count, wanted at least $($want.count)"
        if ($count -lt $want.count) { $failures += "$($want.item) came out $count times" }
    }
}
$text = $log -join "`n"
foreach ($spot in $plan.ground) {
    $part = [regex]::Match($text, "(?s)ground $($spot.at)(.*?)ground ").Groups[1].Value
    $found = [regex]::Matches($part, "id: `"($($spot.item))`", Count: (\d+)b")
    $lying = ($found | ForEach-Object { "$($_.Groups[2].Value) $($_.Groups[1].Value)" }) -join ', '
    Write-Host "  On the ground at $($spot.at): $lying"
    if (-not $found.Count) { $failures += "no $($spot.item) lies at $($spot.at)" }
    if ($spot.total) {
        $count = 0
        $found | ForEach-Object { $count += [int]$_.Groups[2].Value }
        if ($count -ne $spot.total) { $failures += "$count $($spot.item) lie at $($spot.at), wanted exactly $($spot.total)" }
    }
    if ($spot.only) {
        $others = [regex]::Matches($part, 'id: "([^"]+)", Count: (\d+)b') | Where-Object { $_.Groups[1].Value -notmatch "^($($spot.item))$" }
        if ($others) { $failures += "other items lie at $($spot.at): $(($others | ForEach-Object { $_.Value }) -join ', ')" }
    }
}

if ($failures.Count -gt 0) {
    Write-Host "FAIL: $($failures -join '; ')"
    exit 1
}
Write-Host "PASS: everything in the group $Group made its items"
exit 0
