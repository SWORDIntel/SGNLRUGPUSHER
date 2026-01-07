@echo off
REM Signal CLI Auto-Poster Installer for Windows
REM Batch script wrapper for the PowerShell installer

echo Signal CLI Auto-Poster Installer
echo ================================
echo.

REM Check if PowerShell is available
powershell -Command "Write-Host 'PowerShell is available'" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: PowerShell is required for installation.
    echo Please install PowerShell or run the installer manually.
    pause
    exit /b 1
)

REM Run the PowerShell installer
echo Starting PowerShell installer...
powershell -ExecutionPolicy Bypass -File "%~dp0install.ps1"

REM Check the exit code
if %ERRORLEVEL% EQU 0 (
    echo.
    echo Installation completed successfully!
) else (
    echo.
    echo Installation failed. Please check the error messages above.
)

echo.
echo Press any key to continue...
pause >nul
