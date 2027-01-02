# Builds a dedicated server from this repo, boots it headless, and checks that it
# reaches "Done" without a crash or KubeJS errors. Exit code 0 means it passed.
#
# The server lives in .run/server (ignored by git). Pass -Clean to start from an
# empty folder, which also creates a fresh skyblock world. Pass -Commands to run
# console commands once the server is up; their output lands in logs/latest.log. A script
# block among the commands makes the test wait until the block returns true, for at most
# -WaitSeconds.

param(
    [switch]$Clean,
    [switch]$KeepDownloads,
    [object[]]$Commands = @(),
    [int]$WaitSeconds = 330,
    [int]$CommandSeconds = 5,
    [int]$TimeoutSeconds = 900,
    [int]$MaxMemoryMB = 6144
)

. (Join-Path $PSScriptRoot 'common.ps1')
. (Join-Path $PSScriptRoot 'test-server-clean.ps1')

$serverDir = Join-Path $RepoRoot '.run\server'
if ($KeepDownloads -and -not $Clean) { throw 'Keeping downloads requires a fresh server cleanup' }
Enter-GameLock
if ($Clean) { Reset-TestServer $RepoRoot -KeepDownloads:$KeepDownloads }
New-Item -ItemType Directory -Force $serverDir | Out-Null
Copy-MainDownloads $serverDir

Update-PackIndex
$versions = Get-PackVersions
$java = Find-Java17
$forgeId = "$($versions.Minecraft)-$($versions.Forge)"
$argsName = if ($IsLinux) { 'unix_args.txt' } else { 'win_args.txt' }
$argsFile = Join-Path $serverDir "libraries\net\minecraftforge\forge\$forgeId\$argsName"

