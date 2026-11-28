"""
Modelos de datos del sistema POS
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class Usuario:
    id: Optional[int] = None
    username: str = ""
    password_hash: str = ""
    nombre_completo: str = ""
    rol: str = "vendedor"
    activo: bool = True
    created_at: Optional[datetime] = None


@dataclass
class Producto:
    id: Optional[int] = None
    ean: str = ""
    sku: str = ""
    descripcion: str = ""
    precio: float = 0.0
    categoria: str = ""
    marca: str = ""
    division: str = ""
    stock: int = 0
    activo: bool = True


@dataclass
class Cliente:
    id: Optional[int] = None
    nombre: str = ""
    dni: str = ""
    correo: str = ""


@dataclass
class Feria:
    id: Optional[int] = None
    nombre: str = ""
    ubicacion: str = ""
    fecha_inicio: Optional[datetime] = None
    fecha_fin: Optional[datetime] = None
    activa: bool = True


@dataclass
class NotaVenta:
    id: Optional[int] = None
    numero: str = ""
    feria_id: Optional[int] = None
    cliente_id: Optional[int] = None
    usuario_id: Optional[int] = None
    fecha: Optional[datetime] = None
    total: float = 0.0
    estado: str = "activa"
    
    
@dataclass
class DetalleVenta:
    id: Optional[int] = None
    nota_id: Optional[int] = None
    producto_id: Optional[int] = None
    cantidad: int = 1
    precio_unitario: float = 0.0
    subtotal: float = 0.0


@dataclass
class HistorialCambio:
    id: Optional[int] = None
    tabla: str = ""
    registro_id: int = 0
    accion: str = ""
    usuario_id: Optional[int] = None
    datos_anteriores: str = ""
    datos_nuevos: str = ""
    fecha: Optional[datetime] = None


@dataclass
class ItemVenta:
    """Item temporal para la venta en curso"""
    producto: Producto
    cantidad: int = 1
    
    @property
    def subtotal(self) -> float:
        return self.producto.precio * self.cantidad


@dataclass
class Configuracion:
    id: Optional[int] = None
    clave: str = ""
    valor: str = ""
    descripcion: str = ""
