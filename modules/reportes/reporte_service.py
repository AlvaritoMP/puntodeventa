"""
Servicio de reportes y estadísticas
"""
from typing import List, Tuple
from datetime import datetime, timedelta
from database import get_db


class ReporteService:
    @staticmethod
    def ventas_por_periodo(fecha_desde: datetime, fecha_hasta: datetime) -> dict:
        """Obtiene estadísticas de ventas de un período"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total_ventas,
                    COALESCE(SUM(total), 0) as monto_total,
                    COALESCE(AVG(total), 0) as ticket_promedio,
                    COALESCE(MAX(total), 0) as venta_maxima,
                    COALESCE(MIN(total), 0) as venta_minima
                FROM notas_venta
                WHERE DATE(fecha) BETWEEN DATE(?) AND DATE(?)
                AND estado = 'activa'
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return dict(cursor.fetchone())
    
    @staticmethod
    def ventas_del_dia() -> dict:
        """Resumen de ventas del día actual"""
        return ReporteService.ventas_por_periodo(datetime.now(), datetime.now())
    
    @staticmethod
    def ventas_semana() -> dict:
        """Resumen de ventas de la semana actual"""
        hoy = datetime.now()
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        return ReporteService.ventas_por_periodo(inicio_semana, hoy)
    
    @staticmethod
    def ventas_mes() -> dict:
        """Resumen de ventas del mes actual"""
        hoy = datetime.now()
        inicio_mes = hoy.replace(day=1)
        return ReporteService.ventas_por_periodo(inicio_mes, hoy)
    
    @staticmethod
    def productos_mas_vendidos(fecha_desde: datetime, fecha_hasta: datetime, limit: int = 10) -> List[dict]:
        """Top productos más vendidos en un período"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT p.descripcion, p.marca, p.sku,
                       SUM(dv.cantidad) as cantidad_vendida,
                       SUM(dv.subtotal) as monto_total
                FROM detalle_venta dv
                JOIN productos p ON dv.producto_id = p.id
                JOIN notas_venta nv ON dv.nota_id = nv.id
                WHERE DATE(nv.fecha) BETWEEN DATE(?) AND DATE(?)
                AND nv.estado = 'activa'
                GROUP BY p.id
                ORDER BY cantidad_vendida DESC
                LIMIT ?
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d'), limit))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def ventas_por_vendedor(fecha_desde: datetime, fecha_hasta: datetime) -> List[dict]:
        """Ventas agrupadas por vendedor"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT u.nombre_completo as vendedor,
                       COUNT(*) as cantidad_ventas,
                       SUM(nv.total) as monto_total
                FROM notas_venta nv
                JOIN usuarios u ON nv.usuario_id = u.id
                WHERE DATE(nv.fecha) BETWEEN DATE(?) AND DATE(?)
                AND nv.estado = 'activa'
                GROUP BY u.id
                ORDER BY monto_total DESC
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def ventas_por_dia(fecha_desde: datetime, fecha_hasta: datetime) -> List[dict]:
        """Ventas agrupadas por día para gráficos"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT DATE(fecha) as fecha,
                       COUNT(*) as cantidad,
                       SUM(total) as monto
                FROM notas_venta
                WHERE DATE(fecha) BETWEEN DATE(?) AND DATE(?)
                AND estado = 'activa'
                GROUP BY DATE(fecha)
                ORDER BY fecha
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def ventas_por_categoria(fecha_desde: datetime, fecha_hasta: datetime) -> List[dict]:
        """Ventas agrupadas por categoría de producto"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT COALESCE(p.categoria, 'Sin categoría') as categoria,
                       SUM(dv.cantidad) as cantidad,
                       SUM(dv.subtotal) as monto
                FROM detalle_venta dv
                JOIN productos p ON dv.producto_id = p.id
                JOIN notas_venta nv ON dv.nota_id = nv.id
                WHERE DATE(nv.fecha) BETWEEN DATE(?) AND DATE(?)
                AND nv.estado = 'activa'
                GROUP BY p.categoria
                ORDER BY monto DESC
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def ventas_por_marca(fecha_desde: datetime, fecha_hasta: datetime) -> List[dict]:
        """Ventas agrupadas por marca"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT COALESCE(p.marca, 'Sin marca') as marca,
                       SUM(dv.cantidad) as cantidad,
                       SUM(dv.subtotal) as monto
                FROM detalle_venta dv
                JOIN productos p ON dv.producto_id = p.id
                JOIN notas_venta nv ON dv.nota_id = nv.id
                WHERE DATE(nv.fecha) BETWEEN DATE(?) AND DATE(?)
                AND nv.estado = 'activa'
                GROUP BY p.marca
                ORDER BY monto DESC
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def datos_exportacion(fecha_desde: datetime, fecha_hasta: datetime) -> List[dict]:
        """Datos completos para exportación a Excel"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT nv.numero, nv.fecha, nv.total, nv.estado,
                       c.nombre as cliente, c.dni as cliente_dni,
                       u.nombre_completo as vendedor,
                       p.ean, p.sku, p.descripcion as producto,
                       dv.cantidad, dv.precio_unitario, dv.subtotal
                FROM notas_venta nv
                LEFT JOIN clientes c ON nv.cliente_id = c.id
                JOIN usuarios u ON nv.usuario_id = u.id
                JOIN detalle_venta dv ON nv.id = dv.nota_id
                JOIN productos p ON dv.producto_id = p.id
                WHERE DATE(nv.fecha) BETWEEN DATE(?) AND DATE(?)
                ORDER BY nv.fecha DESC, nv.numero
            """, (fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')))
            return [dict(row) for row in cursor.fetchall()]
