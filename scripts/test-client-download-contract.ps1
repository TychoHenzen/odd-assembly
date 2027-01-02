# Exercise the exact downloader functions without making network requests.
$ErrorActionPreference = 'Stop'
$tokens = $null; $errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'install-test-client.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Invalid installer syntax' }
foreach ($name in 'Get-ClientCachePath','Get-ClientRuntimeDependencies','Invoke-ClientArtifactDownload','Save-Download') {
    $function = $ast.Find({param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -eq $name}, $true)
    if (-not $function) { throw "Missing downloader function $name" }
    . ([scriptblock]::Create($function.Extent.Text))
}
$RepoRoot = Join-Path ([IO.Path]::GetTempPath()) ('odd-client-download-test-' + [Guid]::NewGuid().ToString('N'))
$script:attempts = 0; $script:status = 0; $script:downloadData = 'verified'
function Invoke-WebRequest {
    [CmdletBinding()]param([string]$Uri,[string]$OutFile)
    $script:attempts++
    if ($script:status -in @(404,503) -or ($script:status -eq 502 -and $script:attempts -eq 1)) {
        throw [System.Net.Http.HttpRequestException]::new('synthetic status', $null, [System.Net.HttpStatusCode]$script:status)
    }
    Set-Content -LiteralPath $OutFile -Value $script:downloadData -NoNewline
}
function Start-Sleep { param([int]$Seconds) }
function Expect-Failure([scriptblock]$Action, [string]$Reason) {
    $failed = $false
    try { & $Action } catch { $failed = $true }
    if (-not $failed) { throw "Expected failure: $Reason" }
}
try {
    $runtimeDependencies = Get-ClientRuntimeDependencies `
        @{libraries=@(@{name='org.lwjgl:lwjgl:3.3.1'})} `
        @{libraries=@();mainJar=@{name='net.minecraft:client:1.20.1'}} `
        @{libraries=@(@{name='net.minecraftforge:forge:1.20.1-47.4.32:library'});mavenFiles=@(
            @{name='net.minecraftforge:forge:1.20.1-47.4.32:installer'},
            @{name='net.minecraftforge:forge:1.20.1-47.4.32:universal'}
        )}
    if (@($runtimeDependencies | Where-Object name -eq 'net.minecraftforge:forge:1.20.1-47.4.32:installer').Count -ne 1 -or
        @($runtimeDependencies | Where-Object name -eq 'net.minecraftforge:forge:1.20.1-47.4.32:universal').Count -ne 1) {
        throw 'Runtime dependency selection must retain the Forge installer and universal artifacts'
    }
    $cached = Join-Path $RepoRoot '.run/server/libraries/example/lib.jar'
    New-Item -ItemType Directory -Force (Split-Path -Parent $cached) | Out-Null
    Set-Content -LiteralPath $cached -Value 'verified' -NoNewline
    $artifact = @{url='https://example.invalid/lib.jar';path='example/lib.jar';sha1=(Get-FileHash $cached -Algorithm SHA1).Hash}
    $installerCache = Join-Path $RepoRoot '.tools/forge-1.20.1-47.4.32-installer.jar'
    New-Item -ItemType Directory -Force (Split-Path -Parent $installerCache) | Out-Null
    Set-Content -LiteralPath $installerCache -Value 'verified installer' -NoNewline
    $installerArtifact = @{
        path='net/minecraftforge/forge/1.20.1-47.4.32/forge-1.20.1-47.4.32-installer.jar'
        name='net.minecraftforge:forge:1.20.1-47.4.32:installer'
        sha1=(Get-FileHash $installerCache -Algorithm SHA1).Hash
        url='https://maven.minecraftforge.net/installer.jar'
    }
    if ((Get-ClientCachePath $installerArtifact) -cne $installerCache) {
        throw 'Forge installer must reuse the exact server installer cache'
    }
    $installerOut = Join-Path $RepoRoot 'client/forge-installer.jar'
    Save-Download $installerArtifact $installerOut 'cached Forge installer'
    if ($script:attempts -ne 0 -or
        (Get-FileHash -LiteralPath $installerOut -Algorithm SHA1).Hash -ne $installerArtifact.sha1) {
        throw 'Verified Forge installer cache was not reused'
    }
    $out = Join-Path $RepoRoot 'client/lib.jar'
    Save-Download $artifact $out 'matching cache'
    if ($script:attempts -ne 0 -or (Get-FileHash $out -Algorithm SHA1).Hash -ne $artifact.sha1) { throw 'Verified cache failed' }
    Set-Content -LiteralPath $cached -Value 'wrong' -NoNewline
    Save-Download $artifact $out 'mismatched cache'
    if ($script:attempts -ne 1 -or (Get-FileHash $out -Algorithm SHA1).Hash -ne $artifact.sha1) { throw 'Wrong cache reused' }
    $script:attempts = 0; $script:status = 502
    Save-Download $artifact $out 'transient 502'
    if ($script:attempts -ne 2) { throw 'Transient download did not retry once' }
    $script:attempts = 0; $script:status = 503
    Expect-Failure { Save-Download $artifact $out 'repeated transient 503' } 'three-attempt limit'
    if ($script:attempts -ne 3) { throw "Transient download made $script:attempts attempts instead of three" }
    $script:attempts = 0; $script:status = 404
    Expect-Failure { Save-Download $artifact $out 'not found' } '404'
    if ($script:attempts -ne 1) { throw 'Deterministic 404 was retried' }
    $script:status = 0; $script:downloadData = 'unverified'
    Expect-Failure { Save-Download $artifact $out 'incorrect content' } 'SHA mismatch'
    $artifact.path = '../escape.jar'
    Expect-Failure { Save-Download $artifact $out 'path traversal' } 'outside cache'
    Write-Host 'PASS: SHA-verified existing libraries, wrong cache rejected, bounded transient retry, 404 not retried, bad downloaded hash and traversal rejected'
} finally {
    if ((Test-Path -LiteralPath $RepoRoot) -and (Split-Path -Leaf $RepoRoot) -match '^odd-client-download-test-[0-9a-f]{32}$' -and
        (Resolve-Path -LiteralPath (Split-Path -Parent $RepoRoot)).Path -ceq (Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).Path) {
        Remove-Item -LiteralPath $RepoRoot -Recurse -Force
    }
}
