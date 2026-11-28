@echo off
chcp 65001 >nul 2>&1
title POS Ferias - Crear Acceso Directo
color 0A

echo.
echo Creando acceso directo en el Escritorio...
echo.

cd /d "%~dp0"

REM Obtener ruta del escritorio
for /f "tokens=2*" %%a in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders" /v Desktop 2^>nul') do set "desktop=%%b"

if "%desktop%"=="" (
    set "desktop=%USERPROFILE%\Desktop"
)

REM Crear VBScript para generar el acceso directo
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%desktop%\POS Ferias.lnk" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%~dp0INICIAR.bat" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%~dp0" >> CreateShortcut.vbs
echo oLink.Description = "POS Ferias - Sistema de Punto de Venta" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

cscript //nologo CreateShortcut.vbs
del CreateShortcut.vbs

echo.
echo [OK] Acceso directo creado en el Escritorio.
echo     Nombre: "POS Ferias"
echo.
pause
