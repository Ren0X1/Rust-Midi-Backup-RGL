@echo off
setlocal
chcp 65001 >nul 2>&1
title RNX Instruments Tool - GitHub

set "HERE=%~dp0"
set "PY="
where python >nul 2>&1 && set "PY=python"
if not defined PY where py >nul 2>&1 && set "PY=py"

if not defined PY (
    echo.
    echo   No se encuentra Python en este equipo.
    echo   Instalalo desde https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

where git >nul 2>&1
if errorlevel 1 (
    echo.
    echo   No se encuentra Git en este equipo.
    echo   Instalalo desde https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

"%PY%" "%HERE%git_sync.py"
echo.
pause
endlocal
exit /b 0
