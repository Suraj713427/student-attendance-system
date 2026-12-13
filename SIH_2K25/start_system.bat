@echo off
title Student Attendance System - Startup

echo ========================================
echo   Student Attendance System - Startup
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)

echo Python found!
echo.

echo Starting the Student Attendance System...
echo Web interface will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the system
echo.

python start_web_server.py

echo.
echo System stopped.
pause
