"""
Inicialización de la base de datos
"""
import sqlite3
import bcrypt
from datetime import datetime
from config import DATABASE_PATH, DEFAULT_ADMIN_USER, DEFAULT_ADMIN_PASS
import os

SCHEMA = """
-- Tabla de usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    nombre_completo TEXT,
    rol TEXT NOT NULL DEFAULT 'vendedor',
    activo INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de productos
-- Nota: EAN y SKU son únicos solo cuando no están vacíos
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ean TEXT,
    sku TEXT,
    descripcion TEXT NOT NULL,
    precio REAL NOT NULL DEFAULT 0,
    categoria TEXT,
    marca TEXT,
    division TEXT,
    stock INTEGER DEFAULT 0,
    activo INTEGER DEFAULT 1
);

-- Índices únicos parciales (solo para valores no vacíos)
CREATE UNIQUE INDEX IF NOT EXISTS idx_productos_ean_unique 
ON productos(ean) WHERE ean IS NOT NULL AND ean != '';

CREATE UNIQUE INDEX IF NOT EXISTS idx_productos_sku_unique 
ON productos(sku) WHERE sku IS NOT NULL AND sku != '';

-- Tabla de clientes
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    dni TEXT,
    correo TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_clientes_dni_unique
ON clientes(dni) WHERE dni IS NOT NULL AND dni != '';

-- Tabla de ferias
CREATE TABLE IF NOT EXISTS ferias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    ubicacion TEXT,
    fecha_inicio DATE,
    fecha_fin DATE,
    activa INTEGER DEFAULT 1
);

-- Tabla de notas de venta
CREATE TABLE IF NOT EXISTS notas_venta (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero TEXT UNIQUE NOT NULL,
    feria_id INTEGER,
    cliente_id INTEGER,
    usuario_id INTEGER NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total REAL NOT NULL DEFAULT 0,
    estado TEXT DEFAULT 'activa',
    FOREIGN KEY (feria_id) REFERENCES ferias(id),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

-- Tabla de detalle de venta
CREATE TABLE IF NOT EXISTS detalle_venta (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nota_id INTEGER NOT NULL,
    producto_id INTEGER NOT NULL,
    cantidad INTEGER NOT NULL DEFAULT 1,
    precio_unitario REAL NOT NULL,
    subtotal REAL NOT NULL,
    FOREIGN KEY (nota_id) REFERENCES notas_venta(id) ON DELETE CASCADE,
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

-- Tabla de historial de cambios
CREATE TABLE IF NOT EXISTS historial_cambios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tabla TEXT NOT NULL,
    registro_id INTEGER NOT NULL,
    accion TEXT NOT NULL,
    usuario_id INTEGER,
    datos_anteriores TEXT,
    datos_nuevos TEXT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

-- Tabla de configuración
CREATE TABLE IF NOT EXISTS configuracion (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    clave TEXT UNIQUE NOT NULL,
    valor TEXT,
    descripcion TEXT
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_productos_ean ON productos(ean);
CREATE INDEX IF NOT EXISTS idx_productos_sku ON productos(sku);
CREATE INDEX IF NOT EXISTS idx_notas_numero ON notas_venta(numero);
CREATE INDEX IF NOT EXISTS idx_notas_fecha ON notas_venta(fecha);
CREATE INDEX IF NOT EXISTS idx_clientes_dni ON clientes(dni);
"""


def init_database():
    """Inicializa la base de datos con el esquema"""
    os.makedirs(DATABASE_PATH.parent, exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.executescript(SCHEMA)
    
    try:
        cursor.execute("DROP INDEX IF EXISTS sqlite_autoindex_productos_1")
        cursor.execute("DROP INDEX IF EXISTS sqlite_autoindex_productos_2")
    except:
        pass
    
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        password_hash = bcrypt.hashpw(
            DEFAULT_ADMIN_PASS.encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        cursor.execute("""
            INSERT INTO usuarios (username, password_hash, nombre_completo, rol)
            VALUES (?, ?, ?, ?)
        """, (DEFAULT_ADMIN_USER, password_hash, "Administrador", "admin"))
        print(f"Usuario admin creado: {DEFAULT_ADMIN_USER} / {DEFAULT_ADMIN_PASS}")
    
    cursor.execute("SELECT COUNT(*) FROM configuracion")
    if cursor.fetchone()[0] == 0:
        configs = [
            ("empresa_nombre", "Mi Empresa", "Nombre de la empresa"),
            ("empresa_ruc", "", "RUC de la empresa"),
            ("empresa_direccion", "", "Dirección de la empresa"),
            ("empresa_telefono", "", "Teléfono de la empresa"),
            ("nota_prefix", "P001", "Prefijo para números de nota"),
            ("impresora_nombre", "", "Nombre de la impresora"),
            ("impresora_ancho", "80", "Ancho de ticket en mm"),
        ]
        cursor.executemany("""
            INSERT INTO configuracion (clave, valor, descripcion)
            VALUES (?, ?, ?)
        """, configs)
    
    conn.commit()
    conn.close()
    print("Base de datos inicializada correctamente")


def reset_database():
    """Elimina y recrea la base de datos (solo desarrollo)"""
    if DATABASE_PATH.exists():
        os.remove(DATABASE_PATH)
    init_database()


if __name__ == "__main__":
    init_database()
