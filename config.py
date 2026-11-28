"""
Configuración global del sistema POS Ferias
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.absolute()
DATABASE_PATH = BASE_DIR / "data" / "pos_ferias.db"
ASSETS_PATH = BASE_DIR / "assets"

os.makedirs(BASE_DIR / "data", exist_ok=True)
os.makedirs(ASSETS_PATH, exist_ok=True)

APP_NAME = "POS Ferias - Sistema de Punto de Venta"
APP_VERSION = "1.0.0"

NOTA_PREFIX = "P001"

THEME_COLOR = "#1a73e8"
SUCCESS_COLOR = "#34a853"
ERROR_COLOR = "#ea4335"
WARNING_COLOR = "#fbbc04"

FONT_FAMILY = "Segoe UI"
FONT_SIZE_SMALL = 11
FONT_SIZE_NORMAL = 13
FONT_SIZE_LARGE = 16
FONT_SIZE_TITLE = 24

PRINTER_VENDOR_ID = 0x0000
PRINTER_PRODUCT_ID = 0x0000
TICKET_WIDTH = 80

DEFAULT_ADMIN_USER = "admin"
DEFAULT_ADMIN_PASS = "admin123"
