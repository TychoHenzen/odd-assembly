# Disposable focused EV factory callback or shop integration, not the full manual progression route.
param(
    [ValidateSet('complete','pending','locked','shop')][string]$Mode = 'complete',
    [int]$ServerMemoryMB = 3072, [int]$ClientMemoryMB = 4096,
    [int]$Port = 35665,
    [string]$PrismDir = (Join-Path $env:APPDATA 'PrismLauncher')
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$server = Join-Path $root '.run/server'
$evidence = Join-Path $root '.run/ev-player-evidence'
$marker = Join-Path $server 'odd-ev-player-probe.json'
$clientRunner = Join-Path $PSScriptRoot 'test-client.ps1'
$serverRunner = Join-Path $PSScriptRoot 'test-server.ps1'
$pwsh = (Get-Command pwsh).Source
New-Item -ItemType Directory -Force $evidence | Out-Null

function Save-ClientEvidence([string]$Phase) {
    $target = Join-Path $evidence $Phase
    New-Item -ItemType Directory -Force $target | Out-Null
    foreach ($pair in @(
        @('.run/server/logs/latest.log','server-latest.log'),
        @('.run/server/logs/kubejs/server.log','server-kubejs.log'),
        @('.run/client/logs/latest.log','client-latest.log'),
        @('.run/client/logs/kubejs/client.log','client-kubejs.log')
    )) {
        $path = Join-Path $root $pair[0]
        if (Test-Path $path) { Copy-Item -LiteralPath $path -Destination (Join-Path $target $pair[1]) }
    }
}

function Invoke-EvClient([string]$Phase,[string]$Name,[string]$Expected) {
    Set-Content -LiteralPath $marker -Value (ConvertTo-Json -InputObject $Phase -Compress) -Encoding utf8NoBOM
    try {
        $arguments = @('-NoProfile','-File',$clientRunner,'-PrismDir',$PrismDir,'-MultiplayerAddress',"127.0.0.1:$Port",
            '-SkipLock','-EvFactory','-OfflinePlayerName',$Name,'-MaxMemoryMB',$ClientMemoryMB,'-TimeoutSeconds',600)
        & $pwsh @arguments | Out-Host
        $code = $LASTEXITCODE
        Save-ClientEvidence $Phase
        $clientLog = Join-Path $evidence "$Phase/client-kubejs.log"
        if ($code -ne 0 -or !(Test-Path $clientLog) -or
            !(Select-String -Path $clientLog -SimpleMatch "ODD_EV_PLAYER DONE $Expected" -Quiet)) {
            throw "Actual player phase $Phase failed (exit $code)"
        }
    } finally { Remove-Item -LiteralPath $marker -ErrorAction SilentlyContinue }
}

$phaseState = @{ok=$false;error=""}
$initial = {
    try {
        $expected = switch ($Mode) {
            'pending' { 'PENDING_NATIVE_BANK_NO_CREDIT' }
            'shop' { 'SHOP_PAID_AND_FACTORY_ELIGIBLE' }
            default { 'ACTUAL_OWNER_CREDIT' }
        }
        Invoke-EvClient $Mode 'OddTester' $expected
        if ($Mode -eq 'shop') { Invoke-EvClient 'shop_visitor' 'OddVisitor' 'SHOP_VISITOR_ZERO' }
        else { Invoke-EvClient 'visitor' 'OddVisitor' 'VISITOR_ZERO' }
        $phaseState.ok = $true
    } catch { $phaseState.error = $_.Exception.Message }
    return $true
}
$restart = {
    try {
        $phase = switch ($Mode) {
            'shop' { 'shop_restart' }
            'pending' { 'restart_pending' }
            default { 'restart_complete' }
        }
        $expected = switch ($Mode) {
            'shop' { 'SHOP_RESTART_PERSISTED' }
            'pending' { 'PENDING_EARNED_RESTART_CREDIT' }
            default { 'RESTART_PERSISTED' }
        }
        Invoke-EvClient $phase 'OddTester' $expected
        $phaseState.ok = $true
    } catch { $phaseState.error = $_.Exception.Message }
    return $true
}
foreach ($phase in @($initial,$restart)) {
    $phaseState.ok = $false
    $phaseState.error = ''
    # Fresh disposable world supplied by supervisor. Never -Clean here: keep loopback properties and same-world restart.
    & $serverRunner -Commands @($phase) -TimeoutSeconds 500 -MaxMemoryMB $ServerMemoryMB
    if ($LASTEXITCODE -ne 0 -or !$phaseState.ok) { throw "EV player integration failed: $($phaseState.error)" }
}
Write-Host "PASS: actual non-op owner/visitor and same-world $Mode restart"
