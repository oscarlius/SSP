# 更新 Everything Claude Code 并同步到 Cursor（用户级 + 本仓库）
$ErrorActionPreference = "Stop"
$EccRoot = Join-Path $env:USERPROFILE "tools\everything-claude-code"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if (-not (Test-Path $EccRoot)) {
    Write-Error "未找到 ECC 仓库: $EccRoot （请先 git clone https://github.com/affaan-m/everything-claude-code.git）"
}

Set-Location $EccRoot
git pull
npm install

Set-Location $env:USERPROFILE
node (Join-Path $EccRoot "scripts\install-apply.js") --target cursor --profile full
& (Join-Path $PSScriptRoot "ecc-cursor-postinstall-fix.ps1") -Scope Global

Set-Location $RepoRoot
node (Join-Path $EccRoot "scripts\install-apply.js") --target cursor --profile full
& (Join-Path $PSScriptRoot "ecc-cursor-postinstall-fix.ps1") -Scope Project -ProjectRoot $RepoRoot

Write-Host "完成。请重启 Cursor。"
