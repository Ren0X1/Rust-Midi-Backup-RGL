@echo off
setlocal
mode con: cols=90 lines=42 >nul 2>&1
chcp 65001 >nul 2>&1
title RNX Instruments Tool

set "HERE=%~dp0"
set "PY="
where python >nul 2>&1 && set "PY=python"
if not defined PY where py >nul 2>&1 && set "PY=py"

if not defined PY (
    echo.
    echo   No se encuentra Python en este equipo.
    echo   Instalalo desde https://www.python.org/downloads/
    echo   ^(marca la casilla "Add Python to PATH" durante la instalacion^)
    echo.
    pause
    exit /b 1
)

if not exist "%HERE%rust_explorer.py" (
    echo.
    echo   Falta rust_explorer.py junto a este .bat
    echo.
    pause
    exit /b 1
)

"%PY%" "%HERE%rust_explorer.py"
if errorlevel 1 pause
endlocal
exit /b 0
