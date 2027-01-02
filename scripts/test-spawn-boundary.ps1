param([switch]$KeepDownloads)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$runRoot = Join-Path $repoRoot '.run'
$evidenceDir = Join-Path $runRoot 'spawn-boundary'
$serverDir = Join-Path $runRoot 'server'
$serverLog = Join-Path $serverDir 'logs/latest.log'
$probeLog = Join-Path $serverDir 'logs/kubejs/server.log'
$clientLog = Join-Path $runRoot 'client/logs/kubejs/client.log'
$marker = Join-Path $serverDir 'odd-spawn-probe.json'
$assertions = [System.Collections.Generic.List[string]]::new()

New-Item -ItemType Directory -Force $evidenceDir | Out-Null
Remove-Item (Join-Path $evidenceDir '*') -Force -ErrorAction SilentlyContinue

function Save-Results {
    $path = Join-Path $evidenceDir 'assertions.txt'
    [System.IO.File]::WriteAllLines($path, $assertions, [System.Text.UTF8Encoding]::new($false))
}

function Has-Marker([string]$Path, [string]$Text) {
    return (Test-Path -LiteralPath $Path) -and (
        Select-String -LiteralPath $Path -SimpleMatch $Text -Quiet
    )
}

# The fresh KubeJS server probe has an exact named PlayerEvents.loggedIn callback.
# Unlike vanilla latest.log, its log does not roll during a midnight-spanning probe.
function Test-NonOperatorJoined([string]$ServerLog, [string]$ProbeLog, [string]$OperatorsPath) {
    $joined = ((Test-Path -LiteralPath $ServerLog) -and
        (Select-String -LiteralPath $ServerLog -Pattern ': OddTester joined the game$' -Quiet)) -or
        ((Test-Path -LiteralPath $ProbeLog) -and
        (Select-String -LiteralPath $ProbeLog -Pattern ': ODD_SPAWN_PROBE TRACE OddTester login$' -Quiet))
    $operators = if (Test-Path -LiteralPath $OperatorsPath) {
        @(Get-Content -LiteralPath $OperatorsPath -Raw | ConvertFrom-Json)
    } else { @() }
    return $joined -and -not ($operators | Where-Object { $_.name -eq 'OddTester' })
}

function Assert-Result([string]$Name, [bool]$Passed, [string]$Details) {
    $state = if ($Passed) { 'PASS' } else { 'FAIL' }
    $line = "$state $Name - $Details"
    $assertions.Add($line)
    Write-Host $line
    Save-Results

}

function Copy-ProbeEvidence([string]$Phase) {
    $target = Join-Path $evidenceDir $Phase
    New-Item -ItemType Directory -Force $target | Out-Null
    $logs = @{
        'server-latest.log' = $serverLog
        'server-kubejs.log' = $probeLog
        'client-kubejs.log' = $clientLog
    }
    foreach ($name in $logs.Keys) {
        if (Test-Path -LiteralPath $logs[$name]) {
            Copy-Item -LiteralPath $logs[$name] -Destination (Join-Path $target $name)
        }
    }
    Copy-Item -LiteralPath (Join-Path $evidenceDir 'assertions.txt') -Destination $target
}

# test-server owns the game lock and invokes its command probe only after
# the dedicated server reaches Done. Capture launch failures so the server
# is allowed to finish its shutdown path.
$probe = @{
    ran = $false; exitCode = -1; error = ''
    mode = 'odd-spawn-probe-v1'; restart = $false; clientTimeout = 500
}
$clientArgs = @(
    '-a', 'pwsh', '-File', (Join-Path $PSScriptRoot 'test-client.ps1')
    '-PrismDir', (Join-Path $repoRoot '.run/prism')
    '-MultiplayerAddress', '127.0.0.1:25565', '-SpawnBoundary', '-SkipLock'
)
$play = {
    $probe.ran = $true
    try {
        $token = ConvertTo-Json -InputObject $probe.mode -Compress
        Set-Content -LiteralPath $marker -Value $token -Encoding utf8NoBOM
        $xvfb = (Get-Command xvfb-run -ErrorAction Stop).Source
        $argsForRun = $clientArgs + @('-TimeoutSeconds', [string]$probe.clientTimeout)
        if ($probe.restart) { $argsForRun += '-SpawnBoundaryRestart' }
        & $xvfb @argsForRun | Out-Host
        $probe.exitCode = $LASTEXITCODE
    }
    catch {
        $probe.error = $_.Exception.Message
    }
    finally {
        Remove-Item -LiteralPath $marker -Force -ErrorAction SilentlyContinue
    }
    # The callback has finished; don't rerun it in the server polling loop.
    return $true
}

