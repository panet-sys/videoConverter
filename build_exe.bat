@echo off
chcp 65001 >nul

echo =====================================
echo   Video Converter Build System
echo =====================================
echo.
echo Build method has been changed from PyInstaller to venv-based portable environment.
echo This provides better compatibility and easier maintenance.
echo.
echo Redirecting to new build system...
echo.

call build_portable.bat
