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

function Get-ClientCachePath($Artifact) {
    if (-not $Artifact.path) { return }
    $base = [IO.Path]::GetFullPath((Join-Path $RepoRoot '.run/server/libraries'))
    $prefix = $base.TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
    $candidate = [IO.Path]::GetFullPath((Join-Path $base $Artifact.path))
    if ([IO.Path]::IsPathRooted($Artifact.path) -or -not $candidate.StartsWith($prefix, [StringComparison]::Ordinal)) {
        throw 'Client artifact cache path escapes the server library directory'
    }
    if ($Artifact.name -match '^net\.minecraftforge:forge:([^:]+):installer$') {
        $installer = [IO.Path]::GetFullPath((Join-Path $RepoRoot ".tools/forge-$($Matches[1])-installer.jar"))
        $repoPrefix = [IO.Path]::GetFullPath($RepoRoot).TrimEnd([IO.Path]::DirectorySeparatorChar) +
            [IO.Path]::DirectorySeparatorChar
        if (-not $installer.StartsWith($repoPrefix, [StringComparison]::Ordinal)) {
            throw 'Forge installer cache path escapes the repository'
        }
        if (Test-Path -LiteralPath $installer -PathType Leaf) { return $installer }
    }
    return $candidate
}

function Get-ClientRuntimeDependencies($Lwjgl, $Minecraft, $Forge) {
    @($Lwjgl.libraries) + @($Minecraft.libraries) + @($Forge.libraries) +
        @($Forge.mavenFiles) +
        @($Minecraft.mainJar)
}

function Invoke-ClientArtifactDownload([string]$Url, [string]$Path) {
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            Invoke-WebRequest $Url -OutFile $Path -ErrorAction Stop
            return
        } catch {
            $status = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode }
                elseif ($_.Exception.StatusCode) { [int]$_.Exception.StatusCode } else { 0 }
            if ($attempt -eq 3 -or $status -notin @(429,500,502,503,504)) { throw }
            Write-Host "Transient client artifact HTTP $status; retry $attempt of 2"
            Start-Sleep -Seconds $attempt
        }
    }
}

function Save-Download($Artifact, [string]$Path, [string]$Name) {
    if (-not $Artifact.sha1 -or $Artifact.url -notlike 'https://*') { throw "Missing download data for $Name at $Path" }
    New-Item -ItemType Directory -Force (Split-Path $Path) | Out-Null
    $url = $Artifact.url
    if ($url -eq 'https://maven.minecraftforge.net/org/ow2/asm/asm/9.9.1/asm-9.9.1.jar') {
        $url = 'https://repo.maven.apache.org/maven2/org/ow2/asm/asm/9.9.1/asm-9.9.1.jar'
    }
    Write-Host "Client artifact $Name; URL $url; expected SHA-1 $($Artifact.sha1)"

    $cachedPath = Get-ClientCachePath $Artifact
    if ($cachedPath -and (Test-Path -LiteralPath $cachedPath -PathType Leaf) -and
        (Get-FileHash -LiteralPath $cachedPath -Algorithm SHA1).Hash -eq $Artifact.sha1) {
        Copy-Item -LiteralPath $cachedPath -Destination $Path -Force
    } else {
        Invoke-ClientArtifactDownload $url $Path
    }
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA1).Hash -ne $Artifact.sha1) {
        throw "Checksum mismatch for client artifact $Name from $url (expected SHA-1 $($Artifact.sha1))"
    }
}

$versions = Get-PackVersions
$minecraft = Get-Component 'net.minecraft' $versions.Minecraft
$forge = Get-Component 'net.minecraftforge' $versions.Forge
$lwjgl = Get-Component 'org.lwjgl3' $minecraft.requires[0].suggests
$dependencies = Get-ClientRuntimeDependencies $lwjgl $minecraft $forge
foreach ($library in $dependencies) {
    if (Test-LibraryAllowed $library) {
        Save-Download $library.downloads.artifact (Get-LibraryPath $library.name) $library.name
    }
}
$index = $minecraft.assetIndex
Save-Download $index (Join-Path $prism "assets/indexes/$($index.id).json") "asset index $($index.id)"
