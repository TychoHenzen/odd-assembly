function Get-LibraryPath([string]$Name) {
    $coordinate, $extension = $Name -split '@'
    if (-not $extension) { $extension = 'jar' }
    $part = $coordinate -split ':'
    $file = (@($part[1], $part[2]) + @($part | Select-Object -Skip 3)) -join '-'
    $group = $part[0].Replace('.', '/')
    Join-Path $libraries "$group/$($part[1])/$($part[2])/$file.$extension"
}

function Test-LibraryAllowed($Library) {
    if (-not $Library.rules) { return $true }
    $system = if ($IsLinux) { 'linux' } else { 'windows' }
    $allowed = $false
    foreach ($rule in $Library.rules) {
        if ($rule.os.name -and $rule.os.name -ne $system) { continue }
        if ($rule.os.arch -and [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -notmatch $rule.os.arch) { continue }
        if ($rule.os.version -and [Environment]::OSVersion.VersionString -notmatch $rule.os.version) { continue }
        $allowed = $rule.action -eq 'allow'
    }
    return $allowed
}
