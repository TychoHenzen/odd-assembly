# Populate just the offline client's libraries on a fresh Linux runner.
. (Join-Path $PSScriptRoot 'common.ps1')
. (Join-Path $PSScriptRoot 'client-libraries.ps1')
$prism = Join-Path $RepoRoot '.run/prism'
$libraries = Join-Path $prism 'libraries'

function Get-Component([string]$Uid, [string]$Version) {
    $path = Join-Path $prism "meta/$Uid/$Version.json"
    New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
    Invoke-WebRequest "https://meta.prismlauncher.org/v1/$Uid/$Version.json" -OutFile $path
    Get-Content $path -Raw | ConvertFrom-Json
}

function Save-Download($Artifact, [string]$Path) {
    if (-not $Artifact.sha1 -or $Artifact.url -notlike 'https://*') { throw "Missing download data for $Path" }
    New-Item -ItemType Directory -Force (Split-Path $Path) | Out-Null
    $url = $Artifact.url
    if ($url -eq 'https://maven.minecraftforge.net/org/ow2/asm/asm/9.9.1/asm-9.9.1.jar') {
        $url = 'https://repo.maven.apache.org/maven2/org/ow2/asm/asm/9.9.1/asm-9.9.1.jar'
    }
    Invoke-WebRequest $url -OutFile $Path
    if ((Get-FileHash $Path -Algorithm SHA1).Hash -ne $Artifact.sha1) { throw "Checksum mismatch for $Path" }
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
