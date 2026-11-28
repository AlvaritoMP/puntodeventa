"""
Servicio de gestión de ventas
"""
from typing import Optional, List, Tuple
from datetime import datetime
from database import get_db, NotaVenta, DetalleVenta, Cliente, ItemVenta


class VentaService:
    @staticmethod
    def obtener_siguiente_numero() -> str:
        """Obtiene el siguiente número de nota disponible"""
        with get_db() as conn:
            cursor = conn.execute("SELECT valor FROM configuracion WHERE clave = 'nota_prefix'")
            row = cursor.fetchone()
            prefix = row['valor'] if row else "P001"
            
            cursor = conn.execute("""
                SELECT numero FROM notas_venta 
                WHERE numero LIKE ? 
                ORDER BY id DESC LIMIT 1
            """, (f"{prefix}-%",))
            row = cursor.fetchone()
            
            if row:
                ultimo = int(row['numero'].split('-')[1])
                siguiente = ultimo + 1
            else:
                siguiente = 1
            
            return f"{prefix}-{siguiente:04d}"
    
    @staticmethod
    def obtener_o_crear_cliente(nombre: str, dni: str, correo: str) -> Optional[int]:
        """Obtiene o crea un cliente y retorna su ID"""
        if not nombre.strip():
            return None
        
        with get_db() as conn:
            if dni.strip():
                cursor = conn.execute("SELECT id FROM clientes WHERE dni = ?", (dni,))
                row = cursor.fetchone()
                if row:
                    conn.execute("""
                        UPDATE clientes SET nombre = ?, correo = ? WHERE id = ?
                    """, (nombre, correo, row['id']))
                    return row['id']
            
            cursor = conn.execute("""
                INSERT INTO clientes (nombre, dni, correo) VALUES (?, ?, ?)
            """, (nombre, dni or None, correo))
            return cursor.lastrowid
    
    @staticmethod
    def crear_venta(
        items: List[ItemVenta],
        usuario_id: int,
        cliente_nombre: str = "",
        cliente_dni: str = "",
        cliente_correo: str = "",
        feria_id: Optional[int] = None
    ) -> Tuple[bool, str, Optional[int]]:
        """Crea una nueva venta"""
        if not items:
            return False, "No hay productos en la venta", None
        
        try:
            with get_db() as conn:
                numero = VentaService.obtener_siguiente_numero()
                
                cliente_id = None
                if cliente_nombre.strip():
                    if cliente_dni.strip():
                        cursor = conn.execute("SELECT id FROM clientes WHERE dni = ?", (cliente_dni,))
                        row = cursor.fetchone()
                        if row:
                            conn.execute("""
                                UPDATE clientes SET nombre = ?, correo = ? WHERE id = ?
                            """, (cliente_nombre, cliente_correo, row['id']))
                            cliente_id = row['id']
                    
                    if cliente_id is None:
                        cursor = conn.execute("""
                            INSERT INTO clientes (nombre, dni, correo) VALUES (?, ?, ?)
                        """, (cliente_nombre, cliente_dni or None, cliente_correo))
                        cliente_id = cursor.lastrowid
                
                total = sum(item.subtotal for item in items)
                
                cursor = conn.execute("""
                    INSERT INTO notas_venta (numero, feria_id, cliente_id, usuario_id, total)
                    VALUES (?, ?, ?, ?, ?)
                """, (numero, feria_id, cliente_id, usuario_id, total))
                nota_id = cursor.lastrowid
                
                for item in items:
                    conn.execute("""
                        INSERT INTO detalle_venta (nota_id, producto_id, cantidad, precio_unitario, subtotal)
                        VALUES (?, ?, ?, ?, ?)
                    """, (nota_id, item.producto.id, item.cantidad, item.producto.precio, item.subtotal))
                
                return True, numero, nota_id
        
        except Exception as e:
            return False, f"Error al crear venta: {str(e)}", None
    
    @staticmethod
    def obtener_venta(nota_id: int) -> Optional[dict]:
        """Obtiene una venta completa con sus detalles"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT nv.*, u.nombre_completo as vendedor, c.nombre as cliente_nombre,
                       c.dni as cliente_dni, c.correo as cliente_correo, f.nombre as feria_nombre
                FROM notas_venta nv
                LEFT JOIN usuarios u ON nv.usuario_id = u.id
                LEFT JOIN clientes c ON nv.cliente_id = c.id
                LEFT JOIN ferias f ON nv.feria_id = f.id
                WHERE nv.id = ?
            """, (nota_id,))
            row = cursor.fetchone()
            
            if not row:
                return None
            
            venta = dict(row)
            
            cursor = conn.execute("""
                SELECT dv.*, p.ean, p.sku, p.descripcion, p.marca
                FROM detalle_venta dv
                JOIN productos p ON dv.producto_id = p.id
                WHERE dv.nota_id = ?
            """, (nota_id,))
            venta['detalles'] = [dict(d) for d in cursor.fetchall()]
            
            return venta
    
    @staticmethod
    def obtener_venta_por_numero(numero: str) -> Optional[dict]:
        """Obtiene una venta por su número"""
        with get_db() as conn:
            cursor = conn.execute("SELECT id FROM notas_venta WHERE numero = ?", (numero,))
            row = cursor.fetchone()
            if row:
                return VentaService.obtener_venta(row['id'])
        return None
    
    @staticmethod
    def listar_ventas(
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
        cliente: str = "",
        estado: str = "",
        limit: int = 100
    ) -> List[dict]:
        """Lista ventas con filtros"""
        query = """
            SELECT nv.*, u.nombre_completo as vendedor, c.nombre as cliente_nombre
            FROM notas_venta nv
            LEFT JOIN usuarios u ON nv.usuario_id = u.id
            LEFT JOIN clientes c ON nv.cliente_id = c.id
            WHERE 1=1
        """
        params = []
        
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
        
        query += f" ORDER BY nv.fecha DESC LIMIT {limit}"
        
        with get_db() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def anular_venta(nota_id: int, usuario_id: int) -> Tuple[bool, str]:
        """Anula una venta"""
        try:
            with get_db() as conn:
                cursor = conn.execute("SELECT * FROM notas_venta WHERE id = ?", (nota_id,))
                venta = cursor.fetchone()
                if not venta:
                    return False, "Venta no encontrada"
                
                if venta['estado'] == 'anulada':
                    return False, "La venta ya está anulada"
                
                conn.execute("UPDATE notas_venta SET estado = 'anulada' WHERE id = ?", (nota_id,))
                
                conn.execute("""
                    INSERT INTO historial_cambios (tabla, registro_id, accion, usuario_id, datos_anteriores)
                    VALUES (?, ?, ?, ?, ?)
                """, ('notas_venta', nota_id, 'anular', usuario_id, str(dict(venta))))
                
                return True, "Venta anulada correctamente"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def ventas_del_dia() -> dict:
        """Obtiene estadísticas de ventas del día"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT COUNT(*) as cantidad, COALESCE(SUM(total), 0) as total
                FROM notas_venta
                WHERE DATE(fecha) = DATE('now') AND estado = 'activa'
            """)
            return dict(cursor.fetchone())
    
    @staticmethod
    def ventas_periodo(fecha_desde: datetime, fecha_hasta: datetime) -> dict:
        """Obtiene estadísticas de ventas de un período"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT COUNT(*) as cantidad, COALESCE(SUM(total), 0) as total
                FROM notas_venta
                WHERE DATE(fecha) BETWEEN DATE(?) AND DATE(?)
                AND estado = 'activa'
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return dict(cursor.fetchone())
