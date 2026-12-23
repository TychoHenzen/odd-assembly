# Prism runs this before each launch of the playtest instance (see deploy-prism.ps1). It
# takes the newest main, because the build queue merges on GitHub and not in this checkout,
# and then syncs mods and configs into the instance.

param([Parameter(Mandatory)][string]$Java, [Parameter(Mandatory)][string]$GameDir)

. (Join-Path $PSScriptRoot 'common.ps1')

$env:GIT_TERMINAL_PROMPT = '0'
$branch = git -C $RepoRoot branch --show-current
if ($branch -eq 'main' -and -not (git -C $RepoRoot status --porcelain)) {
    git -C $RepoRoot pull --ff-only --quiet
    if ($LASTEXITCODE -ne 0) { Write-Host 'Could not update main from GitHub. Launching the pack as it is here.' }
}
else { Write-Host "Not updating from GitHub: the checkout is on '$branch' or has uncommitted changes." }

& $Java -jar $BootstrapJar --bootstrap-main-jar $MainJar -g -s client --pack-folder $GameDir (Get-PackUri)
exit $LASTEXITCODE
