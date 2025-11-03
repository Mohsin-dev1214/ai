@echo off
chcp 65001 >nul
REM Professional Client Demonstration - Day 1 & Day 2 Tasks

echo ========================================
echo PROFESSIONAL CLIENT DEMONSTRATION
echo Phase 1 - Day 1 ^& Day 2 Tasks
echo ========================================
echo.

cd /d "%~dp0"

REM Check Python
py --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found
    echo Please install Python 3.8+ and add to PATH
    pause
    exit /b 1
)

REM Check dependencies
echo Checking dependencies...
py -m pip show requests >nul 2>&1
if errorlevel 1 (
    echo Installing required dependencies...
    py -m pip install requests watchdog
)

echo.
echo Starting professional demonstration...
echo This will execute Day 1 and Day 2 tasks
echo.
echo Evidence will be saved to: evidence\outputs\
echo.
pause

py professional_client_demo.py

echo.
echo ========================================
echo Demonstration Complete!
echo ========================================
echo.
echo Check evidence folder for reports:
echo   - evidence\outputs\demo_report.json
echo   - evidence\outputs\demo_summary.txt
echo.
pause

