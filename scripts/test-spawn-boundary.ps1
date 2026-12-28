$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$runRoot = Join-Path $repoRoot '.run'
$evidenceDir = Join-Path $runRoot 'spawn-boundary'
$serverDir = Join-Path $runRoot 'server'
$serverLog = Join-Path $serverDir 'logs\latest.log'
$assertions = [System.Collections.Generic.List[string]]::new()
$serverProcess = $null
. (Join-Path $PSScriptRoot 'common.ps1')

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

function Start-Server {
    $powerShell = (Get-Command pwsh).Source
    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $powerShell
    $startInfo.WorkingDirectory = $repoRoot
    $startInfo.UseShellExecute = $false
    $startInfo.RedirectStandardInput = $true
    $startInfo.ArgumentList.Add('-File')
    $startInfo.ArgumentList.Add((Join-Path $PSScriptRoot 'test-server.ps1'))
    $startInfo.ArgumentList.Add('-Clean')
    $startInfo.ArgumentList.Add('-KeepAlive')
    $startInfo.ArgumentList.Add('-SkipLock')
    $startInfo.ArgumentList.Add('-MaxMemoryMB')
    $startInfo.ArgumentList.Add('5120')
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    $process.Start() | Out-Null
    return $process
}

try {
    Enter-GameLock
    $serverProcess = Start-Server
    $ready = $false
    while (-not $ready -and -not $serverProcess.HasExited) {
        Start-Sleep -Seconds 2
        $ready = (Test-Path $serverLog) -and (Select-String -Path $serverLog -Pattern 'Done \(\d' -Quiet)
    }
    Assert-Result 'DEDICATED_SERVER_READY' $ready 'fresh server reached Done and remains running'

    & (Get-Command xvfb-run).Source -a pwsh -File (Join-Path $PSScriptRoot 'test-client.ps1') `
        -PrismDir (Join-Path $repoRoot '.run/prism') -MultiplayerAddress '127.0.0.1:25565' -SpawnBoundary -SkipLock
    Assert-Result 'SURVIVAL_CLIENT_CONNECTED' ($LASTEXITCODE -eq 0) 'offline client connected to the dedicated server'

    $joined = Select-String -Path $serverLog -Pattern 'OddTester joined the game' -Quiet
    $operatorsPath = Join-Path $serverDir 'ops.json'
    $operators = if (Test-Path $operatorsPath) { @(Get-Content $operatorsPath -Raw | ConvertFrom-Json) } else { @() }
    $notOperator = -not ($operators | Where-Object { $_.name -eq 'OddTester' })
    Assert-Result 'NON_OPERATOR_JOINED' ($joined -and $notOperator) `
        'server log confirms the offline survival player joined and ops.json does not grant operator status'

    $serverProcess.StandardInput.WriteLine('stop')
    $serverProcess.WaitForExit()
    Assert-Result 'DEDICATED_SERVER_CLEAN_EXIT' ($serverProcess.ExitCode -eq 0) "test-server exited with code $($serverProcess.ExitCode)"
}
catch {
    Write-Host "FAIL: $($_.Exception.Message)"
    Save-Results
    throw
}
finally {
    if ($serverProcess -and -not $serverProcess.HasExited) {
        $serverProcess.StandardInput.WriteLine('stop')
        $serverProcess.WaitForExit()
    }
}
