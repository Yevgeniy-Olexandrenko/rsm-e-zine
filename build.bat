@echo off
rem Builds release\2026-rebuild\3BIT_01.TRD from assets\2005-release\ and sources\restored\,
rem and the demo version release\2004-demo\3BIT_DEMO.TRD from assets\2004-demo\.
rem Requires Python 3.11+. Optional arguments: targets to build (3bit01, demo).
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python not found. Install Python 3.11+ and add it to PATH.
    exit /b 1
)
python -c "import sys; sys.exit(sys.version_info < (3, 11))"
if errorlevel 1 (
    echo Python 3.11 or newer is required.
    exit /b 1
)
if not exist tools\hrust\hrust.exe (
    echo tools\hrust\hrust.exe not found, building it...
    call tools\hrust\build.bat
    if errorlevel 1 exit /b 1
)

python tools\scripts\build.py %*
