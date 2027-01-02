# Preserve dependency downloads only on explicitly requested fresh hosted CI setups.
function Assert-HostedServerCleanup([string]$Root) {
    if ($env:GITHUB_ACTIONS -cne 'true' -or $env:RUNNER_ENVIRONMENT -cne 'github-hosted' -or -not $IsLinux) {
        throw 'Keeping server downloads during cleanup requires a GitHub-hosted Linux runner'
    }
    if ((Resolve-Path -LiteralPath $Root).Path -cne (Resolve-Path -LiteralPath $env:GITHUB_WORKSPACE).Path) {
        throw 'Server cache cleanup must own the ephemeral checkout'
    }
}

function Assert-PlainServerPath([string]$Path) {
    if ((Get-Item -LiteralPath $Path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Server cleanup will not follow a linked path: $Path"
    }
}

function Get-ExistingTestServer([string]$Root) {
    $run = Join-Path $Root '.run'
    $server = Join-Path $run 'server'
    if (-not (Test-Path -LiteralPath $server)) { return }
    foreach ($path in @($Root, $run, $server)) { Assert-PlainServerPath $path }
    $resolved = (Resolve-Path -LiteralPath $server).Path
    if ($resolved -cne [IO.Path]::GetFullPath($server)) { throw 'Unexpected server cleanup root' }
    return $resolved
}

function Assert-ServerCleanupEntry($Entry, [string]$Server) {
    Assert-PlainServerPath $Entry.FullName
    if ((Split-Path -Parent $Entry.FullName) -cne $Server) { throw 'Unexpected server cleanup target' }
    if ($Entry.PSIsContainer -and (Get-ChildItem -LiteralPath $Entry.FullName -Recurse -Force `
                    -Attributes ReparsePoint -ErrorAction Stop | Select-Object -First 1)) {
        throw "Server cleanup will not follow a nested linked path: $($Entry.Name)"
    }
}

function Assert-DownloadCacheType($Entry) {
    if ($Entry.Name -in @('libraries','mods') -and -not $Entry.PSIsContainer) {
        throw "Expected download directory: $($Entry.Name)"
    }
    if ($Entry.Name -eq 'packwiz.json' -and $Entry.PSIsContainer) { throw 'Expected a packwiz manifest file' }
}

function Get-ServerCleanupPlan([string]$Root) {
    $server = Get-ExistingTestServer $Root
    if (-not $server) { return }
    $entries = @(Get-ChildItem -LiteralPath $server -Force -ErrorAction Stop)
    foreach ($entry in $entries) {
        Assert-ServerCleanupEntry $entry $server
        Assert-DownloadCacheType $entry
    }
    $entries | Where-Object Name -NotIn @('libraries', 'mods', 'packwiz.json')
}

function Clear-ServerState([string]$Root) {
    $plan = @(Get-ServerCleanupPlan $Root)
    foreach ($entry in $plan) { Remove-Item -LiteralPath $entry.FullName -Recurse -Force -ErrorAction Stop }
}

function Reset-TestServer([string]$Root, [switch]$KeepDownloads) {
    if ($KeepDownloads) {
        Assert-HostedServerCleanup $Root
        Clear-ServerState $Root
        return
    }
    $server = Get-ExistingTestServer $Root
    if ($server) { Remove-Item -LiteralPath $server -Recurse -Force -ErrorAction Stop }
}
