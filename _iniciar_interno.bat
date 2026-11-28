@echo off
chcp 65001 >nul 2>&1
title POS Ferias - Sistema de Punto de Venta
color 0A

echo.
echo ==============================================
echo          POS FERIAS - PUNTO DE VENTA
echo       Sistema para Ferias de Perfumes
echo ==============================================
echo.

cd /d "%~dp0"
echo Directorio: %CD%
echo.

REM Verificar Python
echo Buscando Python...
python --version 2>nul
if %errorlevel% equ 0 (
    echo [OK] Python encontrado
    set PYTHON_CMD=python
    goto :continuar
)

py --version 2>nul
if %errorlevel% equ 0 (
    echo [OK] Python encontrado (py launcher)
    set PYTHON_CMD=py
    goto :continuar
)

echo.
echo ==============================================
echo [ERROR] Python NO esta instalado
echo ==============================================
echo.
echo Para usar POS Ferias necesita instalar Python:
echo.
echo   1. Vaya a: https://www.python.org/downloads/
echo   2. Descargue Python 3.10 o superior
echo   3. Al instalar, MARQUE la opcion:
echo      [X] Add Python to PATH
echo   4. REINICIE su PC despues de instalar
echo   5. Ejecute INICIAR.bat nuevamente
echo.
echo Abriendo pagina de descarga...
start https://www.python.org/downloads/
echo.
echo Esta ventana permanecera abierta.
echo Escriba 'exit' para cerrarla.
goto :fin

:continuar
echo.

REM Verificar si existe el entorno virtual
if exist "venv\Scripts\python.exe" (
    echo [OK] Entorno virtual encontrado
    goto :ejecutar
)

REM Primera ejecucion - crear entorno
echo ==============================================
echo Primera ejecucion - Configurando sistema...
echo Esto puede tardar unos minutos, espere...
echo ==============================================
echo.

echo [1/3] Creando entorno virtual...
%PYTHON_CMD% -m venv venv
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] No se pudo crear el entorno virtual
    echo Intente ejecutar como Administrador
    goto :fin
)
echo [OK] Entorno creado

echo [2/3] Activando entorno...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] No se pudo activar el entorno
    goto :fin
)
echo [OK] Entorno activado

echo [3/3] Instalando dependencias...
pip install --upgrade pip --quiet
pip install -r app\requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] No se pudieron instalar dependencias
    echo Verifique su conexion a internet
    goto :fin
)
echo [OK] Dependencias instaladas

echo.
echo ==============================================
echo [OK] Configuracion completada!
echo ==============================================
echo.

:ejecutar
echo Activando entorno...
call venv\Scripts\activate.bat

echo.
echo Iniciando POS Ferias...
echo.

cd app
python main.py
set APP_ERROR=%errorlevel%
cd ..

echo.
if %APP_ERROR% neq 0 (
    echo ==============================================
    echo [ERROR] La aplicacion se cerro con error %APP_ERROR%
    echo ==============================================
    echo.
    echo Posibles soluciones:
    echo   - Elimine la carpeta 'venv' y ejecute de nuevo
    echo   - Verifique que tiene Python 3.10 o superior
) else (
    echo POS Ferias se cerro correctamente.
)

:fin
echo.
echo Esta ventana permanecera abierta.
echo Escriba 'exit' para cerrarla.