try {
    $clean = @{Clean=$true; Commands=@($play); TimeoutSeconds=500; MaxMemoryMB=5120}
    if ($KeepDownloads) { $clean.KeepDownloads = $true }
    & (Join-Path $PSScriptRoot 'test-server.ps1') @clean
    $serverExit = $LASTEXITCODE
    Assert-Result 'DEDICATED_SERVER_READY' $probe.ran 'fresh dedicated server reached Done before starting the client'

    $operatorsPath = Join-Path $serverDir 'ops.json'
    Assert-Result 'NON_OPERATOR_JOINED' (Test-NonOperatorJoined $serverLog $probeLog $operatorsPath) 'server confirmed the non-operator player joined'
    Assert-Result 'INSIDE_SURVIVAL_ACTIONS' $(
        Has-Marker $probeLog 'ODD_SPAWN_PROBE PASS inside placement and mining'
    ) 'server observed a real survival placement and break inside'
    Assert-Result 'OUTSIDE_SURVIVAL_ACTIONS_DENIED' $(
        Has-Marker $probeLog 'ODD_SPAWN_PROBE PASS outside placement and mining'
    ) 'server observed no placement and preserved a non-wall dirt sample outside'
    Assert-Result 'STEAM_REWARD' $(
        Has-Marker $clientLog 'ODD_SPAWN_BOUNDARY PASS steam claimed'
    ) 'the player claimed Steam Power, received the coins, and 1 chunk became 9'
    Assert-Result 'LV_REWARD' $(
        Has-Marker $clientLog 'ODD_SPAWN_BOUNDARY PASS lv claimed'
    ) 'the player claimed LV Power, received the coins, and 9 chunks became 25'
    Assert-Result 'FORMER_WALL_SURVIVAL_ACTIONS' $(
        Has-Marker $probeLog 'ODD_SPAWN_PROBE PASS former placement and mining'
    ) 'non-operator survival actions worked on the formerly walled line'
    Assert-Result 'SPAWN_PRESERVATION' $(
        (Has-Marker $probeLog 'ODD_SPAWN_PROBE PASS steam platform, boiler and void') -and
        (Has-Marker $probeLog 'ODD_SPAWN_PROBE PASS lv platform, boiler and void')
    ) 'original platform sample, real boiler and sampled void kept through Steam and LV'
    Assert-Result 'GAMEPLAY_PROBE_DONE' $(
        Has-Marker $clientLog 'ODD_SPAWN_BOUNDARY DONE'
    ) 'the client finished all gameplay checks'

    $visual = (Has-Marker $clientLog 'ODD_SPAWN_BOUNDARY READY') -and
        -not (Has-Marker $clientLog 'ODD_SPAWN_BOUNDARY VISUAL FAIL')
    $names = @('north', 'south', 'east', 'west')
    $framesDir = Join-Path $runRoot 'client/screenshots'
    $missing = @($names | Where-Object {
        -not (Test-Path -LiteralPath (Join-Path $framesDir "odd-spawn-$_.png") -PathType Leaf)
    })
    $angles = @($names | Where-Object {
        Has-Marker $clientLog "ODD_SPAWN_BOUNDARY FRAME odd-spawn-$_.png expected="
    })
    $distinct = $false
    if ($visual -and $missing.Count -eq 0 -and $angles.Count -eq 4) {
        $java = Join-Path $env:JAVA17_HOME 'bin/java'
        try {
            & $java '-Djava.awt.headless=true' (Join-Path $PSScriptRoot 'SpawnFrameDistinct.java') $framesDir
            $distinct = $LASTEXITCODE -eq 0
        } catch {
            Write-Host "Frame comparison failed: $_"
        }
    }
    Assert-Result 'SPAWN_WALL_FRAMES_SAVED' ($visual -and $distinct) (
        "visual=$visual; camera angles=$($angles.Count); distinct=$distinct; missing=$($missing -join ', ')"
    )
    Assert-Result 'CLIENT_CLEAN_EXIT' ($probe.exitCode -eq 0) "client exited $($probe.exitCode) $($probe.error)"
    Assert-Result 'DEDICATED_SERVER_CLEAN_EXIT' ($serverExit -eq 0) "test-server exited with code $serverExit"
    Copy-ProbeEvidence 'initial'
    if ($assertions -match '^FAIL ') { throw 'Initial spawn checks failed; see assertions.txt' }

    $balance = Select-String -LiteralPath $clientLog -Pattern 'ODD_SPAWN_BOUNDARY BALANCE (\d+) (\d+)' |
        Select-Object -Last 1
    $worldSave = Join-Path $serverDir 'world/level.dat'
    if (-not $balance -or -not (Test-Path -LiteralPath $worldSave -PathType Leaf)) {
        throw 'Missing first-run coin balance or saved world; restart was not verified'
    }
    $probe.mode = @(
        'odd-spawn-probe-restart-v1',
        [int]$balance.Matches[0].Groups[1].Value,
        [int]$balance.Matches[0].Groups[2].Value
    )
    $probe.restart = $true
    $probe.clientTimeout = 400
    $probe.ran = $false
    $probe.exitCode = -1
    $probe.error = ''
    # Deliberately omit -Clean and use the exact same server directory.
    & (Join-Path $PSScriptRoot 'test-server.ps1') -Commands @($play) -TimeoutSeconds 360 -MaxMemoryMB 5120
    $restartExit = $LASTEXITCODE
    Assert-Result 'RESTART_SERVER_BOUNDARY' $(
        $probe.ran -and (Has-Marker $probeLog 'ODD_SPAWN_PROBE PASS saved server boundary level 2')
    ) 'the saved world still has the LV 25-chunk server footprint'
    Assert-Result 'RESTART_NO_DUPLICATE_REWARDS' $(
        Has-Marker $clientLog 'ODD_SPAWN_BOUNDARY PERSISTED 25 chunks; repeat claims paid no coins'
    ) 'the same non-operator still has the original claimed rewards and coins'
    Assert-Result 'RESTART_CLEAN_EXITS' ($restartExit -eq 0 -and $probe.exitCode -eq 0) (
        "restart server=$restartExit, client=$($probe.exitCode) $($probe.error)"
    )
    Copy-ProbeEvidence 'restart'
    if ($assertions -match '^FAIL ') { throw 'Restart verification failed; see assertions.txt' }
}
catch {
    Write-Host "FAIL: $($_.Exception.Message)"
    Save-Results
    throw
}
