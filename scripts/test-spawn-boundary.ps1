$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$runRoot = Join-Path $repoRoot '.run'
$evidenceDir = Join-Path $runRoot 'spawn-boundary'
$serverDir = Join-Path $runRoot 'server'
$serverLog = Join-Path $serverDir 'logs\latest.log'
$assertions = [System.Collections.Generic.List[string]]::new()

New-Item -ItemType Directory -Force $evidenceDir | Out-Null
Remove-Item (Join-Path $evidenceDir '*') -Force -ErrorAction SilentlyContinue

function Save-Results {
    $path = Join-Path $evidenceDir 'assertions.txt'
    [System.IO.File]::WriteAllLines($path, $assertions, [System.Text.UTF8Encoding]::new($false))
}

function Assert-Result([string]$Name, [bool]$Passed, [string]$Details) {
    $state = if ($Passed) { 'PASS' } else { 'FAIL' }
    $line = "$state $Name - $Details"
    $assertions.Add($line)
    Write-Host $line
    Save-Results
    if (-not $Passed) { throw $line }
}

# Keep the server process under the protected harness. Fixture commands
# set FTB quest completion only; the player's real reward click grants
# the coins and moves the walls.
$clientLog = Join-Path $runRoot 'client/logs/kubejs/client.log'
$probe = @{ process = $null; error = '' }
$waitFor = {
    param([string]$Marker)
    if (-not $probe.process -or $probe.process.HasExited) { return $true }
    return (Test-Path $clientLog) -and (Select-String -Path $clientLog -SimpleMatch $Marker -Quiet)
}
$startClient = {
    try {
        Remove-Item -LiteralPath $clientLog -Force -ErrorAction SilentlyContinue
        $start = [System.Diagnostics.ProcessStartInfo]::new()
        $start.FileName = (Get-Command xvfb-run -ErrorAction Stop).Source
        $start.UseShellExecute = $false
        $start.WorkingDirectory = $repoRoot
        $arguments = @(
            '-a', 'pwsh', '-File', (Join-Path $PSScriptRoot 'test-client.ps1')
            '-PrismDir', (Join-Path $repoRoot '.run/prism')
            '-MultiplayerAddress', '127.0.0.1:25565', '-SpawnBoundary', '-SkipLock'
        )
        foreach ($argument in $arguments) { $start.ArgumentList.Add($argument) }
        $probe.process = [System.Diagnostics.Process]::Start($start)
    }
    catch {
        $probe.error = $_.Exception.Message
    }
    return $true
}
$commands = @(
    $startClient
    { & $waitFor 'ODD_SPAWN_BOUNDARY READY' }
    'ftbquests change_progress OddTester complete 7EBF0F45DD8AC3F1'
    { & $waitFor 'ODD_SPAWN_BOUNDARY PASS steam claimed' }
    'ftbquests change_progress OddTester complete 63AAA4E5929974CF'
    { -not $probe.process -or $probe.process.HasExited }
)

try {
    & (Join-Path $PSScriptRoot 'test-server.ps1') -Clean -Commands $commands -CommandSeconds 0 -WaitSeconds 720 -MaxMemoryMB 5120
    $serverExit = $LASTEXITCODE
    Assert-Result 'DEDICATED_SERVER_READY' ($null -ne $probe.process) "fresh server started a client $($probe.error)"
    Assert-Result 'SURVIVAL_CLIENT_EXIT' $probe.process.HasExited 'the client finished before server shutdown'

    $joined = Select-String -Path $serverLog -Pattern 'OddTester joined the game' -Quiet
    $operatorsPath = Join-Path $serverDir 'ops.json'
    $operators = if (Test-Path $operatorsPath) { @(Get-Content $operatorsPath -Raw | ConvertFrom-Json) } else { @() }
    $notOperator = -not ($operators | Where-Object { $_.name -eq 'OddTester' })
    Assert-Result 'NON_OPERATOR_JOINED' ($joined -and $notOperator) 'server confirmed the non-operator player joined'
    Assert-Result 'SPAWN_WALL_FRAMES_SAVED' $(
        Select-String -Path $clientLog -SimpleMatch 'ODD_SPAWN_BOUNDARY READY' -Quiet
    ) 'sampled all four starting walls and captured four frames'
    Assert-Result 'STEAM_REWARD' $(
        Select-String -Path $clientLog -SimpleMatch 'ODD_SPAWN_BOUNDARY PASS steam claimed' -Quiet
    ) 'the player claimed Steam Power, received the coins, and 1 chunk became 9'
    Assert-Result 'LV_REWARD' $(
        Select-String -Path $clientLog -SimpleMatch 'ODD_SPAWN_BOUNDARY PASS lv claimed' -Quiet
    ) 'the player claimed LV Power, received the coins, and 9 chunks became 25'
    Assert-Result 'PLAYER_PROBE_PASSED' ($probe.process.ExitCode -eq 0) "client exited with code $($probe.process.ExitCode)"
    Assert-Result 'DEDICATED_SERVER_CLEAN_EXIT' ($serverExit -eq 0) "test-server exited with code $serverExit"
}
catch {
    Write-Host "FAIL: $($_.Exception.Message)"
    Save-Results
    throw
}
finally {
    if ($probe.process -and -not $probe.process.HasExited) {
        $probe.process.Kill($true)
        $probe.process.WaitForExit()
    }
}
