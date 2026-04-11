# ECC post-install patch: adapter root, shell-split path, user hooks.json absolute paths
param(
    [ValidateSet('Global', 'Project')]
    [string] $Scope = 'Global',
    [string] $ProjectRoot = ''
)

$ErrorActionPreference = "Stop"

function Fix-AdapterInHooksDir([string] $HooksDir) {
    $adapter = Join-Path $HooksDir "adapter.js"
    if (-not (Test-Path $adapter)) { return }
    $t = Get-Content -LiteralPath $adapter -Raw -Encoding UTF8
    $old = "return path.resolve(__dirname, '..', '..');"
    $new = "return path.resolve(__dirname, '..');"
    if ($t.Contains($old)) {
        $t = $t.Replace($old, $new)
        Set-Content -LiteralPath $adapter -Value $t -Encoding UTF8 -NoNewline
        Write-Host "Patched: $adapter"
    }
}

function Fix-BeforeShell([string] $HooksDir) {
    $p = Join-Path $HooksDir "before-shell-execution.js"
    if (-not (Test-Path $p)) { return }
    $t = Get-Content -LiteralPath $p -Raw -Encoding UTF8
    $t2 = $t.Replace("require('../../scripts/lib/shell-split')", "require('../scripts/lib/shell-split')")
    if ($t2 -ne $t) {
        Set-Content -LiteralPath $p -Value $t2 -Encoding UTF8 -NoNewline
        Write-Host "Patched: $p"
    }
}

function Fix-UserHooksJson {
    $hooksFile = Join-Path $env:USERPROFILE ".cursor\hooks.json"
    if (-not (Test-Path $hooksFile)) { return }
    $hp = ($env:USERPROFILE -replace '\\', '/')
    $t = Get-Content -LiteralPath $hooksFile -Raw -Encoding UTF8
    $t2 = $t.Replace('node .cursor/hooks/', "node $hp/.cursor/hooks/")
    if ($t2 -ne $t) {
        Set-Content -LiteralPath $hooksFile -Value $t2 -Encoding UTF8 -NoNewline
        Write-Host "Patched: $hooksFile (absolute hook paths for all workspaces)"
    }
}

if ($Scope -eq 'Global') {
    $hooksDir = Join-Path $env:USERPROFILE ".cursor\hooks"
    Fix-AdapterInHooksDir $hooksDir
    Fix-BeforeShell $hooksDir
    Fix-UserHooksJson
}
else {
    if (-not $ProjectRoot) { $ProjectRoot = (Get-Location).Path }
    $hooksDir = Join-Path (Resolve-Path -LiteralPath $ProjectRoot).Path ".cursor\hooks"
    Fix-AdapterInHooksDir $hooksDir
    Fix-BeforeShell $hooksDir
}
