# Run only on the ordinary ephemeral hosted CI runner, after prior game evidence is uploaded.
# Keep the original test world and properties, and reuse only the existing server installation.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if ($env:GITHUB_ACTIONS -cne 'true' -or $env:RUNNER_ENVIRONMENT -cne 'github-hosted' -or -not $IsLinux) {
    throw 'IV CI test requires a GitHub-hosted Linux runner'
}
if ((Resolve-Path -LiteralPath $root).Path -cne (Resolve-Path -LiteralPath $env:GITHUB_WORKSPACE).Path) {
    throw 'IV CI test must own the ephemeral checkout'
}
$server = Join-Path $root '.run/server'
$world = Join-Path $server 'iv-storage-ci'
$properties = Join-Path $server 'server.properties'
$evidence = Join-Path $root '.run/iv-storage-evidence'
foreach ($path in @((Join-Path $root '.run'), $server, $properties)) {
    if ((Get-Item -LiteralPath $path).Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
        throw 'IV CI test will not follow a linked server path'
    }
}
if ((Test-Path -LiteralPath $world) -or (Test-Path -LiteralPath $evidence) -or
    -not (Test-Path -LiteralPath (Join-Path $server 'world/level.dat') -PathType Leaf)) {
    throw 'IV CI test requires a new separate world after the ordinary test world'
}
New-Item -ItemType Directory -Path $evidence | Out-Null
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 25565)
try { $listener.Start() } finally { $listener.Stop() }
$original = [System.IO.File]::ReadAllBytes($properties)
try {
    $settings = @('server-ip=127.0.0.1', 'server-port=25565', 'level-name=iv-storage-ci',
        'level-type=skyblockbuilder\:skyblock', 'online-mode=false', 'motd=Odd Assembly IV CI')
    [System.IO.File]::WriteAllLines($properties, $settings, [System.Text.UTF8Encoding]::new($false))
    $pwsh = (Get-Command pwsh -ErrorAction Stop).Source
    & $pwsh -NoProfile -File (Join-Path $PSScriptRoot 'test-iv-storage.ps1') `
        -Disposable -Port 25565 -MaxMemoryMB 5120 -WaitSeconds 420 2>&1 |
        Tee-Object -FilePath (Join-Path $evidence 'native-result.log')
    if ($LASTEXITCODE -ne 0) { throw 'IV native timing and automation failed' }
    if (-not (Test-Path -LiteralPath (Join-Path $world 'level.dat') -PathType Leaf)) {
        throw 'IV native test did not save its separate world'
    }
}
finally {
    [System.IO.File]::WriteAllBytes($properties, $original)
    foreach ($path in @('logs/latest.log', 'logs/kubejs/server.log')) {
        $source = Join-Path $server $path
        if (Test-Path -LiteralPath $source -PathType Leaf) {
            Copy-Item -LiteralPath $source -Destination (Join-Path $evidence ($path -replace '/', '-'))
        }
    }
}
