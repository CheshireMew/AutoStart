<#
.SYNOPSIS
    设置 Antigravity 自动化启动的 Windows 计划任务
    
.DESCRIPTION
    该脚本会创建一个定时任务，支持从睡眠中唤醒电脑并执行启动脚本。
    默认设置为每天早上 8:00。
#>

# 脚本路径
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$targetScript = Join-Path $scriptDir "AutoStartChat.py"
$taskName = "Antigravity_MorningGreeting"
$startTime = "08:00"

# 检查脚本是否存在
if (-not (Test-Path $targetScript)) {
    Write-Error "找不到目标脚本: $targetScript"
    exit
}

Write-Host "正在配置计划任务: $taskName"
Write-Host "计划执行时间: 每天 $startTime"

# 1. 定义动作 (执行 Python)
# 请确保 python 已添加到环境变量，否则请在此处指定 python.exe 的完整路径
$action = New-ScheduledTaskAction -Execute "python.exe" -Argument "`"$targetScript`""

# 2. 定义触发器 (每天执行)
$trigger = New-ScheduledTaskTrigger -DailyAt $startTime

# 3. 定义任务设置 (允许唤醒)
$settings = New-ScheduledTaskSettingsSet -WakeToRun -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

# 4. 注册任务
# 注意：需要管理员权限
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Force

Write-Host "计划任务已成功注册！"
Write-Host "提示：请确保 Windows 设置中已开启 '允许唤醒定时器'。"
Write-Host "如果你想修改时间，可以运行: `taskschd.msc` 在 UI 中手动调整。"
