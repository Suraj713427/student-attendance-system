@echo off
REM Automated Daily Backup Script for Student Attendance System
REM This script runs the daily backup automatically

echo ================================================
echo STUDENT ATTENDANCE SYSTEM - AUTOMATED BACKUP
echo ================================================
echo Starting backup at %DATE% %TIME%

REM Change to the project directory
cd /d D:\SIH\SIH_2K25

REM Run the backup script
python daily_backup.py

REM Check if backup was successful
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Backup completed successfully at %DATE% %TIME%
    echo Backup location: D:\SIH\SIH_2K25\backups
) else (
    echo.
    echo ❌ Backup failed with error code %ERRORLEVEL%
    echo Please check the system logs for details
)

echo ================================================
pause