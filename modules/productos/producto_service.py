"""
Servicio de gestión de productos
"""
from typing import Optional, List, Tuple
from database import get_db, Producto


class ProductoService:
    @staticmethod
    def buscar_por_ean(ean: str) -> Optional[Producto]:
        """Busca un producto por código EAN"""
        ean = ean.strip() if ean else ''
        if not ean:
            return None
        
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM productos WHERE ean = ? AND activo = 1",
                (ean,)
            )
            row = cursor.fetchone()
            if row:
                return Producto(
                    id=row['id'],
                    ean=row['ean'] or '',
                    sku=row['sku'] or '',
                    descripcion=row['descripcion'],
                    precio=row['precio'],
                    categoria=row['categoria'] or '',
                    marca=row['marca'] or '',
                    division=row['division'] or '',
                    stock=row['stock'] or 0,
                    activo=bool(row['activo'])
                )
        return None
    
    @staticmethod
    def buscar_por_sku(sku: str) -> Optional[Producto]:
        """Busca un producto por SKU"""
        sku = sku.strip() if sku else ''
        if not sku:
            return None
            
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM productos WHERE sku = ? AND activo = 1",
                (sku,)
            )
            row = cursor.fetchone()
            if row:
                return Producto(
                    id=row['id'],
                    ean=row['ean'] or '',
                    sku=row['sku'] or '',
                    descripcion=row['descripcion'],
                    precio=row['precio'],
                    categoria=row['categoria'] or '',
                    marca=row['marca'] or '',
                    division=row['division'] or '',
                    stock=row['stock'] or 0,
                    activo=bool(row['activo'])
                )
        return None
    
    @staticmethod
    def buscar(termino: str, limit: int = 50) -> List[Producto]:
        """Busca productos por descripción, EAN o SKU"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT * FROM productos 
                WHERE activo = 1 AND (
                    descripcion LIKE ? OR ean LIKE ? OR sku LIKE ?
                )
                ORDER BY descripcion
                LIMIT ?
            """, (f"%{termino}%", f"%{termino}%", f"%{termino}%", limit))
            
            return [
                Producto(
                    id=row['id'],
                    ean=row['ean'] or '',
                    sku=row['sku'] or '',
                    descripcion=row['descripcion'],
                    precio=row['precio'],
                    categoria=row['categoria'] or '',
                    marca=row['marca'] or '',
                    division=row['division'] or '',
                    stock=row['stock'] or 0,
                    activo=bool(row['activo'])
                )
                for row in cursor.fetchall()
            ]
    
    @staticmethod
    def obtener_por_id(producto_id: int) -> Optional[Producto]:
        """Obtiene un producto por ID"""
        with get_db() as conn:
            cursor = conn.execute("SELECT * FROM productos WHERE id = ?", (producto_id,))
            row = cursor.fetchone()
            if row:
                return Producto(
                    id=row['id'],
                    ean=row['ean'] or '',
                    sku=row['sku'] or '',
                    descripcion=row['descripcion'],
                    precio=row['precio'],
                    categoria=row['categoria'] or '',
                    marca=row['marca'] or '',
                    division=row['division'] or '',
                    stock=row['stock'] or 0,
                    activo=bool(row['activo'])
                )
        return None
    
    @staticmethod
    def listar_todos(solo_activos: bool = True) -> List[Producto]:
        """Lista todos los productos"""
        with get_db() as conn:
            if solo_activos:
                cursor = conn.execute("SELECT * FROM productos WHERE activo = 1 ORDER BY descripcion")
            else:
                cursor = conn.execute("SELECT * FROM productos ORDER BY descripcion")
            
            return [
                Producto(
                    id=row['id'],
                    ean=row['ean'] or '',
                    sku=row['sku'] or '',
                    descripcion=row['descripcion'],
                    precio=row['precio'],
                    categoria=row['categoria'] or '',
                    marca=row['marca'] or '',
                    division=row['division'] or '',
                    stock=row['stock'] or 0,
                    activo=bool(row['activo'])
                )
                for row in cursor.fetchall()
            ]
    
    @staticmethod
    def crear(producto: Producto) -> Tuple[bool, str, Optional[int]]:
        """Crea un nuevo producto"""
        try:
            ean = producto.ean.strip() if producto.ean else None
            sku = producto.sku.strip() if producto.sku else None
            
            if ean == '':
                ean = None
            if sku == '':
                sku = None
            
            with get_db() as conn:
                cursor = conn.execute("""
                    INSERT INTO productos (ean, sku, descripcion, precio, categoria, marca, division, stock)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    ean, sku, producto.descripcion,
                    producto.precio, producto.categoria, producto.marca,
                    producto.division, producto.stock
                ))
                return True, "Producto creado", cursor.lastrowid
        except Exception as e:
            if "UNIQUE constraint" in str(e):
                return False, "Ya existe un producto con ese EAN o SKU", None
            return False, f"Error: {str(e)}", None
    
    @staticmethod
    def actualizar(producto: Producto) -> Tuple[bool, str]:
        """Actualiza un producto existente"""
        try:
            ean = producto.ean.strip() if producto.ean else None
            sku = producto.sku.strip() if producto.sku else None
            
            if ean == '':
                ean = None
            if sku == '':
                sku = None
                
            with get_db() as conn:
                conn.execute("""
                    UPDATE productos 
                    SET ean = ?, sku = ?, descripcion = ?, precio = ?,
                        categoria = ?, marca = ?, division = ?, stock = ?, activo = ?
                    WHERE id = ?
                """, (
                    ean, sku, producto.descripcion,
                    producto.precio, producto.categoria, producto.marca,
                    producto.division, producto.stock, int(producto.activo),
                    producto.id
                ))
                return True, "Producto actualizado"
        except Exception as e:
            if "UNIQUE constraint" in str(e):
                return False, "Ya existe un producto con ese EAN o SKU"
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def eliminar(producto_id: int) -> Tuple[bool, str]:
        """Desactiva un producto"""
        try:
            with get_db() as conn:
                conn.execute("UPDATE productos SET activo = 0 WHERE id = ?", (producto_id,))
                return True, "Producto eliminado"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def contar_productos() -> int:
        """Cuenta el total de productos activos"""
        with get_db() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM productos WHERE activo = 1")
            return cursor.fetchone()[0]
