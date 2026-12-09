@echo off
rem Builds release\e-zine1\2026-rebuild\3BIT_01.TRD (from assets\e-zine1\released\ and sources\e-zine1\restored\)
rem and release\e-zine2\2026-rebuild\3BIT_02.TRD (from assets\e-zine2\unreleased\ and sources\e-zine2\restored\),
rem plus the bonus release\fantom\2026-rebuild\FANTOM.TRD (from assets\fantom\).
rem Requires Python 3.11+.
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

python tools\scripts\build.py
