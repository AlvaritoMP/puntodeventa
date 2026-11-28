@echo off
chcp 65001 >nul 2>&1
title POS Ferias - Desinstalar
color 0C

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║           POS FERIAS - DESINSTALACION                    ║
echo ╚══════════════════════════════════════════════════════════╝
echo.
echo Este proceso eliminara el entorno virtual de Python.
echo Los datos de ventas y productos NO se eliminaran.
echo.
echo Presione cualquier tecla para continuar o cierre esta ventana para cancelar...
pause >nul

cd /d "%~dp0"

if exist "venv" (
    echo Eliminando entorno virtual...
    rmdir /s /q venv
    echo [OK] Entorno virtual eliminado.
) else (
    echo No hay entorno virtual que eliminar.
)

echo.
echo Proceso completado.
echo Para reinstalar, ejecute INICIAR.bat nuevamente.
echo.
pause
