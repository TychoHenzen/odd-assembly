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
        $xvfb = (Get-Command xvfb-run -ErrorAction Stop).Source
        & $xvfb @clientArgs | Out-Host
        $probe.exitCode = $LASTEXITCODE
    }
    catch {
        $probe.error = $_.Exception.Message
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
    Assert-Result 'SPAWN_WALL_FRAMES_SAVED' ($probe.exitCode -eq 0) "four wall frames (exit $($probe.exitCode)) $($probe.error)"
    Assert-Result 'DEDICATED_SERVER_CLEAN_EXIT' ($serverExit -eq 0) "test-server exited with code $serverExit"
}
catch {
    Write-Host "FAIL: $($_.Exception.Message)"
    Save-Results
    throw
}
