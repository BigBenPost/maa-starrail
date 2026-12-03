#requires -Version 5.1
<#
.SYNOPSIS
    切换到目标 StarRail 账号并通过外部 M7A `game` 任务启动游戏。

.DESCRIPTION
    等效于以下步骤：
      1. reg import <login.reg>            # 切换账号凭据
      2. m7a.exe game --after-finish None  # 以所需权限拉起 StarRail.exe
      3. 查找游戏窗口句柄（供外部更新 .local/pilot.json）

.PARAMETER Uid
    目标账号 UID（必填）。

.PARAMETER M7ADir
    M7A 安装目录（含 m7a.exe）（必填）。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File launch_starrail.ps1 -Uid 123456789 -M7ADir "<path-to-m7a>"
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[0-9]{6,12}$')]
    [string]$Uid,

    [Parameter(Mandatory = $true)]
    [string]$M7ADir
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RegCandidates = @(
    (Join-Path $M7ADir "userdata\accounts\$Uid\login.reg"),
    (Join-Path $M7ADir "settings\accounts\$Uid.reg")
)
$RegFile = $RegCandidates | Where-Object { Test-Path $_ -PathType Leaf } | Select-Object -First 1
$M7AExe  = Join-Path $M7ADir "m7a.exe"

if (-not $RegFile) { Write-Error "找不到账号凭据文件：$($RegCandidates -join ', ')"; exit 1 }
if (-not (Test-Path $M7AExe -PathType Leaf)) { Write-Error "找不到：$M7AExe"; exit 1 }

# 检查游戏进程是否已在运行
$running = @(Get-Process -Name StarRail -ErrorAction SilentlyContinue)
if ($running.Count -gt 0) {
    Write-Warning "StarRail 已在运行（PID $($running[0].Id)）。如需切换账号，先关闭游戏。"
} else {
    Write-Output "1/3 导入账号 $Uid 凭据..."
    reg.exe import $RegFile 2>&1 | Out-Null

    Write-Output "2/3 通过 M7A game 任务启动游戏..."
    Push-Location $M7ADir
    & .\m7a.exe game --after-finish None --non-interactive --json | Out-Null
    Pop-Location
}

Write-Output "3/3 等待游戏主窗口（最多 120 秒）..."
$sw = [System.Diagnostics.Stopwatch]::StartNew()
$hwnd = 0
while ($sw.Elapsed.TotalSeconds -lt 120) {
    $p = @(Get-Process -Name StarRail -ErrorAction SilentlyContinue)
    if ($p.Count -gt 0 -and $p[0].MainWindowHandle -ne 0) {
        $hwnd = $p[0].MainWindowHandle; break
    }
    Start-Sleep -Milliseconds 500
}

if ($hwnd -eq 0) { Write-Error "120 秒内未出现游戏主窗口。"; exit 1 }

Write-Output ""
Write-Output "===== 游戏已就绪 ====="
Write-Output "账号 UID : $Uid"
Write-Output "HWND     : $hwnd"
Write-Output ""
Write-Output "请使用 EnumWindows 获取 UnityWndClass 句柄后再写入 .local/pilot.json。"
