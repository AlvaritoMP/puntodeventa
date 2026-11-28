#!/usr/bin/env python3
"""
Script de construcción del ejecutable POS Ferias
Genera un ejecutable portable para Windows usando PyInstaller
"""
import os
import sys
import shutil
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).parent.absolute()
DIST_DIR = BASE_DIR / "dist"
BUILD_DIR = BASE_DIR / "build"
APP_NAME = "POS_Ferias"


def install_dependencies():
    """Instala las dependencias necesarias"""
    print("Instalando dependencias...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"])
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller", "-q"])
    print("OK: Dependencias instaladas")


def prepare_directories():
    """Prepara los directorios necesarios"""
    print("Preparando directorios...")
    
    (BASE_DIR / "assets").mkdir(exist_ok=True)
    (BASE_DIR / "data").mkdir(exist_ok=True)
    
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    
    print("OK: Directorios preparados")


def build_executable():
    """Construye el ejecutable con PyInstaller"""
    print("Construyendo ejecutable...")
    
    pyinstaller_args = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name", APP_NAME,
        "--add-data", f"assets{os.pathsep}assets",
        "--hidden-import", "customtkinter",
        "--hidden-import", "bcrypt",
        "--hidden-import", "openpyxl", 
        "--hidden-import", "reportlab",
        "--hidden-import", "reportlab.graphics",
        "--hidden-import", "reportlab.lib",
        "--collect-all", "customtkinter",
        "--collect-data", "customtkinter",
    ]
    
    pyinstaller_args.append("main.py")
    
    subprocess.check_call(pyinstaller_args, cwd=BASE_DIR)
    
    print("OK: Ejecutable construido")


def copy_additional_files():
    """Copia archivos adicionales al directorio de distribución"""
    print("Copiando archivos adicionales...")
    
    dist_app = DIST_DIR / APP_NAME
    
    data_dir = dist_app / "data"
    data_dir.mkdir(exist_ok=True)
    
    assets_dir = dist_app / "assets"
    if not assets_dir.exists():
        assets_dir.mkdir(exist_ok=True)
    
    readme_content = """# POS Ferias - Sistema de Punto de Venta

## Ejecución
Ejecute POS_Ferias.exe para iniciar el sistema.

## Primer inicio
- Usuario: admin
- Contraseña: admin123

IMPORTANTE: Cambie la contraseña del administrador después del primer inicio.

## Notas
- La base de datos se creará automáticamente en la carpeta 'data'
- No elimine ningún archivo de esta carpeta
- Para actualizar, reemplace todos los archivos excepto la carpeta 'data'
"""
    
    with open(dist_app / "LEEME.txt", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print("OK: Archivos adicionales copiados")


def create_zip():
    """Crea un archivo ZIP del ejecutable"""
    print("Creando archivo ZIP...")
    
    dist_app = DIST_DIR / APP_NAME
    zip_path = BASE_DIR / f"{APP_NAME}_portable"
    
    shutil.make_archive(str(zip_path), 'zip', DIST_DIR, APP_NAME)
    
    print(f"OK: ZIP creado en {zip_path}.zip")
    return f"{zip_path}.zip"


def main():
    """Proceso principal de construcción"""
    print("=" * 50)
    print("  POS Ferias - Generador de Ejecutable")
    print("=" * 50)
    print()
    
    os.chdir(BASE_DIR)
    
    try:
        install_dependencies()
        prepare_directories()
        build_executable()
        copy_additional_files()
        zip_path = create_zip()
        
        print()
        print("=" * 50)
        print("  Construcción completada exitosamente!")
        print("=" * 50)
        print()
        print(f"Ejecutable: {DIST_DIR / APP_NAME / 'POS_Ferias.exe'}")
        print(f"ZIP portable: {zip_path}")
        print()
        print("Puede copiar la carpeta completa o el ZIP")
        print("a cualquier PC Windows y ejecutar sin instalar Python.")
        
    except subprocess.CalledProcessError as e:
        print(f"\nERROR: Falló el proceso de construcción")
        print(f"Código de error: {e.returncode}")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
