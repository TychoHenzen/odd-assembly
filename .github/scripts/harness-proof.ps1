param(
    [ValidateSet('coordinate','owner','waiter')][string]$Mode = 'coordinate',
    [string]$Evidence = '',
    [string]$Marker = ''
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location $root
$server = Join-Path $root '.run/server'
$runner = Join-Path $root 'scripts/test-server.ps1'
$log = Join-Path $server 'logs/latest.log'
$fixture = Join-Path $root 'scripts/test-kubejs/zz_dump_items.js'

function Assert-Delay([string]$Text) {
    $begin = [regex]::Matches($Text, 'ODD_SLOW_PREVIEW_BEGIN (\d+)')
    $end = [regex]::Matches($Text, 'ODD_SLOW_PREVIEW_END (\d+)')
    if ($begin.Count -ne 1 -or $end.Count -ne 1) { throw 'Expected exactly one real delayed preview per boot' }
    $elapsed = [int64]$end[0].Groups[1].Value - [int64]$begin[0].Groups[1].Value
    if ($elapsed -lt 65000 -or $elapsed -gt 180000) { throw "Preview delay outside range: $elapsed ms" }
    return $elapsed
}

function Assert-Result([int]$Code, [string]$Output, [string]$MarkerText, [string]$GameLog) {
    if ($Code -ne 0 -or $Output -notmatch '(?m)^PASS: server reached Done' -or
        $Output -match '(?m)^FAIL:|BUSY:') { throw "Native test-server failed, exit $Code" }
    if ($GameLog -notmatch [regex]::Escape($MarkerText)) { throw "Missing healthy native command marker $MarkerText" }
}

function Assert-WaitSeconds([double]$Seconds) {
    if ($Seconds -le 360) { throw "Actual wait did not exceed six minutes: $Seconds seconds" }
}

function Assert-OwnerPids([int]$OwnerPid, [int[]]$Observed, [bool]$OwnerExited) {
    if ($Observed.Count -gt 1 -or (-not $OwnerExited -and @($Observed | Where-Object { $_ -ne $OwnerPid }).Count)) {
        throw "Unexpected simultaneous/different JVM before owner released: $Observed"
    }
}

function TailContains([string]$Path, [string]$Needle) {
    return (Test-Path $Path) -and (Select-String -LiteralPath $Path -SimpleMatch $Needle -Quiet)
}

function Hold-WhenHealthy([string]$Needle) {
    # The runner can see Done before the slow loaded-event tick releases
    # queued console commands. Start the hold only after the actual command
    # marker appears in the live server log, not when it was sent.
    if (-not (TailContains $log $Needle)) { return $false }
    $start = Get-Date -Format o
    Start-Sleep -Seconds 420
    $finish = Get-Date -Format o
    "Healthy marker observed at $start; hold finished at $finish" |
        Set-Content (Join-Path $Evidence 'healthy-hold.txt')
    return $true
}

function Snapshot-WhenMarker([string]$Name, [string]$Needle) {
    if (-not (TailContains $log $Needle)) { return $false }
    # Called by the actual server runner's last scriptblock, before it stops its
    # JVM or gives up the mutex; the next test cannot overwrite these files.
    try {
        Snapshot $Name | Out-Null
        Get-Date -Format o | Set-Content (Join-Path $Evidence "$Name/snapshot-before-release.txt")
    }
    catch {
        # Let the real server runner stop its JVM normally; the child wrapper
        # and coordinator still fail because the completion marker is absent.
        $out = Join-Path $Evidence $Name
        New-Item -ItemType Directory -Force $out | Out-Null
        $_ | Out-String | Set-Content (Join-Path $out 'snapshot-error.txt')
    }
    return $true
}

function Snapshot([string]$Name) {
    $out = Join-Path $Evidence $Name
    New-Item -ItemType Directory -Force $out | Out-Null
    foreach ($rel in @('logs/latest.log','logs/kubejs/server.log','server.properties','world/level.dat','kubejs/exported')) {
        $path = Join-Path $server $rel
        if (-not (Test-Path $path)) { throw "Missing $Name evidence: $rel" }
        Copy-Item -LiteralPath $path -Destination $out -Recurse
    }
    $crashes = @(Get-ChildItem (Join-Path $server 'crash-reports') -File -ErrorAction SilentlyContinue)
    if ($crashes.Count) { Copy-Item $crashes.FullName -Destination $out; throw "$Name had crash reports" }
    foreach ($exportName in @('item_ids','block_ids','fluid_ids','item_tags','block_tags','fluid_tags','recipe_type_ids','recipes','removed_recipe_ids','gt_machines')) {
        $file = Join-Path $out "exported/$exportName.json"
        if (-not (Test-Path $file) -or (Get-Item $file).Length -lt 10) { throw "$Name missing actual export $file" }
    }
    $props = Get-Content (Join-Path $out 'server.properties')
    if (@($props | Where-Object { $_ -match '^\s*max-tick-time\s*[:=]' }).Count -ne 1 -or
        $props -notcontains 'max-tick-time=300000') { throw "$Name watchdog not exactly 300000" }
    $time = Assert-Delay (Get-Content (Join-Path $out 'server.log') -Raw)
    "ODD_SLOW_PREVIEW_MS $Name $time" | Tee-Object -FilePath (Join-Path $out 'delay.txt')
}

if ($Mode -eq 'owner') {
    # GitHub restores only libraries/mods, never world data. Keep those downloads
    # rather than making a fresh world depend on an unnecessary Forge re-download.
    if (Test-Path (Join-Path $server 'world')) { throw 'Fresh canary world unexpectedly exists before first boot' }
    & $runner -MaxMemoryMB 5120 -TimeoutSeconds 900 -WaitSeconds 540 -CommandSeconds 1 -Commands @(
        'scoreboard objectives add oddproof dummy',
        "scoreboard players set $Marker oddproof 1777",
        "say ODD_LOCK_HEALTHY_START_$Marker",
        { Hold-WhenHealthy "ODD_LOCK_HEALTHY_START_$Marker" },
        "say ODD_LOCK_HEALTHY_END_$Marker",
        'save-all flush',
        { Snapshot-WhenMarker 'fresh' "ODD_LOCK_HEALTHY_END_$Marker" })
    $code = $LASTEXITCODE
    if ($code -ne 0) { exit $code }
    if (-not (Test-Path (Join-Path $Evidence 'fresh/snapshot-before-release.txt'))) { throw 'Fresh snapshot was not captured before release' }
    Write-Output "ODD_OWNER_SNAPSHOT_COMPLETE_$Marker"
    exit 0
}

if ($Mode -eq 'waiter') {
    & $runner -MaxMemoryMB 5120 -TimeoutSeconds 900 -CommandSeconds 1 -Commands @(
        "execute if score $Marker oddproof matches 1777 run say ODD_LOCK_REUSED_$Marker",
        { Snapshot-WhenMarker 'reused' "ODD_LOCK_REUSED_$Marker" })
    $code = $LASTEXITCODE
    if ($code -ne 0) { exit $code }
    if (-not (Test-Path (Join-Path $Evidence 'reused/snapshot-before-release.txt'))) { throw 'Reused snapshot was not captured before release' }
    Write-Output "ODD_WAITER_SNAPSHOT_COMPLETE_$Marker"
    exit 0
}

function Start-Child([string]$Name) {
    $out = Join-Path $Evidence "$Name.stdout.txt"
    $err = Join-Path $Evidence "$Name.stderr.txt"
    return Start-Process pwsh -PassThru -RedirectStandardOutput $out -RedirectStandardError $err -ArgumentList @(
        '-NoProfile','-File',$PSCommandPath,'-Mode',$Name,'-Evidence',$Evidence,'-Marker',$Marker)
}

function Wait-Marker([Diagnostics.Process]$Child, [string]$Path, [string]$Needle, [int]$Seconds) {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not $Child.HasExited -and $timer.Elapsed.TotalSeconds -lt $Seconds) {
        if (TailContains $Path $Needle) { return }
        Start-Sleep -Seconds 1
        $Child.Refresh()
    }
    throw "Timeout or early exit waiting for $Needle"
}

