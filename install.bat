@echo off
REM Script de instalación para Windows
REM POS Ferias - Sistema de Punto de Venta

echo ==============================================
echo   POS Ferias - Instalacion
echo ==============================================
echo.

REM Verificar Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python no esta instalado
    echo Por favor instale Python 3.10 o superior desde python.org
    echo Asegurese de marcar "Add Python to PATH" durante la instalacion
    pause
    exit /b 1
)

python --version
echo.

REM Crear entorno virtual
echo Creando entorno virtual...
python -m venv venv

REM Activar entorno virtual
call venv\Scripts\activate.bat

REM Instalar dependencias
echo.
echo Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt

REM Crear directorios necesarios
if not exist data mkdir data
if not exist assets mkdir assets

echo.
echo ==============================================
echo   Instalacion completada!
echo ==============================================
echo.
echo Para ejecutar el sistema:
echo   1. Doble click en run.bat
echo   O manualmente:
echo   1. Abrir CMD en esta carpeta
echo   2. Ejecutar: venv\Scripts\activate
echo   3. Ejecutar: python main.py
echo.
echo Usuario por defecto: admin / admin123
echo.
pause
