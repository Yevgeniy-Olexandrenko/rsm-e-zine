@echo off
rem Builds hrust.exe with Microsoft Visual C++ (Visual Studio 2017 or later, x64).
setlocal
cd /d "%~dp0"

where cl >nul 2>nul
if not errorlevel 1 goto build
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
for /f "usebackq delims=" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSDIR=%%i"
if not defined VSDIR (
    echo Visual C++ not found
    exit /b 1
)
call "%VSDIR%\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul

:build
if not exist obj mkdir obj
cl /nologo /O2 /EHsc /W3 /MT /D_CRT_SECURE_NO_WARNINGS /Foobj\ /Fe:hrust.exe ^
    src\main.cpp src\hrust203.cpp ^
    src\optimal\compress.cpp src\optimal\progressReport.cpp
set ERR=%errorlevel%
rmdir /s /q obj
exit /b %ERR%
