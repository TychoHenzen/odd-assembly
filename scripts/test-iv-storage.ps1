# Explicit IV storage test only. Run in an isolated candidate checkout under the
# owned test-server supervisor; never point this at a player instance or save.
# The owned supervisor pre-seeds a fresh skyblock world and loopback properties.
param([switch]$Disposable, [int]$Port = 35665, [int]$MaxMemoryMB = 6144, [int]$WaitSeconds = 420)
$ErrorActionPreference = 'Stop'
if (-not $Disposable) { throw 'IV timing test requires an owned disposable checkout and world' }
$root = Split-Path -Parent $PSScriptRoot
$server = Join-Path $root '.run/server'
$properties = Join-Path $server 'server.properties'
$logPath = Join-Path $server 'logs/latest.log'

function Require-Property([string]$Name, [string]$Value) {
    $key = [regex]::Escape($Name)
    $lines = @(Get-Content -LiteralPath $properties | Where-Object { $_ -match "^\s*$key\s*[:=]" })
    if ($lines.Count -ne 1 -or $lines[0] -notmatch "^\s*$key\s*[:=]\s*$Value\s*$") {
        throw "Disposable server must have exactly one valid $Name"
    }
}
if (-not (Test-Path -LiteralPath $properties -PathType Leaf)) { throw 'Pre-seed owned loopback server properties first' }
Require-Property 'server-ip' '127\.0\.0\.1'
Require-Property 'server-port' ([regex]::Escape([string]$Port))
Require-Property 'level-type' 'skyblockbuilder\\?:skyblock'

$commands = @('forceload add 0 0', 'odd_test_iv_storage', {
    (Test-Path -LiteralPath $logPath) -and
        (Select-String -Path $logPath -Pattern 'ODD_IV_STORAGE (DONE|FAIL)' -Quiet)
}, 'forceload remove 0 0')
& (Join-Path $PSScriptRoot 'test-server.ps1') -Commands $commands -CommandSeconds 1 `
    -WaitSeconds $WaitSeconds -MaxMemoryMB $MaxMemoryMB
if ($LASTEXITCODE -ne 0) { exit 1 }

$evidence = @(Get-Content -LiteralPath $logPath | Where-Object { $_ -match 'ODD_IV_STORAGE ' })
$evidence | ForEach-Object { Write-Host $_ }
$required = @(
    'BEGIN', 'SERIALIZER_CONTROL 37 PRODUCTION 60 unregistered',
    'ZERO_ALTERNATORS 40 ticks valid_recipe no_progress no_consumption',
    'MANUAL_PRE_FINAL 1187/1188 output=empty',
    'MANUAL_CRAFTED consumed64k=3 substrate=1 output=1 ticks=1188',
    'AUTO_SAVED selected=0 above_chest=3+1 grid=empty', 'AUTO_PULLED 3+1 native_FE above_chest=empty',
    'AUTO_PRE_FINAL 1187/1188 output=empty',
    'AUTO_CRAFTED consumed64k=3 substrate=1 output=1 ticks=1188', 'DONE'
)
if ($evidence -match 'ODD_IV_STORAGE FAIL') { throw 'IV storage native fixture failed' }
if ($evidence.Count -ne $required.Count) { throw 'IV native marker count differs' }
for ($i = 0; $i -lt $required.Count; $i++) {
    $pattern = [regex]::Escape("ODD_IV_STORAGE $($required[$i])") + '$'
    if ($evidence[$i] -notmatch $pattern) { throw "Missing or out-of-order IV marker: $($required[$i])" }
}
Write-Host 'PASS: actual IV manual timing and powered automatic native storage crafting'
