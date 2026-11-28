@echo off
REM Script para generar el ejecutable de POS Ferias
REM Requiere Python y PyInstaller instalados

echo ==============================================
echo   POS Ferias - Generador de Ejecutable
echo ==============================================
echo.

REM Verificar Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python no esta instalado
    pause
    exit /b 1
)

REM Instalar PyInstaller si no está
pip show pyinstaller >nul 2>nul
if %errorlevel% neq 0 (
    echo Instalando PyInstaller...
    pip install pyinstaller
)

REM Instalar dependencias
echo.
echo Instalando dependencias...
pip install -r requirements.txt

REM Crear directorios necesarios
if not exist assets mkdir assets
if not exist data mkdir data

REM Limpiar builds anteriores
echo.
echo Limpiando builds anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Generar ejecutable
echo.
echo Generando ejecutable...
pyinstaller --noconfirm --onedir --windowed ^
    --name "POS_Ferias" ^
    --add-data "assets;assets" ^
    --add-data "data;data" ^
    --hidden-import "customtkinter" ^
    --hidden-import "bcrypt" ^
    --hidden-import "openpyxl" ^
    --hidden-import "reportlab" ^
    --collect-all "customtkinter" ^
    main.py

REM Verificar si se generó correctamente
if exist "dist\POS_Ferias\POS_Ferias.exe" (
    echo.
    echo ==============================================
    echo   Ejecutable generado exitosamente!
    echo ==============================================
    echo.
    echo Ubicacion: dist\POS_Ferias\
    echo.
    echo Puede copiar toda la carpeta dist\POS_Ferias
    echo a cualquier PC Windows y ejecutar POS_Ferias.exe
    echo.
) else (
    echo.
    echo ERROR: No se pudo generar el ejecutable
    echo Revise los errores anteriores
)

pause
