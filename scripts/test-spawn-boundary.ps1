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

function Assert-Result([string]$Name, [bool]$Passed, [string]$Details) {
    $state = if ($Passed) { 'PASS' } else { 'FAIL' }
    $line = "$state $Name - $Details"
    $assertions.Add($line)
    Write-Host $line
    Save-Results

}

# test-server owns the game lock and invokes its command probe only after
# the dedicated server reaches Done. Capture launch failures so the server
# is allowed to finish its shutdown path.
$probe = @{ ran = $false; exitCode = -1; error = '' }
$clientArgs = @(
    '-a', 'pwsh', '-File', (Join-Path $PSScriptRoot 'test-client.ps1')
    '-PrismDir', (Join-Path $repoRoot '.run/prism')
    '-MultiplayerAddress', '127.0.0.1:25565', '-SpawnBoundary', '-SkipLock'
)
$play = {
    $probe.ran = $true
    try {
        $token = ConvertTo-Json -InputObject 'odd-spawn-probe-v1' -Compress
        Set-Content -LiteralPath $marker -Value $token -Encoding utf8NoBOM
        $xvfb = (Get-Command xvfb-run -ErrorAction Stop).Source
        & $xvfb @clientArgs | Out-Host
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
    & (Join-Path $PSScriptRoot 'test-server.ps1') -Clean -Commands @($play) -MaxMemoryMB 5120
    $serverExit = $LASTEXITCODE
    Assert-Result 'DEDICATED_SERVER_READY' $probe.ran 'fresh dedicated server reached Done before starting the client'

    $joined = Select-String -Path $serverLog -Pattern 'OddTester joined the game' -Quiet
    $operatorsPath = Join-Path $serverDir 'ops.json'
    $operators = if (Test-Path $operatorsPath) { @(Get-Content $operatorsPath -Raw | ConvertFrom-Json) } else { @() }
    $notOperator = -not ($operators | Where-Object { $_.name -eq 'OddTester' })
    Assert-Result 'NON_OPERATOR_JOINED' ($joined -and $notOperator) 'server confirmed the non-operator player joined'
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
    $missing = @($names | Where-Object {
        $path = Join-Path $runRoot "client/screenshots/odd-spawn-$_.png"
        -not (Test-Path -LiteralPath $path -PathType Leaf)
    })
    Assert-Result 'SPAWN_WALL_FRAMES_SAVED' ($visual -and $missing.Count -eq 0) (
        "visual marker=$visual; missing frames: $($missing -join ', ')"
    )
    Assert-Result 'CLIENT_CLEAN_EXIT' ($probe.exitCode -eq 0) "client exited $($probe.exitCode) $($probe.error)"
    Assert-Result 'DEDICATED_SERVER_CLEAN_EXIT' ($serverExit -eq 0) "test-server exited with code $serverExit"
    if ($assertions -match '^FAIL ') { throw 'Dedicated spawn verification failed; see assertions.txt' }
}
catch {
    Write-Host "FAIL: $($_.Exception.Message)"
    Save-Results
    throw
}
