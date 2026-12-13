# Automated Backup Setup Script
# This script sets up Windows Task Scheduler for daily automated backups

param(
    [string]$ProjectPath = "D:\SIH\SIH_2K25",
    [string]$BackupTime = "02:00",  # 2 AM daily
    [string]$TaskName = "StudentAttendanceSystem_Backup"
)

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "SETTING UP AUTOMATED BACKUP SYSTEM" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "❌ This script requires administrator privileges to create scheduled tasks." -ForegroundColor Red
    Write-Host "Please run PowerShell as Administrator and try again." -ForegroundColor Yellow
    exit 1
}

try {
    # Check if the PowerShell script exists
    $scriptPath = Join-Path $ProjectPath "automated_backup.ps1"
    if (-not (Test-Path $scriptPath)) {
        Write-Host "❌ Backup script not found at: $scriptPath" -ForegroundColor Red
        exit 1
    }

    # Remove existing task if it exists
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($existingTask) {
        Write-Host "Removing existing backup task..." -ForegroundColor Yellow
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }

    # Create new scheduled task
    Write-Host "Creating scheduled task: $TaskName" -ForegroundColor Yellow
    Write-Host "Daily backup time: $BackupTime" -ForegroundColor Yellow
    Write-Host "Backup script: $scriptPath" -ForegroundColor Yellow

    $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File `"$scriptPath`""
    $trigger = New-ScheduledTaskTrigger -Daily -At $BackupTime
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
    $principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType InteractiveToken

    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Automated daily backup for Student Attendance System"

    Write-Host "" -ForegroundColor Green
    Write-Host "✅ Automated backup system successfully configured!" -ForegroundColor Green
    Write-Host "📅 Task Name: $TaskName" -ForegroundColor Green
    Write-Host "⏰ Daily Backup Time: $BackupTime" -ForegroundColor Green
    Write-Host "📁 Backup Location: $ProjectPath\backups" -ForegroundColor Green

    # Test the task
    Write-Host "" -ForegroundColor Yellow
    Write-Host "Testing backup system..." -ForegroundColor Yellow
    & $scriptPath

} catch {
    Write-Host "" -ForegroundColor Red
    Write-Host "❌ Failed to set up automated backup: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host "" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "INSTRUCTIONS:" -ForegroundColor White
Write-Host "1. The system will automatically backup data daily at $BackupTime" -ForegroundColor White
Write-Host "2. Check Windows Task Scheduler for task: $TaskName" -ForegroundColor White
Write-Host "3. Backup files will be saved in: $ProjectPath\backups" -ForegroundColor White
Write-Host "4. You can manually run backups anytime using: automated_backup.ps1" -ForegroundColor White
Write-Host "================================================" -ForegroundColor Cyan