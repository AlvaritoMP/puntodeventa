#!/bin/bash
# Script para ejecutar POS Ferias en Linux/macOS
cd "$(dirname "$0")"
source venv/bin/activate
python main.py
