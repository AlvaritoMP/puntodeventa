"""
Servicio de gestión de boletas/historial
"""
import json
from typing import List, Tuple, Optional
from datetime import datetime
from database import get_db


class BoletaService:
    @staticmethod
    def buscar_boletas(
        numero: str = "",
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
        cliente: str = "",
        estado: str = "",
        limit: int = 100
    ) -> List[dict]:
        """Busca boletas con múltiples filtros"""
        query = """
            SELECT nv.id, nv.numero, nv.fecha, nv.total, nv.estado,
                   u.nombre_completo as vendedor,
                   c.nombre as cliente_nombre, c.dni as cliente_dni,
                   f.nombre as feria_nombre
            FROM notas_venta nv
            LEFT JOIN usuarios u ON nv.usuario_id = u.id
            LEFT JOIN clientes c ON nv.cliente_id = c.id
            LEFT JOIN ferias f ON nv.feria_id = f.id
            WHERE 1=1
        """
        params = []
        
        if numero:
            query += " AND nv.numero LIKE ?"
            params.append(f"%{numero}%")
        
        if fecha_desde:
            query += " AND DATE(nv.fecha) >= DATE(?)"
            params.append(fecha_desde.strftime('%Y-%m-%d'))
        
        if fecha_hasta:
            query += " AND DATE(nv.fecha) <= DATE(?)"
            params.append(fecha_hasta.strftime('%Y-%m-%d'))
        
        if cliente:
            query += " AND (c.nombre LIKE ? OR c.dni LIKE ?)"
            params.extend([f"%{cliente}%", f"%{cliente}%"])
        
        if estado:
            query += " AND nv.estado = ?"
            params.append(estado)
        
        query += f" ORDER BY nv.fecha DESC, nv.id DESC LIMIT {limit}"
        
        with get_db() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def obtener_detalle(nota_id: int) -> Optional[dict]:
        """Obtiene el detalle completo de una boleta"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT nv.*, 
                       u.nombre_completo as vendedor,
                       c.nombre as cliente_nombre, c.dni as cliente_dni, c.correo as cliente_correo,
                       f.nombre as feria_nombre, f.ubicacion as feria_ubicacion
                FROM notas_venta nv
                LEFT JOIN usuarios u ON nv.usuario_id = u.id
                LEFT JOIN clientes c ON nv.cliente_id = c.id
                LEFT JOIN ferias f ON nv.feria_id = f.id
                WHERE nv.id = ?
            """, (nota_id,))
            row = cursor.fetchone()
            
            if not row:
                return None
            
            boleta = dict(row)
            
            cursor = conn.execute("""
                SELECT dv.cantidad, dv.precio_unitario, dv.subtotal,
                       p.ean, p.sku, p.descripcion, p.marca
                FROM detalle_venta dv
                JOIN productos p ON dv.producto_id = p.id
                WHERE dv.nota_id = ?
            """, (nota_id,))
            boleta['items'] = [dict(d) for d in cursor.fetchall()]
            
            return boleta
    
    @staticmethod
    def editar_boleta(
        nota_id: int, 
        cliente_nombre: str,
        cliente_dni: str,
        cliente_correo: str,
        usuario_id: int
    ) -> Tuple[bool, str]:
        """Edita los datos de cliente de una boleta"""
        try:
            with get_db() as conn:
                cursor = conn.execute("SELECT * FROM notas_venta WHERE id = ?", (nota_id,))
                nota = cursor.fetchone()
                if not nota:
                    return False, "Boleta no encontrada"
                
                datos_anteriores = dict(nota)
                
                cliente_id = nota['cliente_id']
                if cliente_nombre.strip():
                    if cliente_id:
                        conn.execute("""
                            UPDATE clientes SET nombre = ?, dni = ?, correo = ?
                            WHERE id = ?
                        """, (cliente_nombre, cliente_dni, cliente_correo, cliente_id))
                    else:
                        cursor = conn.execute("""
                            INSERT INTO clientes (nombre, dni, correo) VALUES (?, ?, ?)
                        """, (cliente_nombre, cliente_dni, cliente_correo))
                        cliente_id = cursor.lastrowid
                        conn.execute("""
                            UPDATE notas_venta SET cliente_id = ? WHERE id = ?
                        """, (cliente_id, nota_id))
                
                conn.execute("""
                    INSERT INTO historial_cambios 
                    (tabla, registro_id, accion, usuario_id, datos_anteriores, datos_nuevos)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    'notas_venta', nota_id, 'editar', usuario_id,
                    json.dumps(datos_anteriores, default=str),
                    json.dumps({'cliente_nombre': cliente_nombre, 'cliente_dni': cliente_dni, 
                               'cliente_correo': cliente_correo}, default=str)
                ))
                
                return True, "Boleta actualizada"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def anular_boleta(nota_id: int, usuario_id: int) -> Tuple[bool, str]:
        """Anula una boleta (solo admin)"""
        try:
            with get_db() as conn:
                cursor = conn.execute("SELECT * FROM notas_venta WHERE id = ?", (nota_id,))
                nota = cursor.fetchone()
                if not nota:
                    return False, "Boleta no encontrada"
                
                if nota['estado'] == 'anulada':
                    return False, "La boleta ya está anulada"
                
                conn.execute("""
                    UPDATE notas_venta SET estado = 'anulada' WHERE id = ?
                """, (nota_id,))
                
                conn.execute("""
                    INSERT INTO historial_cambios 
                    (tabla, registro_id, accion, usuario_id, datos_anteriores)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    'notas_venta', nota_id, 'anular', usuario_id,
                    json.dumps(dict(nota), default=str)
                ))
                
                return True, "Boleta anulada correctamente"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def obtener_historial_cambios(nota_id: int) -> List[dict]:
        """Obtiene el historial de cambios de una boleta"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT h.*, u.nombre_completo as usuario_nombre
                FROM historial_cambios h
                LEFT JOIN usuarios u ON h.usuario_id = u.id
                WHERE h.tabla = 'notas_venta' AND h.registro_id = ?
                ORDER BY h.fecha DESC
            """, (nota_id,))
            return [dict(row) for row in cursor.fetchall()]
