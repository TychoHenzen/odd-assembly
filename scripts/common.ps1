# Shared helpers for deploy-prism.ps1 and test-server.ps1. Dot-source this file.

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $PSScriptRoot
# A git worktree, such as an Archon build, takes the downloads of the main checkout.
$MainRoot = $RepoRoot
$gitDir = git -C $RepoRoot rev-parse --path-format=absolute --git-common-dir
if ($LASTEXITCODE -eq 0 -and (Split-Path -Leaf $gitDir) -eq '.git') { $MainRoot = Split-Path -Parent $gitDir }
$ToolsDir = Join-Path $MainRoot '.tools'
$BootstrapJar = Join-Path $ToolsDir 'packwiz-installer-bootstrap.jar'
# Keep the packwiz-installer jar the bootstrap downloads in .tools instead of the game folder.
$MainJar = Join-Path $ToolsDir 'packwiz-installer.jar'
$BootstrapUrl = 'https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar'

function Write-Utf8NoBom([string]$Path, [string]$Text) {
    # Windows PowerShell 5.1 writes a BOM with -Encoding utf8, which launchers and Minecraft may misread.
    [System.IO.File]::WriteAllText($Path, $Text, (New-Object System.Text.UTF8Encoding($false)))
}

function Get-PackVersions {
    $toml = Get-Content (Join-Path $RepoRoot 'pack.toml') -Raw
    $mc = [regex]::Match($toml, '(?m)^minecraft\s*=\s*"([^"]+)"').Groups[1].Value
    $forge = [regex]::Match($toml, '(?m)^forge\s*=\s*"([^"]+)"').Groups[1].Value
    if (-not $mc -or -not $forge) { throw 'pack.toml has no minecraft or forge version' }
    [pscustomobject]@{ Minecraft = $mc; Forge = $forge }
}