if (-not (Test-Path $argsFile)) {
    $installer = Join-Path $ToolsDir "forge-$forgeId-installer.jar"
    if (-not (Test-Path $installer)) {
        New-Item -ItemType Directory -Force $ToolsDir | Out-Null
        Invoke-WebRequest -OutFile $installer `
            -Uri "https://maven.minecraftforge.net/net/minecraftforge/forge/$forgeId/forge-$forgeId-installer.jar"
    }
    Push-Location $serverDir
    try {
        $installLog = Join-Path $serverDir 'logs/forge-install.log'
        New-Item -ItemType Directory -Force (Split-Path -Parent $installLog) | Out-Null
        & $java -Xmx1G -jar $installer --installServer 2>&1 | Tee-Object -FilePath $installLog | Out-Null
        if ($LASTEXITCODE -ne 0) {
            $code = $LASTEXITCODE
            Get-Content -LiteralPath $installLog -Tail 35 | Out-Host
            throw "Forge server install failed (exit $code); see logs/forge-install.log"
        }
    }
    finally { Pop-Location }
}

Copy-ManualMods (Join-Path $serverDir 'mods')
Invoke-PackwizInstaller -GameDir $serverDir -Side 'server'

# Test-only KubeJS scripts (not part of the pack). The zz_dump_*.js scripts write the
# final recipes, IDs, tags and GregTech machine data to kubejs/exported/ for
# scripts/check_pack.py and scripts/quests/gen_quests.py. Old exports go first, so a
# failed boot cannot leave stale ones behind.
$testScripts = Join-Path $serverDir 'kubejs\server_scripts'
New-Item -ItemType Directory -Force $testScripts, (Join-Path $serverDir 'kubejs\exported') | Out-Null
Remove-Item (Join-Path $serverDir 'kubejs\exported\*.json'), (Join-Path $testScripts 'zz_*.js') -ErrorAction SilentlyContinue
Copy-Item (Join-Path $RepoRoot 'scripts\test-kubejs\*.js') $testScripts -Force

Write-Utf8NoBom (Join-Path $serverDir 'eula.txt') "eula=true`n"
$propsPath = Join-Path $serverDir 'server.properties'
if (-not (Test-Path $propsPath)) {
    # A fresh world must be a skyblock world, as players will get from the pack.
    Write-Utf8NoBom $propsPath "level-type=skyblockbuilder\:skyblock`nonline-mode=false`nmotd=Odd Assembly test server`n"
}
# A slow multiblock export can legitimately exceed vanilla's 60s watchdog.
# Only this disposable server uses 300s; the outer boot deadline and shutdown
# handling remain finite, and a genuinely stalled tick still triggers a crash.
$properties = @(Get-Content -LiteralPath $propsPath |
    Where-Object { $_ -notmatch '^\s*max-tick-time\s*[:=]' })
Write-Utf8NoBom $propsPath ((($properties + 'max-tick-time=300000') -join "`n") + "`n")
Write-Utf8NoBom (Join-Path $serverDir 'user_jvm_args.txt') "-Xms1G -Xmx$($MaxMemoryMB)M`n"

$logPath = Join-Path $serverDir 'logs\latest.log'
if (Test-Path $logPath) { Remove-Item $logPath -Force }
$crashDir = Join-Path $serverDir 'crash-reports'
$crashesBefore = @(Get-ChildItem $crashDir -ErrorAction SilentlyContinue).Count

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $java
$psi.Arguments = "@user_jvm_args.txt @libraries/net/minecraftforge/forge/$forgeId/$argsName nogui"
$psi.WorkingDirectory = $serverDir
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$proc = New-Object System.Diagnostics.Process
$proc.StartInfo = $psi
# Drain output asynchronously so the server never blocks on a full pipe; logs/latest.log has the content.
$null = Register-ObjectEvent -InputObject $proc -EventName OutputDataReceived -Action {}
$null = Register-ObjectEvent -InputObject $proc -EventName ErrorDataReceived -Action {}
$proc.Start() | Out-Null
$proc.BeginOutputReadLine()
$proc.BeginErrorReadLine()

$started = Get-Date
$reachedDone = $false
while (-not $proc.HasExited -and ((Get-Date) - $started).TotalSeconds -lt $TimeoutSeconds) {
    Start-Sleep -Seconds 5
    if ((Test-Path $logPath) -and (Select-String -Path $logPath -Pattern 'Done \(\d' -Quiet)) { $reachedDone = $true; break }
    # A crash while mods load can leave the process running, so do not wait for it.
    if (@(Get-ChildItem $crashDir -ErrorAction SilentlyContinue).Count -gt $crashesBefore) { break }
}
$bootSeconds = [int]((Get-Date) - $started).TotalSeconds
$exitedEarly = $proc.HasExited -and -not $reachedDone

if ($reachedDone -and -not $proc.HasExited) {
    foreach ($command in $Commands) {
        if ($command -is [scriptblock]) {
            $deadline = (Get-Date).AddSeconds($WaitSeconds)
            while (-not $proc.HasExited -and -not (& $command) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 1 }
            continue
        }
        $proc.StandardInput.WriteLine($command)
        Start-Sleep -Seconds $CommandSeconds
    }
}

if (-not $proc.HasExited) {
    $proc.StandardInput.WriteLine('stop')
    # Only a server that got up has a world to save.
    $stopSeconds = if ($reachedDone) { 120 } else { 5 }
    if (-not $proc.WaitForExit($stopSeconds * 1000)) { $proc.Kill() }
}

$failures = @()
if ($exitedEarly) { $failures += "server exited after $bootSeconds s without reaching Done" }
elseif (-not $reachedDone) { $failures += "server did not reach Done within $TimeoutSeconds s" }
if (@(Get-ChildItem $crashDir -ErrorAction SilentlyContinue).Count -gt $crashesBefore) { $failures += 'a crash report was written' }
if ((Test-Path $logPath) -and (Select-String -Path $logPath -Pattern 'Mod Loading has failed|Failed to load mod|Loading errors encountered' -Quiet)) {
    $failures += 'mod loading failed'
    # Forge lists each missing or broken dependency on a line starting with a tab and "Mod ".
    Select-String -Path $logPath -Pattern '^\s+Mod .*requires' | Select-Object -First 15 |
        ForEach-Object { Write-Host "  $($_.Line.Trim() -replace '\u00a7.', '')" }
}
$kubeLog = Join-Path $serverDir 'logs\kubejs\server.log'
if (Test-Path $kubeLog) {
    $kubeErrors = @(Select-String -Path $kubeLog -Pattern '\[ERR')
    if ($kubeErrors.Count -gt 0) {
        $failures += "KubeJS logged $($kubeErrors.Count) errors"
        $kubeErrors | Select-Object -First 10 | ForEach-Object { Write-Host "  $($_.Line)" }
    }
}

if ($failures.Count -gt 0) {
    Write-Host "FAIL: $($failures -join '; ')"
    Write-Host "Log: $logPath"
    exit 1
}
Write-Host "PASS: server reached Done in about $bootSeconds s"
exit 0
