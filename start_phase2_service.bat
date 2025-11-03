@echo off
REM Phase 2 Integration Service Startup Script

echo ========================================
echo Phase 2: Asset Automation Integration
echo ========================================
echo.

cd /d "%~dp0"

REM Check if Python is available
py --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not found
    echo Please install Python 3.8+ and add it to PATH
    pause
    exit /b 1
)

echo [INFO] Starting Integration Service...
echo [INFO] This will watch for new assets and integrate with ComfyUI
echo [INFO] Press Ctrl+C to stop
echo.

py Python\integration_service.py

pause
