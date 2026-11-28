"""
Conexión a la base de datos SQLite
"""
import sqlite3
from contextlib import contextmanager
from config import DATABASE_PATH


def get_connection():
    """Obtiene una conexión a la base de datos"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    """Context manager para conexiones a la base de datos"""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def execute_query(query: str, params: tuple = ()):
    """Ejecuta una query y retorna los resultados"""
    with get_db() as conn:
        cursor = conn.execute(query, params)
        return cursor.fetchall()


def execute_insert(query: str, params: tuple = ()):
    """Ejecuta un INSERT y retorna el ID insertado"""
    with get_db() as conn:
        cursor = conn.execute(query, params)
        return cursor.lastrowid


def execute_update(query: str, params: tuple = ()):
    """Ejecuta un UPDATE/DELETE y retorna filas afectadas"""
    with get_db() as conn:
        cursor = conn.execute(query, params)
        return cursor.rowcount