function ServerPids {
    # This job owns its runner; only a Minecraft dedicated server's actual java argv matches.
    @(& /usr/bin/ps -eo pid,args | Where-Object { $_ -match '^\s*(\d+)\s+\S*java\s+.*\bnogui\b' } |
        ForEach-Object { [int]([regex]::Match($_,'^\s*(\d+)').Groups[1].Value) })
}

$Evidence = Join-Path $root '.run/harness-proof-evidence'
New-Item -ItemType Directory -Force $Evidence | Out-Null
$expectedBase = '968f37fd04a9328798673287afc9f67517878075'
$startedHead = git rev-parse HEAD
"Canonical=$expectedBase canary=$startedHead time=$(Get-Date -Format o)" |
    Set-Content (Join-Path $Evidence 'preflight.txt')
git merge-base --is-ancestor $expectedBase HEAD
if ($LASTEXITCODE -ne 0) { throw 'Canary is not descended from exact canonical #77' }
$changed = @(git diff --name-only $expectedBase HEAD)
$allowed = @('.github/scripts/harness-proof.ps1','.github/workflows/ci.yml')
if (@(Compare-Object ($changed | Sort-Object) ($allowed | Sort-Object)).Count) {
    throw "Canary scope changed: $changed"
}
$provenance = [ordered]@{
    canonical=$expectedBase; canary=(git rev-parse HEAD)
    common=(git rev-parse HEAD:scripts/common.ps1); runner=(git rev-parse HEAD:scripts/test-server.ps1)
    fixture=(git rev-parse HEAD:scripts/test-kubejs/zz_dump_items.js)
}
$provenance | ConvertTo-Json | Set-Content (Join-Path $Evidence 'provenance.json')
$Marker = 'p' + [guid]::NewGuid().ToString('N').Substring(0,16)
$owner = $null; $waiter = $null
$original = [IO.File]::ReadAllBytes($fixture)
$text = [Text.Encoding]::UTF8.GetString($original)
$needle = 'function exportStructures(definition) {'
if ([regex]::Matches($text,[regex]::Escape($needle)).Count -ne 1) { throw 'Exact preview insertion point changed' }
$replacement = @"
let oddProofPreviewDelayed = false
function oddProofSlowPreview(clock) {
  const started = clock()
  if (typeof started !== 'number' || !isFinite(started)) throw new Error('ODD_SLOW_PREVIEW invalid starting clock')
  let now = started
  let next = started
  let spins = 0
  console.info('ODD_SLOW_PREVIEW_BEGIN ' + started)
  while (now - started < 70000) {
    next = clock()
    if (typeof next !== 'number' || !isFinite(next) || next < now || ++spins > 500000000) {
      throw new Error('ODD_SLOW_PREVIEW clock or iteration bound failed')
    }
    now = next
  }
  if (now - started < 70000 || now - started > 120000) throw new Error('ODD_SLOW_PREVIEW invalid elapsed time')
  console.info('ODD_SLOW_PREVIEW_END ' + now)
}
function exportStructures(definition) {
  if (!oddProofPreviewDelayed) {
    oddProofPreviewDelayed = true
    oddProofSlowPreview(function () { return Date.now() })
  }
"@
try {
    [IO.File]::WriteAllBytes($fixture,[Text.Encoding]::UTF8.GetBytes($text.Replace($needle,$replacement.TrimEnd())))
    $owner = Start-Child 'owner'
    Wait-Marker $owner $log "ODD_LOCK_HEALTHY_START_$Marker" 1200
    $initial = @(ServerPids)
    if ($initial.Count -ne 1) { throw "Expected one healthy owner JVM, found $($initial.Count)" }
    $waiter = Start-Child 'waiter'
    $waitOut = Join-Path $Evidence 'waiter.stdout.txt'
    Wait-Marker $waiter $waitOut 'Waiting for it, for at most 30 minutes.' 30
    $waitClock = [Diagnostics.Stopwatch]::StartNew()
    $samples = Join-Path $Evidence 'owner-jvm-samples.txt'
    $ownerJvmGoneAt = $null
    $waiterJvmAt = $null
    $waiterPid = $null
    # Watch the actual Java PIDs, not wrapper exit; the mutex may release
    # before the owner wrapper finishes processing the child exit code.
    while ($null -eq $waiterJvmAt -and $waitClock.Elapsed.TotalSeconds -lt 1200) {
        $pids = @(ServerPids)
        $elapsed = $waitClock.Elapsed.TotalSeconds
        $ownerPresent = $pids -contains $initial[0]
        Assert-OwnerPids $initial[0] $pids (-not $ownerPresent)
        "$(Get-Date -Format o) elapsed=$elapsed JVMs: $pids" | Add-Content $samples
        if (-not $ownerPresent -and $null -eq $ownerJvmGoneAt) {
            $ownerJvmGoneAt = $elapsed
            Assert-WaitSeconds $ownerJvmGoneAt
            if (-not (Test-Path (Join-Path $Evidence 'fresh/snapshot-before-release.txt'))) {
                throw 'Owner JVM exited without a complete in-lock fresh snapshot'
            }
        }
        if ($ownerPresent -and $null -ne $ownerJvmGoneAt) { throw 'Owner JVM reappeared after release' }
        if ($ownerPresent -and $elapsed -gt 600) { throw 'Owner exceeded bounded healthy hold' }
        if (-not $ownerPresent -and $pids.Count -eq 1) {
            $waiterJvmAt = $elapsed; $waiterPid = $pids[0]
            Assert-WaitSeconds $waiterJvmAt
            if ($waiterJvmAt -lt $ownerJvmGoneAt) { throw 'Waiter JVM started before owner exit' }
            break
        }
        if ($waiter.HasExited) { throw 'Waiter exited without running its dedicated JVM' }
        Start-Sleep -Seconds 1
        $owner.Refresh(); $waiter.Refresh()
    }
    if ($null -eq $waiterJvmAt) { throw 'No waiter JVM after bounded lock wait' }
    if (-not $owner.WaitForExit(30000)) { throw 'Owner wrapper did not report native exit after its JVM stopped' }
    $waitSeconds = $waiterJvmAt
    $ownerOut = Get-Content (Join-Path $Evidence 'owner.stdout.txt') -Raw
    Assert-Result $owner.ExitCode $ownerOut "ODD_LOCK_HEALTHY_END_$Marker" (Get-Content (Join-Path $Evidence 'fresh/latest.log') -Raw)
    if ($ownerOut -notmatch "ODD_OWNER_SNAPSHOT_COMPLETE_$Marker") { throw 'Owner did not report its in-lock snapshot' }
    if (-not $waiter.WaitForExit(1200000)) { throw 'Waiter exceeded bounded boot after release' }
    $waiterOut = Get-Content $waitOut -Raw
    Assert-Result $waiter.ExitCode $waiterOut "ODD_LOCK_REUSED_$Marker" (Get-Content (Join-Path $Evidence 'reused/latest.log') -Raw)
    if ($waiterOut -notmatch "ODD_WAITER_SNAPSHOT_COMPLETE_$Marker") { throw 'Waiter snapshot missing' }
    $summary = [ordered]@{
        marker=$Marker;waitSeconds=$waitSeconds;ownerJvmGoneAt=$ownerJvmGoneAt;waiterJvmAt=$waiterJvmAt
        ownerPid=$initial[0];waiterPid=$waiterPid;ownerExit=$owner.ExitCode;waiterExit=$waiter.ExitCode
        freshPreviewMs=(Assert-Delay (Get-Content (Join-Path $Evidence 'fresh/server.log') -Raw))
        reusedPreviewMs=(Assert-Delay (Get-Content (Join-Path $Evidence 'reused/server.log') -Raw))
    }
    $summary | ConvertTo-Json | Tee-Object -FilePath (Join-Path $Evidence 'summary.json')
    Write-Output 'PASS: actual healthy shared lock waited over six minutes; both slow preview exports completed with fresh/reused worlds'
}
finally {
    foreach ($child in @($waiter,$owner)) {
        if ($child -and -not $child.HasExited) {
            # Failure cleanup only on this isolated hosted runner, never on a user PC.
            & /usr/bin/pkill -TERM -P $child.Id 2>$null
            Stop-Process -Id $child.Id -ErrorAction SilentlyContinue
        }
    }
    [IO.File]::WriteAllBytes($fixture,$original)
    if ([Convert]::ToBase64String($original) -cne [Convert]::ToBase64String([IO.File]::ReadAllBytes($fixture))) {
        throw 'Test-only preview fixture was not restored byte-for-byte'
    }
    git diff --exit-code -- scripts/test-kubejs/zz_dump_items.js scripts/common.ps1 scripts/test-server.ps1 index.toml pack.toml
    if ($LASTEXITCODE -ne 0) { throw 'Protected runner or manifest changed' }
}
