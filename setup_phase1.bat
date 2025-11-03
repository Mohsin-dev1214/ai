@echo off
REM Phase 1 Setup Script for AI 3D Pipeline
REM This script initializes the base environment setup

echo ========================================
echo AI 3D Pipeline - Phase 1 Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your system PATH
    pause
    exit /b 1
)

echo [1/4] Python detected - OK
echo.

REM Create directory structure
echo [2/4] Creating directory structure...
python Python/workflow_manager.py
if errorlevel 1 (
    echo ERROR: Failed to create directory structure
    pause
    exit /b 1
)
echo.

REM Configure GPU settings
echo [3/4] Configuring GPU settings...
python Python/gpu_config.py
if errorlevel 1 (
    echo WARNING: GPU configuration failed - you may need to configure manually
)
echo.

REM Generate project files
echo [4/4] Attempting to generate Unreal Engine project files...
python Python/workflow_manager.py
if errorlevel 1 (
    echo WARNING: Could not auto-generate project files
    echo Please right-click AI_3D_Pipeline.uproject and select "Generate Visual Studio project files"
)
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Open AI_3D_Pipeline.uproject in Unreal Engine
echo 2. Allow Unreal to rebuild modules when prompted
echo 3. Verify GPU settings in Project Settings ^> Rendering
echo 4. Check that Content Browser shows the project structure
echo.
pause

