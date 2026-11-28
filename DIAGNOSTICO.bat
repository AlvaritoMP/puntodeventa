@echo off
chcp 65001 >nul 2>&1
title POS Ferias - Diagnostico del Sistema
color 0E

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║           POS FERIAS - DIAGNOSTICO                       ║
echo ║         Verificacion del Sistema                         ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"
echo [INFO] Directorio: %CD%
echo.

echo ══════════════════════════════════════════════════════════
echo  VERIFICANDO PYTHON
echo ══════════════════════════════════════════════════════════
echo.

echo Buscando 'python'...
python --version 2>&1
if %errorlevel% equ 0 (
    echo [OK] python encontrado
) else (
    echo [X] python NO encontrado
)
echo.

echo Buscando 'py'...
py --version 2>&1
if %errorlevel% equ 0 (
    echo [OK] py encontrado
) else (
    echo [X] py NO encontrado
)
echo.

echo Buscando en PATH...
where python 2>nul
if %errorlevel% neq 0 (
    echo [X] python no esta en PATH
)
echo.

echo ══════════════════════════════════════════════════════════
echo  VERIFICANDO ARCHIVOS
echo ══════════════════════════════════════════════════════════
echo.

if exist "app\main.py" (
    echo [OK] app\main.py existe
) else (
    echo [X] app\main.py NO EXISTE
)

if exist "app\requirements.txt" (
    echo [OK] app\requirements.txt existe
) else (
    echo [X] app\requirements.txt NO EXISTE
)

if exist "app\config.py" (
    echo [OK] app\config.py existe
) else (
    echo [X] app\config.py NO EXISTE
)

if exist "venv\Scripts\python.exe" (
    echo [OK] Entorno virtual existe
) else (
    echo [X] Entorno virtual NO existe (se creara al iniciar)
)
echo.

echo ══════════════════════════════════════════════════════════
echo  VERIFICANDO ESTRUCTURA DE CARPETAS
echo ══════════════════════════════════════════════════════════
echo.
dir /b app 2>nul
echo.

echo ══════════════════════════════════════════════════════════
echo  DIAGNOSTICO COMPLETADO
echo ══════════════════════════════════════════════════════════
echo.
echo Si ve errores arriba, tome una captura de pantalla
echo y comparta con soporte tecnico.
echo.
pause
