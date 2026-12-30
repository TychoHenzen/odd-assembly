# Populate or verify the offline client's libraries on a hosted runner.
param([switch]$VerifyOnly)
. (Join-Path $PSScriptRoot 'common.ps1')
. (Join-Path $PSScriptRoot 'client-libraries.ps1')
$prism = Join-Path $RepoRoot '.run/prism'
$libraries = Join-Path $prism 'libraries'

function Get-Component([string]$Uid, [string]$Version) {
    $path = Join-Path $prism "meta/$Uid/$Version.json"
    if ($VerifyOnly) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            throw "Missing imported component metadata: $path"
        }
    }
    else {
        New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
        Invoke-WebRequest "https://meta.prismlauncher.org/v1/$Uid/$Version.json" -OutFile $path
    }
    Get-Content $path -Raw | ConvertFrom-Json
}

function Has-ExpectedHash([string]$Path, [string]$Expected) {
    return (Test-Path -LiteralPath $Path -PathType Leaf) -and (
        (Get-FileHash -LiteralPath $Path -Algorithm SHA1).Hash -eq $Expected
    )
}

function Save-Download($Artifact, [string]$Path) {
    if ($Artifact.sha1 -notmatch '^[0-9a-f]{40}$' -or $Artifact.url -notlike 'https://*') {
        throw "Missing download data for $Path"
    }
    if (Has-ExpectedHash $Path $Artifact.sha1) { return }
    if ($VerifyOnly) { throw "Imported file missing or checksum mismatch: $Path (expected $($Artifact.sha1))" }
    New-Item -ItemType Directory -Force (Split-Path $Path) | Out-Null
    $part = "$Path.part"
    # The observed Forge Maven mirror has no ASM 9.9.1 artifact; Maven Central
    # serves the exact SHA1 in the pinned Prism metadata. No other URL is changed.
    $url = $Artifact.url
    if ($url -eq 'https://maven.minecraftforge.net/org/ow2/asm/asm/9.9.1/asm-9.9.1.jar') {
        $url = 'https://repo.maven.apache.org/maven2/org/ow2/asm/asm/9.9.1/asm-9.9.1.jar'
    }
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            Write-Host "Download $attempt/3: $url SHA1=$($Artifact.sha1)"
            Invoke-WebRequest $url -OutFile $part -TimeoutSec 120
            if (-not (Has-ExpectedHash $part $Artifact.sha1)) {
                throw "Checksum mismatch (expected $($Artifact.sha1))"
            }
            Move-Item -LiteralPath $part -Destination $Path -Force
            return
        }
        catch {
            Write-Warning "Download failed: $url SHA1=$($Artifact.sha1): $_"
            if ($attempt -eq 3) { throw }
            Start-Sleep -Seconds (2 * $attempt)
        }
        finally {
            Remove-Item -LiteralPath $part -Force -ErrorAction SilentlyContinue
        }
    }
}

$versions = Get-PackVersions
$minecraft = Get-Component 'net.minecraft' $versions.Minecraft
$forge = Get-Component 'net.minecraftforge' $versions.Forge
$lwjgl = Get-Component 'org.lwjgl3' $minecraft.requires[0].suggests
$dependencies = $lwjgl.libraries + $minecraft.libraries + $forge.libraries + $forge.mavenFiles + $minecraft.mainJar
foreach ($library in $dependencies) {
    if (Test-LibraryAllowed $library) {
        Save-Download $library.downloads.artifact (Get-LibraryPath $library.name)
    }
}
$index = $minecraft.assetIndex
Save-Download $index (Join-Path $prism "assets/indexes/$($index.id).json")
