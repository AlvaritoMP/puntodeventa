# Cómo Generar el Ejecutable .exe para Windows

## Requisitos

1. **Windows 10/11** (el ejecutable debe generarse desde Windows)
2. **Python 3.10 o superior** instalado desde [python.org](https://www.python.org/downloads/)
   - Durante la instalación, marcar "Add Python to PATH"

## Pasos para Generar el Ejecutable

### Método 1: Usar el script automático (Recomendado)

1. Abra una terminal CMD o PowerShell en la carpeta del proyecto
2. Ejecute:
   ```batch
   build_exe.bat
   ```
3. Espere a que termine el proceso (puede tardar varios minutos)
4. El ejecutable estará en: `dist\POS_Ferias\`

### Método 2: Comandos manuales

```batch
REM Instalar dependencias
pip install -r requirements.txt
pip install pyinstaller

REM Crear directorios
mkdir assets
mkdir data

REM Generar ejecutable
pyinstaller --noconfirm --onedir --windowed ^
    --name "POS_Ferias" ^
    --add-data "assets;assets" ^
    --hidden-import "PIL._tkinter_finder" ^
    --hidden-import "customtkinter" ^
    --hidden-import "bcrypt" ^
    --hidden-import "openpyxl" ^
    --hidden-import "reportlab" ^
    --hidden-import "matplotlib" ^
    --collect-all "customtkinter" ^
    main.py
```

### Método 3: Usar el spec file

```batch
pip install -r requirements.txt
pip install pyinstaller
pyinstaller POS_Ferias.spec
```

## Resultado

Después de la compilación exitosa:

- **Carpeta ejecutable**: `dist\POS_Ferias\`
- **Ejecutable principal**: `dist\POS_Ferias\POS_Ferias.exe`

## Distribución

1. Copie toda la carpeta `dist\POS_Ferias\` a un USB o compártala
2. El usuario final solo necesita ejecutar `POS_Ferias.exe`
3. No se requiere instalar Python en la PC destino

## Notas Importantes

- La base de datos se crea automáticamente en `data\` al primer inicio
- Para actualizar el software, reemplace todos los archivos EXCEPTO la carpeta `data\`
- El ejecutable es 100% portable: funciona desde USB, disco externo, etc.

## Solución de Problemas

### Error: "Python no encontrado"
- Reinstale Python marcando "Add Python to PATH"
- O use la ruta completa: `C:\Users\[Usuario]\AppData\Local\Programs\Python\Python310\python.exe`

### Error: "Module not found"
- Ejecute: `pip install -r requirements.txt`

### El ejecutable no inicia
- Verifique que toda la carpeta `dist\POS_Ferias\` esté copiada completa
- No mueva solo el archivo .exe, debe ir con la carpeta `_internal`

### Antivirus bloquea el ejecutable
- Algunos antivirus pueden marcar falsos positivos
- Agregue la carpeta a las exclusiones del antivirus
