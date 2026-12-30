# Linux hosted runner only; a distinct disposable checkout for each build.
param(
    [Parameter(Mandatory)][string]$PrismDir,
    [ValidateSet('partial','control')][string]$Case = 'partial'
)
$ErrorActionPreference = 'Stop'
if (-not $IsLinux) { throw 'Hosted Linux only; never run against local saves' }
$source = Split-Path -Parent $PSScriptRoot
$protected = '483642e89857db8c7eb508dbbd387c63b6d62c7e'
$feature = (git -C $source rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Feature checkout is not a git repository' }
git -C $source merge-base --is-ancestor $protected $feature
if ($LASTEXITCODE -ne 0) { throw 'Missing exact old protected commit or ancestry' }
$root = Join-Path ([IO.Path]::GetTempPath()) ('odd-legacy-' + [guid]::NewGuid())
$evidence = Join-Path $source ".run/spawn-boundary/legacy-$Case"
if (Test-Path $evidence) { throw 'Evidence already exists; use fresh hosted job' }
New-Item -ItemType Directory -Force $root,$evidence | Out-Null
$fixture = Join-Path $PSScriptRoot 'test-legacy'
function Prepare-Checkout([string]$Name,[string]$Revision) {
    $dir = Join-Path $root $Name
    git -C $source worktree add --detach $dir $Revision | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Could not create disposable checkout' }
    Copy-Item (Join-Path $source 'manual-mods/*.jar') (Join-Path $dir 'manual-mods')
    $client = Join-Path $dir 'scripts/test-client'
    $server = Join-Path $dir 'scripts/test-kubejs'
    New-Item -ItemType Directory -Force $client,$server | Out-Null
    # The old pack predates the multiplayer client test driver. Use only
    # the candidate's test runner (not its pack files) for both builds.
    Copy-Item (Join-Path $source 'scripts/test-client.ps1') (Join-Path $dir 'scripts/test-client.ps1')
    # In the disposable checkout only, select the legacy driver, not the fresh driver.
    Get-ChildItem -LiteralPath $client -Filter 'spawn_boundary*.js' |
        Remove-Item -Force
    Copy-Item (Join-Path $source 'scripts/test-client/spawn_boundary_reward_selection.js') $client
    Copy-Item (Join-Path $fixture 'client.js') (Join-Path $client 'spawn_boundary_legacy.js')
    Get-ChildItem -LiteralPath $server -Filter 'zz_spawn_probe*.js' |
        Remove-Item -Force
    Copy-Item (Join-Path $fixture 'server.js') (Join-Path $server 'zz_legacy_probe.js')
    return $dir
}
function Read-Claims([string]$World,[string]$Phase,[bool]$Bronze,[bool]$Steel) {
    $dir = Join-Path $World 'ftbquests'
    $files = @(Get-ChildItem -LiteralPath $dir -Filter '*.snbt' -File)
    if (-not $files.Count) { throw 'No saved native FTB team files' }
    $target = Join-Path $evidence $Phase
    New-Item -ItemType Directory -Force $target | Out-Null
    $files | Copy-Item -Destination $target
    $matches = @()
    foreach ($f in $files) {
        $raw = Get-Content -LiteralPath $f.FullName -Raw
        $claimed = [regex]::Match($raw,'(?s)"?claimed_rewards"?\s*:\s*\{([^{}]*)\}').Groups[1].Value
        $keys = @{}
        foreach ($reward in @('4B5BF7EF56706E00','5FDB99BF4AC46050')) {
            $pattern = '"?00000000000000000000000000000000:' + $reward + '"?\s*:\s*([1-9][0-9]*)[lL]'
            $keys[$reward] = [regex]::Match($claimed,$pattern,'IgnoreCase').Groups[1].Value
        }
        if ($keys['4B5BF7EF56706E00'] -or $keys['5FDB99BF4AC46050']) {
            $matches += [pscustomobject]@{team=$f.Name; bronze=$keys['4B5BF7EF56706E00']; steel=$keys['5FDB99BF4AC46050']}
        }
    }
    if (-not $Bronze -and -not $Steel -and -not $matches.Count) { return }
    if ($matches.Count -ne 1 -or [bool]$matches[0].bronze -ne $Bronze -or [bool]$matches[0].steel -ne $Steel) {
        throw 'Saved native claim timestamps do not match expected team fixture'
    }
    return $matches[0]
}
function Run-Phase([string]$Dir,[string]$Mode,[object[]]$Sample,[bool]$Clean) {
    $server = Join-Path $Dir '.run/server'
    $log = Join-Path $server 'logs/kubejs/server.log'
    $clientExit = @{code=-1}
    $parameters = @{TimeoutSeconds=600; MaxMemoryMB=5120; Clean=$Clean}
    $play = {
        $token = ConvertTo-Json -InputObject (@($Mode) + $Sample) -Compress
        Set-Content -LiteralPath (Join-Path $server 'odd-legacy.json') -Value $token -Encoding utf8NoBOM
        & xvfb-run -a pwsh -File (Join-Path $Dir 'scripts/test-client.ps1') -PrismDir $PrismDir -MultiplayerAddress '127.0.0.1:25565' -SpawnBoundary -SpawnBoundaryRestart -SkipLock -TimeoutSeconds 500 | Out-Host
        $clientExit.code = $LASTEXITCODE
        return $true
    }.GetNewClosure()
    $phase = Join-Path $evidence $Mode
    New-Item -ItemType Directory -Force $phase | Out-Null
    try {
        # Existing protected test-server calls the real client then shuts down.
        & (Join-Path $Dir 'scripts/test-server.ps1') @parameters -Commands @($play)
        if ($LASTEXITCODE -ne 0 -or $clientExit.code -ne 0) { throw "Boot/client failed: $Mode" }
        if (-not (Select-String -LiteralPath $log -SimpleMatch "ODD_LEGACY PASS $Mode" -Quiet)) {
            throw "Missing authoritative proof: $Mode"
        }
    } finally {
        # Save evidence on failure as well, even if a game never started.
        $logs = @{
            'server.log' = $log
            'latest.log' = Join-Path $server 'logs/latest.log'
            'client.log' = Join-Path $Dir '.run/client/logs/kubejs/client.log'
            'client-stdout.txt' = Join-Path $Dir '.run/client/stdout.txt'
            'client-stderr.txt' = Join-Path $Dir '.run/client/stderr.txt'
        }
        foreach ($name in $logs.Keys) {
            if (Test-Path -LiteralPath $logs[$name] -PathType Leaf) {
                Copy-Item -LiteralPath $logs[$name] -Destination (Join-Path $phase $name)
            }
        }
    }
}
$old = Prepare-Checkout 'old' $protected
$new = Prepare-Checkout 'new' $feature
Run-Phase $old "old-$Case" @() $true
$oldWorld = Join-Path $old '.run/server/world'
$partial = $Case -eq 'partial'
$oldClaims = Read-Claims $oldWorld "old-$Case" $partial $false
$sample = @()
if ($partial) {
    $line = Select-String -LiteralPath (Join-Path $evidence 'old-partial/server.log') -Pattern 'ODD_LEGACY SAMPLE (-?\d+) (-?\d+) (-?\d+)' | Select-Object -Last 1
    if (-not $line) { throw 'No saved inner-line sample' }
    $sample = @(1..3 | ForEach-Object { [int]$line.Matches[0].Groups[$_].Value })
}
$newServer = Join-Path $new '.run/server'
New-Item -ItemType Directory -Force $newServer | Out-Null
Copy-Item -LiteralPath $oldWorld -Destination $newServer -Recurse
$newWorld = Join-Path $newServer 'world'
Run-Phase $new "new-$Case" $sample $false
$newClaims = Read-Claims $newWorld "new-$Case" $partial $partial
if ($partial) {
    if ($oldClaims.team -ne $newClaims.team -or $oldClaims.bronze -ne $newClaims.bronze) {
        throw 'Old native bronze claim was rewritten after upgrade'
    }
    Run-Phase $new 'restart' $sample $false
    $restart = Read-Claims $newWorld 'restart' $true $true
    if ($newClaims.team -ne $restart.team -or $newClaims.bronze -ne $restart.bronze -or $newClaims.steel -ne $restart.steel) {
        throw 'Native claim timestamps changed after restart/replay'
    }
}
Write-Host "PASS legacy $Case (single non-op participant); raw logs and team files: $evidence"
