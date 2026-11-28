#!/bin/bash
# Script de instalación para Linux/macOS
# POS Ferias - Sistema de Punto de Venta

echo "=============================================="
echo "  POS Ferias - Instalación"
echo "=============================================="
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 no está instalado"
    echo "Por favor instale Python 3.10 o superior"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "Python encontrado: versión $PYTHON_VERSION"

# Crear entorno virtual
echo ""
echo "Creando entorno virtual..."
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
echo ""
echo "Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt

# Crear directorios necesarios
mkdir -p data
mkdir -p assets

echo ""
echo "=============================================="
echo "  Instalación completada!"
echo "=============================================="
echo ""
echo "Para ejecutar el sistema:"
echo "  1. Activar entorno: source venv/bin/activate"
echo "  2. Ejecutar: python main.py"
echo ""
echo "Usuario por defecto: admin / admin123"
echo ""
