# Daily Backup Script for Student Attendance System
# Run this script daily to backup attendance data

param(
    [string]$Date = "",  # Optional: specify date in YYYY-MM-DD format
    [switch]$Cleanup,    # Clean up old backups
    [int]$KeepDays = 30  # Days to keep backups (used with -Cleanup)
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Student Attendance System - Daily Backup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting backup process at $(Get-Date)" -ForegroundColor Yellow

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Check if Python is available
try {
    $pythonVersion = python --version 2>$null
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found in PATH. Please ensure Python is installed and in PATH." -ForegroundColor Red
    exit 1
}

# Run the backup
Write-Host "🔄 Running backup script..." -ForegroundColor Yellow

$backupArgs = @()
if ($Date) {
    $backupArgs += "--date", $Date
}

$process = Start-Process -FilePath "python" -ArgumentList ("daily_backup.py", $backupArgs) -NoNewWindow -Wait -PassThru

if ($process.ExitCode -eq 0) {
    Write-Host "✅ Backup completed successfully!" -ForegroundColor Green
    Write-Host "📁 Backup location: $ScriptDir\backups\" -ForegroundColor Green
} else {
    Write-Host "❌ Backup failed with error code $($process.ExitCode)" -ForegroundColor Red
}

# Optional cleanup
if ($Cleanup) {
    Write-Host "🧹 Cleaning up backups older than $KeepDays days..." -ForegroundColor Yellow
    $cutoffDate = (Get-Date).AddDays(-$KeepDays)

    $backupDir = Join-Path $ScriptDir "backups"
    if (Test-Path $backupDir) {
        $oldBackups = Get-ChildItem $backupDir -Directory | Where-Object {
            $_.Name -match "^backup_\d{4}-\d{2}-\d{2}$" -and
            [DateTime]::ParseExact($_.Name.Replace("backup_", ""), "yyyy-MM-dd", $null) -lt $cutoffDate
        }

        $cleanedCount = 0
        foreach ($backup in $oldBackups) {
            Remove-Item $backup.FullName -Recurse -Force
            $cleanedCount++
            Write-Host "  🗑️ Removed: $($backup.Name)" -ForegroundColor Gray
        }

        if ($cleanedCount -gt 0) {
            Write-Host "✅ Cleaned up $cleanedCount old backups" -ForegroundColor Green
        } else {
            Write-Host "ℹ️ No old backups to clean up" -ForegroundColor Gray
        }
    }
}

Write-Host "Backup process finished at $(Get-Date)" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan

# Keep window open briefly
Start-Sleep -Seconds 3