# Verification-only: fail closed on three distinct actual server markers.
. (Join-Path $PSScriptRoot 'common.ps1')
$log = Join-Path $RepoRoot '.run/server/logs/latest.log'
$done = { (Test-Path $log) -and (Select-String -Path $log -Pattern 'ODD_CREATE_POWER (FAILED|PASS disconnected-stops-load)' -Quiet) }
& (Join-Path $PSScriptRoot 'test-server.ps1') -Commands @('odd_test_create_power', $done) -WaitSeconds 180 -CommandSeconds 1 -MaxMemoryMB 5120
if ($LASTEXITCODE -ne 0) { throw 'Create-power server failed' }
$text = Get-Content -Raw -LiteralPath $log
if ($text -match 'ODD_CREATE_POWER FAILED') { throw 'Create-power fixture failed; see server log' }
foreach ($marker in @('no-starter-power','steam-cable-motor-press','disconnected-stops-load')) {
    if ($text -notmatch ('ODD_CREATE_POWER PASS ' + [regex]::Escape($marker))) { throw "Missing Create-power marker: $marker" }
}
Write-Host 'PASS real GregTech steam turbine and cable power Create press, then disconnect stops it'
