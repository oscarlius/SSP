# 在新仓库根目录执行一次，把 ECC 写入该项目的 .cursor（规则/技能/Hooks 等）
# 用法：在目标项目根打开终端后执行
#   & "<本仓库>\scripts\init-ecc-cursor-project.ps1"
# 或指定路径：
#   .\init-ecc-cursor-project.ps1 -ProjectRoot "D:\work\my-app"

param(
    [Parameter(Mandatory = $false)]
    [string] $ProjectRoot = (Get-Location).Path
)

$ErrorActionPreference = "Stop"
$EccRoot = Join-Path $env:USERPROFILE "tools\everything-claude-code"

if (-not (Test-Path (Join-Path $EccRoot "scripts\install-apply.js"))) {
    Write-Error "未找到 ECC：$EccRoot 。请先克隆 https://github.com/affaan-m/everything-claude-code 到 %USERPROFILE%\tools\"
}

$resolved = (Resolve-Path -LiteralPath $ProjectRoot).Path
Write-Host "正在为项目安装 ECC Cursor 配置: $resolved"

Push-Location $resolved
try {
    node (Join-Path $EccRoot "scripts\install-apply.js") --target cursor --profile full
    & (Join-Path $PSScriptRoot "ecc-cursor-postinstall-fix.ps1") -Scope Project -ProjectRoot $resolved
}
finally {
    Pop-Location
}

Write-Host "完成。请重新打开该项目的 Cursor 窗口。"