function Find-Java17 {
    # Minecraft 1.20.1 with Forge 47 needs Java 17.
    if ($env:JAVA17_HOME) {
        $exe = Join-Path $env:JAVA17_HOME $(if ($IsLinux) { 'bin/java' } else { 'bin\java.exe' })
        if (Test-Path $exe) { return $exe }
    }
    $candidates = Get-ChildItem -Path 'C:\Program Files\Eclipse Adoptium', 'C:\Program Files\Java', 'C:\Program Files\Microsoft' `
        -Directory -Filter 'jdk-17*' -ErrorAction SilentlyContinue | Sort-Object Name -Descending
    foreach ($c in $candidates) {
        $exe = Join-Path $c.FullName 'bin\java.exe'
        if (Test-Path $exe) { return $exe }
    }
    throw 'No Java 17 found. Install a JDK 17 or set JAVA17_HOME.'
}

function Find-Packwiz {
    $cmd = Get-Command packwiz -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $goBin = Join-Path $env:USERPROFILE 'go\bin\packwiz.exe'
    if (Test-Path $goBin) { return $goBin }
    throw 'packwiz not found. Install it with: go install github.com/packwiz/packwiz@latest'
}

function Update-PackIndex {
    $packwiz = Find-Packwiz
    Push-Location $RepoRoot
    try { & $packwiz refresh | Out-Null; if ($LASTEXITCODE -ne 0) { throw 'packwiz refresh failed' } }
    finally { Pop-Location }
}

function Initialize-Bootstrap {
    if (-not (Test-Path $BootstrapJar)) {
        New-Item -ItemType Directory -Force $ToolsDir | Out-Null
        Invoke-WebRequest -Uri $BootstrapUrl -OutFile $BootstrapJar
    }
}

function Enter-GameLock([switch]$AlreadyHeld) {
    if ($AlreadyHeld) { return }
    # Two games at once would share a port and run this machine out of memory, and worktrees
    # build in parallel. The lock ends with this PowerShell process.
    $script:gameLock = New-Object System.Threading.Mutex($false, 'Global\OddAssemblyGame')
    try {
        if ($script:gameLock.WaitOne(0)) { return }
        Write-Host 'Another test server or client is running. Waiting for it, for at most 6 minutes.'
        if (-not $script:gameLock.WaitOne([TimeSpan]::FromMinutes(6))) {
            throw 'BUSY: another test server or client is still running. Nothing was tested. Run this again.'
        }
    }
    catch [System.Threading.AbandonedMutexException] {
        # Its owner died, and the lock is ours now.
    }
}

function Wait-FreeMemory([int]$NeededMB) {
    # A game that starts with too little free memory pages to disk and loads many times slower,
    # which looks like a hang. This waits for the other programs to give memory back, and says
    # BUSY, as Enter-GameLock does, when they do not.
    $inGB = { param($mb) ($mb / 1024).ToString('0.0', [System.Globalization.CultureInfo]::InvariantCulture) }
    $deadline = (Get-Date).AddMinutes(15)
    $announced = $false
    while ($true) {
        if (Test-Path '/proc/meminfo') {
            $available = Select-String -Path '/proc/meminfo' -Pattern '^MemAvailable:\s+(\d+)\s+kB$'
            if (-not $available) { throw '/proc/meminfo has no MemAvailable value' }
            $freeMB = [double]$available.Matches[0].Groups[1].Value / 1024
        }
        else {
            $freeMB = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1024
        }
        if ($freeMB -ge $NeededMB) { return }
        if ((Get-Date) -ge $deadline) {
            throw "BUSY: only $(& $inGB $freeMB) GB of memory is free and the client needs about $(& $inGB $NeededMB) GB. Nothing was tested. Run this again."
        }
        if (-not $announced) {
            Write-Host "Only $(& $inGB $freeMB) GB of memory is free and the client needs about $(& $inGB $NeededMB) GB. Waiting for it, for at most 15 minutes."
            $announced = $true
        }
        Start-Sleep -Seconds 10
    }
}

function Copy-MainDownloads([string]$GameDir) {
    # Saves a new worktree from fetching Forge and all mods again. packwiz.json lists what
    # the installer put there, so it can remove mods that this branch does not have.
    if ($MainRoot -eq $RepoRoot -or (Test-Path (Join-Path $GameDir 'mods'))) { return }
    $source = Join-Path $MainRoot $GameDir.Substring($RepoRoot.Length + 1)
    foreach ($name in 'libraries', 'mods', 'packwiz.json') {
        $path = Join-Path $source $name
        if (Test-Path $path) { Copy-Item $path -Destination $GameDir -Recurse -Force }
    }
}

function Get-PackUri {
    # packwiz-installer accepts a file:// URI, so no local web server is needed.
    $path = (Join-Path $RepoRoot 'pack.toml') -replace '\\', '/'
    'file:///' + [System.Uri]::EscapeUriString($path.TrimStart('/'))
}

function Copy-ManualMods([string]$ModsDir) {
    # Mods excluded from the CurseForge API must already be in mods/ for packwiz-installer to accept them.
    New-Item -ItemType Directory -Force $ModsDir | Out-Null
    $readme = Join-Path $RepoRoot 'manual-mods\README.md'
    $expected = Select-String -Path $readme -Pattern '\|\s*([\w.+-]+\.jar)\s*\|' | ForEach-Object { $_.Matches[0].Groups[1].Value }
    $missing = @()
    foreach ($name in $expected) {
        $src = Join-Path $RepoRoot "manual-mods\$name"
        if (Test-Path $src) { Copy-Item $src -Destination $ModsDir -Force } else { $missing += $name }
    }
    if ($missing.Count -gt 0) {
        throw "Missing manual downloads in manual-mods/: $($missing -join ', '). See manual-mods/README.md."
    }
}

function Invoke-PackwizInstaller([string]$GameDir, [string]$Side) {
    Initialize-Bootstrap
    $java = Find-Java17
    Push-Location $GameDir
    try {
        & $java -jar $BootstrapJar --bootstrap-main-jar $MainJar -g -s $Side --pack-folder $GameDir (Get-PackUri)
        if ($LASTEXITCODE -ne 0) { throw "packwiz-installer failed with exit code $LASTEXITCODE" }
    }
    finally { Pop-Location }
}
