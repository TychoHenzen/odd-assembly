# No server launch: check actual selector output and PowerShell syntax in static CI.
$ErrorActionPreference = 'Stop'
$selector = Join-Path $PSScriptRoot 'ci-games.ps1'
foreach ($file in @('ci-games.ps1', 'test-iv-storage.ps1', 'test-iv-storage-ci.ps1')) {
    $tokens = $null; $errors = $null
    $null = [System.Management.Automation.Language.Parser]::ParseFile(
        (Join-Path $PSScriptRoot $file), [ref]$tokens, [ref]$errors)
    if ($errors.Count) { throw "Invalid IV CI PowerShell: $file $errors" }
}
$fixtures = @('kubejs/server_scripts/ae2.js', 'kubejs/server_scripts/ae2_iv.js',
    'kubejs/startup_scripts/iv_storage.js', 'kubejs/assets/odd/textures/item/iv_storage_substrate.png',
    'scripts/test-iv-storage.ps1', 'scripts/test-iv-storage-ci.ps1', 'scripts/test-iv-storage-ci-contract.ps1',
    'scripts/test-kubejs/zz_iv_storage_auto.js', 'scripts/checks/iv_storage.py')
foreach ($path in $fixtures) {
    $actual = @(& $selector -Paths @($path))
    if ($actual -notcontains 'iv_storage=true') { throw "Missing IV native check for $path" }
}
$ordinary = @('README.md', 'kubejs/server_scripts/lychee.js', 'scripts/test-turtles.ps1', 'mods/balm.pw.toml')
foreach ($path in $ordinary) {
    if (@(& $selector -Paths @($path)) -contains 'iv_storage=true') { throw "Unrelated IV test for $path" }
}
$combined = @(& $selector -Paths @('kubejs/server_scripts/ae2.js', 'kubejs/startup_scripts/iv_storage.js',
        'scripts/test-turtles.ps1', 'kubejs/server_scripts/lychee.js'))
foreach ($output in @('iv_storage=true', 'client=True', 'basic=true', 'fields=true', 'world=true')) {
    if ($combined -notcontains $output) { throw "Existing game selection lost: $output" }
}
Write-Host 'PASS: focused IV CI paths, unchanged game selections and native runner syntax'
