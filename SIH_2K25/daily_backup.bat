@echo off
REM Daily Backup Script for Student Attendance System
REM This script creates a backup of attendance data and can be scheduled to run daily

echo ========================================
echo Student Attendance System - Daily Backup
echo ========================================
echo Starting backup process at %DATE% %TIME%

REM Change to the script directory
cd /d "%~dp0"

REM Run the Python backup script
python daily_backup.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Backup completed successfully!
    echo Backup location: %CD%\backups\
) else (
    echo.
    echo ❌ Backup failed with error code %ERRORLEVEL%
)

echo Backup process finished at %DATE% %TIME%
echo ========================================

REM Keep the window open for 10 seconds so user can see the result
timeout /t 10 /nobreak > nul

exit /b %ERRORLEVEL%