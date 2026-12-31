$ErrorActionPreference = 'Stop'
# Load only the actual assertion function, without launching a game.
$tokens = $null; $errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'test-spawn-boundary.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Spawn harness did not parse' }
$definition = $ast.Find({ param($node)
    $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and
        $node.Name -eq 'Test-NonOperatorJoined'
}, $true)
if (-not $definition) { throw 'Missing actual spawn login assertion' }
. ([scriptblock]::Create($definition.Extent.Text))

$dir = Join-Path ([IO.Path]::GetTempPath()) ('odd-spawn-login-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dir | Out-Null
$vanilla = Join-Path $dir 'latest.log'
$probe = Join-Path $dir 'server.log'
$ops = Join-Path $dir 'ops.json'
try {
    Set-Content -LiteralPath $vanilla '[30Dec2026 23:59:28] INFO: OddTester joined the game'
    Set-Content -LiteralPath $ops '[]'
    if (-not (Test-NonOperatorJoined $vanilla $probe $ops)) { throw 'Ordinary login rejected' }
    Set-Content -LiteralPath $vanilla '[31Dec2026 00:00:10] INFO: Later game event'
    Set-Content -LiteralPath $probe '[23:59:28] [INFO] zz_spawn_probe_observe.js#77: ODD_SPAWN_PROBE TRACE OddTester login'
    if (-not (Test-NonOperatorJoined $vanilla $probe $ops)) { throw 'Actual named login lost at rollover' }
    Set-Content -LiteralPath $ops '[{"name":"OddTester"}]'
    if (Test-NonOperatorJoined $vanilla $probe $ops) { throw 'Operator was accepted' }
    Set-Content -LiteralPath $ops '[]'
    Set-Content -LiteralPath $probe 'INFO: ODD_SPAWN_PROBE TRACE WrongOddTester login'
    Set-Content -LiteralPath $vanilla 'INFO: WrongOddTester joined the game'
    if (Test-NonOperatorJoined $vanilla $probe $ops) { throw 'Wrong player accepted' }
    Remove-Item -LiteralPath $probe
    Set-Content -LiteralPath $vanilla 'INFO: unrelated game event'
    if (Test-NonOperatorJoined $vanilla $probe $ops) { throw 'Missing login accepted' }
    Write-Host 'PASS exact non-operator login: normal, midnight rollover, wrong identity, operator, missing evidence'
} finally {
    Remove-Item -LiteralPath $vanilla,$probe,$ops -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $dir -ErrorAction SilentlyContinue
}
