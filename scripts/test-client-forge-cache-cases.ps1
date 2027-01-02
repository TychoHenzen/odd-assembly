# Dot-sourced by the downloader contract; all files live in its unique temp root.
$versions = @{Minecraft='1.20.1';Forge='47.4.32'}
$ToolsDir = Join-Path $RepoRoot '.tools'
$libraries = Join-Path $RepoRoot 'client/libraries'
$installerName = 'net.minecraftforge:forge:1.20.1-47.4.32:installer'
$relative = 'net/minecraftforge/forge/1.20.1-47.4.32/forge-1.20.1-47.4.32-installer.jar'
$url = "https://maven.minecraftforge.net/$relative"
$installerOut = Join-Path $libraries $relative
$installerCache = Join-Path $ToolsDir 'forge-1.20.1-47.4.32-installer.jar'
New-Item -ItemType Directory -Force $ToolsDir | Out-Null
Set-Content -LiteralPath $installerCache -Value 'verified' -NoNewline
$forgeArtifact = @{url=$url;path=$relative;sha1=(Get-FileHash $installerCache -Algorithm SHA1).Hash}
Save-Download $forgeArtifact $installerOut $installerName
if ($script:attempts -ne 0 -or (Get-FileHash $installerOut -Algorithm SHA1).Hash -ne $forgeArtifact.sha1) {
    throw 'Verified Forge bootstrap installer was not reused'
}
# Prism metadata may omit the path; the exact coordinate, URL and destination still bind the cache.
$forgeArtifact.Remove('path')
Save-Download $forgeArtifact $installerOut $installerName
if ($script:attempts -ne 0) { throw 'Exact installer without optional metadata path was not reused' }
$forgeArtifact.path = $relative

# A matching local hash is not enough for a different coordinate, URL, path or output destination.
if (Get-ForgeInstallerCachePath $forgeArtifact $installerOut 'net.minecraftforge:forge:0.0:installer') {
    throw 'Wrong installer coordinate was accepted'
}
if (Get-ForgeInstallerCachePath $forgeArtifact (Join-Path $RepoRoot 'other.jar') $installerName) {
    throw 'Wrong installer destination was accepted'
}
$forgeArtifact.path = 'wrong/installer.jar'
if (Get-ForgeInstallerCachePath $forgeArtifact $installerOut $installerName) { throw 'Wrong metadata path accepted' }
$forgeArtifact.path = $relative
$forgeArtifact.url = 'https://example.invalid/installer.jar'
if (Get-ForgeInstallerCachePath $forgeArtifact $installerOut $installerName) { throw 'Wrong metadata URL accepted' }
$forgeArtifact.url = $url

Set-Content -LiteralPath $installerCache -Value 'wrong' -NoNewline
Save-Download $forgeArtifact $installerOut $installerName
if ($script:attempts -ne 1 -or $script:lastUrl -cne $url -or
    (Get-FileHash $installerOut -Algorithm SHA1).Hash -ne $forgeArtifact.sha1) { throw 'Wrong Forge cache reused' }
Remove-Item -LiteralPath $installerCache
$script:attempts = 0; $script:status = 502
Save-Download $forgeArtifact $installerOut $installerName
if ($script:attempts -ne 2 -or $script:lastUrl -cne $url) { throw 'Missing Forge cache did not retry canonical URL' }
$script:attempts = 0; $script:status = 503
Expect-Failure { Save-Download $forgeArtifact $installerOut $installerName } 'Forge installer three-attempt limit'
if ($script:attempts -ne 3 -or $script:lastUrl -cne $url) { throw 'Forge installer exceeded bounded retries' }
$script:attempts = 0; $script:status = 404
Expect-Failure { Save-Download $forgeArtifact $installerOut $installerName } 'Forge installer deterministic 404'
if ($script:attempts -ne 1 -or $script:lastUrl -cne $url) { throw 'Forge installer retried deterministic 404' }
$script:attempts = 0; $script:status = 0
Write-Host 'PASS: ForgeWrapper installer retained; exact tools cache, identity binding, SHA and bounded canonical fallback'
