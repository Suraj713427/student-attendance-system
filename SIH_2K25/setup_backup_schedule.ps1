# Setup Daily Backup Schedule for Student Attendance System
# This script creates a Windows Scheduled Task to run daily backups

param(
    [string]$Time = "23:00",  # Default: 11:00 PM daily
    [switch]$Uninstall        # Remove the scheduled task
)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Setup Daily Backup Schedule" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TaskName = "Student Attendance System - Daily Backup"
$ScriptPath = Join-Path $ScriptDir "daily_backup.ps1"

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "⚠️ This script requires administrator privileges to create scheduled tasks." -ForegroundColor Yellow
    Write-Host "Please run PowerShell as Administrator and try again." -ForegroundColor Yellow
    exit 1
}

if ($Uninstall) {
    Write-Host "🗑️ Removing scheduled task: $TaskName" -ForegroundColor Yellow

    try {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction Stop
        Write-Host "✅ Scheduled task removed successfully!" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to remove scheduled task: $($_.Exception.Message)" -ForegroundColor Red
    }
    exit 0
}

# Check if PowerShell script exists
if (-not (Test-Path $ScriptPath)) {
    Write-Host "❌ Backup script not found: $ScriptPath" -ForegroundColor Red
    exit 1
}

Write-Host "📅 Creating daily backup schedule..." -ForegroundColor Yellow
Write-Host "   Task Name: $TaskName" -ForegroundColor Gray
Write-Host "   Script: $ScriptPath" -ForegroundColor Gray
Write-Host "   Time: $Time daily" -ForegroundColor Gray

# Create the scheduled task
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File `"$ScriptPath`""
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType InteractiveToken

try {
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Daily backup of student attendance system data" -ErrorAction Stop

    Write-Host "✅ Scheduled task created successfully!" -ForegroundColor Green
    Write-Host "📋 Task will run daily at $Time" -ForegroundColor Green
    Write-Host "" -ForegroundColor Gray
    Write-Host "To view/edit the task:" -ForegroundColor Gray
    Write-Host "1. Open Task Scheduler (taskschd.msc)" -ForegroundColor Gray
    Write-Host "2. Go to Task Scheduler Library" -ForegroundColor Gray
    Write-Host "3. Find '$TaskName'" -ForegroundColor Gray

} catch {
    Write-Host "❌ Failed to create scheduled task: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "" -ForegroundColor Yellow
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Ensure you're running as Administrator" -ForegroundColor Yellow
    Write-Host "2. Check that the backup script exists: $ScriptPath" -ForegroundColor Yellow
    Write-Host "3. Try running the backup script manually first" -ForegroundColor Yellow
}

Write-Host "==========================================" -ForegroundColor Cyan