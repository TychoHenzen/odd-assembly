# Test-only fixture handoff; old saved turtles cannot run against a stale proxy.
function Confirm-FixtureReady($marker, $ids) {
    if (-not (Select-String -Path $serverLog -SimpleMatch $marker -Quiet -ErrorAction SilentlyContinue)) {
        return $false
    }
    foreach ($id in $ids) {
        Write-Utf8NoBom (Join-Path $computers "$id/fixture.ready") "ready`n"
    }
    return $true
}

# Keep the original staged boundary probe separate: restore before building at spawn.
function Boundary-Commands {
    # The stage/restore commands require server-console permission 4, not the
    # datapack function's default permission 2. Store the command result first.
    @('scoreboard objectives add odd_test dummy',
        'execute store result score guard_stage odd_test run odd_test_turtle_area_basic',
        'function odd_test:guard_load',
        { Confirm-FixtureReady 'ODD_TURTLE_GUARD READY' @(906) },
        { (Read-TurtleLog 906) -match 'end boundary_guard|failed boundary_guard' },
        'execute if block 4032 101 4000 minecraft:air run say ODD_TURTLE_GUARD OUTSIDE_AIR',
        'execute if block 4031 101 4001 minecraft:cobblestone run say ODD_TURTLE_GUARD INSIDE_PLACED',
        'computercraft shutdown #906', 'function odd_test:guard_stop',
        'execute if score guard_stage odd_test matches 1 run odd_test_turtle_area_restore',
        'scoreboard players set guard_stage odd_test 0', 'forceload remove all')
}

function Clear-FixtureReady($ids) {
    foreach ($id in $ids) {
        Remove-Item -LiteralPath (Join-Path $computers "$id/fixture.ready") -ErrorAction SilentlyContinue
    }
}

function Boundary-Failures($log) {
    $failures = @()
    $areaLog = Join-Path $RepoRoot '.run/server/logs/kubejs/server.log'
    foreach ($marker in @('ODD_TURTLE_AREA READY basic ', 'ODD_TURTLE_AREA RESTORED')) {
        if (-not (Select-String -Path $areaLog -SimpleMatch $marker -Quiet -ErrorAction SilentlyContinue)) {
            $failures += "missing $marker"
        }
    }
    if ((Read-TurtleLog 906) -notmatch 'end boundary_guard') {
        $failures += 'the turtle boundary placement probe failed'
    }
    foreach ($marker in @('ODD_TURTLE_GUARD OUTSIDE_AIR', 'ODD_TURTLE_GUARD INSIDE_PLACED')) {
        if (-not ($log | Select-String -SimpleMatch $marker -Quiet)) { $failures += "missing $marker" }
    }
    return $failures
}
