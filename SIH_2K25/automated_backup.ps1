# Automated Daily Backup Script for Student Attendance System
# This script runs the daily backup automatically using PowerShell

param(
    [string]$ProjectPath = "D:\SIH\SIH_2K25"
)

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "STUDENT ATTENDANCE SYSTEM - AUTOMATED BACKUP" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Starting backup at $(Get-Date)" -ForegroundColor Yellow

try {
    # Change to the project directory
    Set-Location -Path $ProjectPath
    Write-Host "Working directory: $(Get-Location)" -ForegroundColor Gray

    # Run the backup script
    Write-Host "Running backup script..." -ForegroundColor Yellow
    & python daily_backup.py

    # Check if backup was successful
    if ($LASTEXITCODE -eq 0) {
        Write-Host "" -ForegroundColor Green
        Write-Host "✅ Backup completed successfully at $(Get-Date)" -ForegroundColor Green
        Write-Host "Backup location: $ProjectPath\backups" -ForegroundColor Green
    } else {
        Write-Host "" -ForegroundColor Red
        Write-Host "❌ Backup failed with error code $LASTEXITCODE" -ForegroundColor Red
        Write-Host "Please check the system logs for details" -ForegroundColor Red
        exit $LASTEXITCODE
    }
} catch {
    Write-Host "" -ForegroundColor Red
    Write-Host "❌ Backup failed with exception: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host "================================================" -ForegroundColor Cyan