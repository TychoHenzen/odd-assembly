param([Parameter(Mandatory)][long]$RunId)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$stage = $null
Push-Location $root
try {
    $head = git rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Cannot read the checkout commit' }
    $run = gh run view $RunId --json headSha,event,workflowName | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or $run.event -ne 'workflow_dispatch' -or
        $run.workflowName -ne 'CI' -or $run.headSha -ne $head) {
        throw "Expected a dispatched CI run for $head"
    }

    $folder = Join-Path $root '.run/server/kubejs/exported'
    $stage = Join-Path $root ".run/download-$([guid]::NewGuid())"
    gh run download $RunId -n "server-recipe-export-$head" -D $stage
    if ($LASTEXITCODE -ne 0) { throw 'No fresh export downloaded' }
    $names = 'block_ids', 'block_tags', 'fluid_ids', 'fluid_tags', 'gt_machines',
             'item_ids', 'item_tags', 'recipe_type_ids', 'removed_recipe_ids', 'recipes'
    foreach ($name in $names) {
        if (-not (Test-Path -LiteralPath "$stage/$name.json" -PathType Leaf)) { throw "Missing $name.json" }
    }
    if ((git rev-parse HEAD) -ne $head) { throw 'Checkout moved during download' }
    New-Item -ItemType Directory -Force $folder | Out-Null
    foreach ($name in $names) {
        Copy-Item -LiteralPath "$stage/$name.json" -Destination $folder -Force
    }
    Write-Host "Installed the recipe export for $head from CI run $RunId. Check CI separately."
}
finally {
    if ($stage -and (Test-Path -LiteralPath $stage)) { Remove-Item -LiteralPath $stage -Recurse -Force }
    Pop-Location
}
