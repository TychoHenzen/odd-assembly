# Exercise the exact downloader functions without making network requests.
$ErrorActionPreference = 'Stop'
$tokens = $null; $errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'install-test-client.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Invalid installer syntax' }
$names = 'Get-ClientCachePath','Get-ClientRuntimeDependencies','Get-ForgeInstallerCachePath',
    'Get-VerifiedClientCache','Invoke-ClientArtifactDownload','Save-Download'
foreach ($name in $names) {
    $function = $ast.Find({param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -eq $name}, $true)
    if (-not $function) { throw "Missing downloader function $name" }
    . ([scriptblock]::Create($function.Extent.Text))
}
$RepoRoot = Join-Path ([IO.Path]::GetTempPath()) ('odd-client-download-test-' + [Guid]::NewGuid().ToString('N'))
$script:attempts = 0; $script:status = 0; $script:downloadData = 'verified'
function Invoke-WebRequest {
    [CmdletBinding()]param([string]$Uri,[string]$OutFile)
    $script:attempts++
    $script:lastUrl = $Uri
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
        throw 'Runtime dependency selection must retain both Forge installer and universal'
    }
    . (Join-Path $PSScriptRoot 'test-client-forge-cache-cases.ps1')
    $cached = Join-Path $RepoRoot '.run/server/libraries/example/lib.jar'
    New-Item -ItemType Directory -Force (Split-Path -Parent $cached) | Out-Null
    Set-Content -LiteralPath $cached -Value 'verified' -NoNewline
    $artifact = @{url='https://example.invalid/lib.jar';path='example/lib.jar';sha1=(Get-FileHash $cached -Algorithm SHA1).Hash}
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
