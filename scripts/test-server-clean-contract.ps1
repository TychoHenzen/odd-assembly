$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'test-server-clean.ps1')
$root = Join-Path ([IO.Path]::GetTempPath()) ('odd-clean-test-' + [Guid]::NewGuid().ToString('N'))
try {
    $server = Join-Path $root '.run/server'
    foreach ($name in @('libraries/net','mods','world/playerdata','logs','config','kubejs')) {
        New-Item -ItemType Directory -Force (Join-Path $server $name) | Out-Null
    }
    foreach ($name in @('libraries/net/forge.jar','mods/cached.jar','packwiz.json','world/playerdata/owner.dat',
                        'ops.json','server.properties','logs/old.log','kubejs/test.js','config/prior.cfg')) {
        Set-Content -LiteralPath (Join-Path $server $name) -Value $name
    }
    $actual = @((Get-ServerCleanupPlan $root).Name | Sort-Object)
    $expected = @('config','kubejs','logs','ops.json','server.properties','world')
    if (Compare-Object $actual $expected) { throw 'Cleanup plan did not preserve exactly the download cache' }
    if (-not (Test-Path -LiteralPath (Join-Path $server 'world/playerdata/owner.dat'))) {
        throw 'Planning must not delete files'
    }
    Clear-ServerState $root
    $remaining = @((Get-ChildItem -LiteralPath $server -Force).Name | Sort-Object)
    if (Compare-Object $remaining @('libraries','mods','packwiz.json')) { throw 'Fresh server retained prior state' }
    foreach ($name in @('libraries/net/forge.jar','mods/cached.jar','packwiz.json')) {
        if ((Get-Content -LiteralPath (Join-Path $server $name)) -cne $name) { throw 'Downloaded cache changed' }
    }
    $old = $env:GITHUB_ACTIONS
    try {
        $env:GITHUB_ACTIONS = ''
        $denied = $false
        try { Reset-TestServer $root -KeepDownloads } catch { $denied = $true }
        if (-not $denied) { throw 'Non-hosted cleanup unexpectedly accepted' }
    } finally { $env:GITHUB_ACTIONS = $old }
    Write-Host 'PASS: fresh server cleanup plans no old world, config, logs or player data; preserves downloads only'
}
finally {
    if ((Test-Path -LiteralPath $root) -and (Split-Path -Leaf $root) -match '^odd-clean-test-[0-9a-f]{32}$' -and
        (Resolve-Path -LiteralPath (Split-Path -Parent $root)).Path -ceq (Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).Path) {
        Remove-Item -LiteralPath $root -Recurse -Force
    }
}
