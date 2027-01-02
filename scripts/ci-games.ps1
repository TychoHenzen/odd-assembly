param([string[]]$Paths)

$ErrorActionPreference = 'Stop'
if (-not $PSBoundParameters.ContainsKey('Paths')) {
    $Paths = git diff --name-only --no-renames HEAD^1 HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Cannot compare the PR merge commit to its base' }
}

$shared = $Paths -match '^(scripts/test-turtles[./]|kubejs/data/computercraft/.*/odd\.lua$)'
$fields = $Paths -match '(^scripts/gen_fields\.py$|/compact_crafting[./]|/(odd_fields|field)\.lua$)'
$basic = $Paths -match '(/(frames|diamonds|runes|latex|certus)\.lua$|/(latex|botania|ae2)\.js$|/miniaturized_frame\.json$)'
$world = $Paths -match '(/(bake|blast|dip|strike|tend)\.lua$|/(lychee|chisel)\.js$|/chiseling_recipes/)'
$ivStorage = $Paths -match '^kubejs/(server_scripts/ae2(_iv)?\.js|startup_scripts/iv_storage\.js|assets/odd/textures/item/iv_storage_substrate\.png)$|^scripts/(test-iv-storage(-ci(-contract)?)?\.ps1|test-kubejs/zz_iv_storage_.*\.js|checks/iv_storage\.py)$'
$client = $Paths -match '^(mods/|manual-mods/|kubejs/(startup_scripts|client_scripts|assets)/|scripts/[^/]*client[^/]*\.ps1$)'

"client=$([bool]$client)"
if ($shared -or $fields) { 'fields=true' }
if ($shared -or $basic) { 'basic=true' }
if ($shared -or $world) { 'world=true' }
if ($ivStorage) { 'iv_storage=true' }
