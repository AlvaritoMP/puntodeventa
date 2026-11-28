"""
Servicio de configuración del sistema
"""
from typing import Optional, List, Tuple
from datetime import datetime
from database import get_db


class ConfigService:
    @staticmethod
    def obtener(clave: str) -> Optional[str]:
        """Obtiene un valor de configuración"""
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT valor FROM configuracion WHERE clave = ?", 
                (clave,)
            )
            row = cursor.fetchone()
            return row['valor'] if row else None
    
    @staticmethod
    def establecer(clave: str, valor: str, descripcion: str = "") -> bool:
        """Establece un valor de configuración"""
        try:
            with get_db() as conn:
                cursor = conn.execute(
                    "SELECT id FROM configuracion WHERE clave = ?",
                    (clave,)
                )
                if cursor.fetchone():
                    conn.execute(
                        "UPDATE configuracion SET valor = ? WHERE clave = ?",
                        (valor, clave)
                    )
                else:
                    conn.execute(
                        "INSERT INTO configuracion (clave, valor, descripcion) VALUES (?, ?, ?)",
                        (clave, valor, descripcion)
                    )
                return True
        except Exception:
            return False
    
    @staticmethod
    def listar_todas() -> List[dict]:
        """Lista todas las configuraciones"""
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT clave, valor, descripcion FROM configuracion ORDER BY clave"
            )
            return [dict(row) for row in cursor.fetchall()]


class FeriaService:
    @staticmethod
    def obtener_activa() -> Optional[dict]:
        """Obtiene la feria actualmente activa"""
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM ferias WHERE activa = 1 ORDER BY id DESC LIMIT 1"
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def listar_todas() -> List[dict]:
        """Lista todas las ferias"""
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM ferias ORDER BY fecha_inicio DESC"
            )
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def crear(nombre: str, ubicacion: str, fecha_inicio: datetime, 
              fecha_fin: datetime) -> Tuple[bool, str, Optional[int]]:
        """Crea una nueva feria"""
        try:
            with get_db() as conn:
                cursor = conn.execute("""
                    INSERT INTO ferias (nombre, ubicacion, fecha_inicio, fecha_fin, activa)
                    VALUES (?, ?, ?, ?, 0)
                """, (nombre, ubicacion, fecha_inicio.strftime('%Y-%m-%d'), 
                      fecha_fin.strftime('%Y-%m-%d')))
                return True, "Feria creada", cursor.lastrowid
        except Exception as e:
            return False, f"Error: {str(e)}", None
    
    @staticmethod
    def actualizar(feria_id: int, nombre: str, ubicacion: str,
                   fecha_inicio: datetime, fecha_fin: datetime) -> Tuple[bool, str]:
        """Actualiza una feria existente"""
        try:
            with get_db() as conn:
                conn.execute("""
                    UPDATE ferias SET nombre = ?, ubicacion = ?, 
                    fecha_inicio = ?, fecha_fin = ?
                    WHERE id = ?
                """, (nombre, ubicacion, fecha_inicio.strftime('%Y-%m-%d'),
                      fecha_fin.strftime('%Y-%m-%d'), feria_id))
                return True, "Feria actualizada"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def activar(feria_id: int) -> Tuple[bool, str]:
        """Activa una feria (y desactiva las demás)"""
        try:
            with get_db() as conn:
                conn.execute("UPDATE ferias SET activa = 0")
                conn.execute("UPDATE ferias SET activa = 1 WHERE id = ?", (feria_id,))
                return True, "Feria activada"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def eliminar(feria_id: int) -> Tuple[bool, str]:
        """Elimina una feria (si no tiene ventas)"""
        try:
            with get_db() as conn:
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM notas_venta WHERE feria_id = ?",
                    (feria_id,)
                )
                if cursor.fetchone()[0] > 0:
                    return False, "No se puede eliminar: la feria tiene ventas asociadas"
                
                conn.execute("DELETE FROM ferias WHERE id = ?", (feria_id,))
                return True, "Feria eliminada"
        except Exception as e:
            return False, f"Error: {str(e)}"
