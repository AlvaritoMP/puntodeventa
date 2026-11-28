"""
Manejador de impresión de tickets para ticketera USB 80mm
"""
import os
import platform
from typing import Optional
from datetime import datetime


class TicketPrinter:
    """
    Impresora de tickets para ticketera térmica USB 80mm.
    Usa ESC/POS compatible con la mayoría de impresoras térmicas.
    """
    
    def __init__(self):
        self.printer = None
        self.width = 48
        self.empresa_nombre = ""
        self.empresa_ruc = ""
        self.empresa_direccion = ""
        self.empresa_telefono = ""
        self._load_config()
    
    def _load_config(self):
        """Carga la configuración de la empresa"""
        try:
            from modules.config import ConfigService
            self.empresa_nombre = ConfigService.obtener('empresa_nombre') or "Mi Empresa"
            self.empresa_ruc = ConfigService.obtener('empresa_ruc') or ""
            self.empresa_direccion = ConfigService.obtener('empresa_direccion') or ""
            self.empresa_telefono = ConfigService.obtener('empresa_telefono') or ""
        except:
            pass
    
    def conectar(self, vendor_id: int = 0, product_id: int = 0) -> tuple[bool, str]:
        """
        Intenta conectar con la impresora USB.
        Si no hay IDs, intenta detectar automáticamente.
        """
        try:
            from escpos.printer import Usb
            
            if vendor_id and product_id:
                self.printer = Usb(vendor_id, product_id)
                return True, "Impresora conectada"
            
            try:
                import usb.core
                devices = usb.core.find(find_all=True)
                for dev in devices:
                    try:
                        self.printer = Usb(dev.idVendor, dev.idProduct)
                        return True, f"Impresora detectada: {hex(dev.idVendor)}:{hex(dev.idProduct)}"
                    except:
                        continue
            except:
                pass
            
            return False, "No se encontró impresora USB"
        
        except ImportError:
            return False, "Módulo python-escpos no instalado"
        except Exception as e:
            return False, f"Error de conexión: {str(e)}"
    
    def imprimir_ticket(self, venta: dict) -> tuple[bool, str]:
        """
        Imprime un ticket de venta.
        Si no hay impresora, genera texto para consola.
        """
        self._load_config()
        
        try:
            ticket_text = self._generar_ticket_texto(venta)
            
            if self.printer:
                self.printer.text(ticket_text)
                self.printer.cut()
                return True, "Ticket impreso"
            else:
                print("\n" + "=" * 50)
                print("TICKET DE VENTA (Vista previa)")
                print("=" * 50)
                print(ticket_text)
                print("=" * 50 + "\n")
                return True, "Ticket generado (sin impresora)"
        
        except Exception as e:
            return False, f"Error al imprimir: {str(e)}"
    
    def _generar_ticket_texto(self, venta: dict) -> str:
        """Genera el texto del ticket"""
        lines = []
        
        lines.append(self._center(self.empresa_nombre.upper()))
        if self.empresa_ruc:
            lines.append(self._center(f"RUC: {self.empresa_ruc}"))
        if self.empresa_direccion:
            lines.append(self._center(self.empresa_direccion))
        if self.empresa_telefono:
            lines.append(self._center(f"Tel: {self.empresa_telefono}"))
        
        lines.append("-" * self.width)
        
        lines.append(self._center("NOTA DE VENTA"))
        lines.append(self._center(f"N° {venta.get('numero', '')}"))
        
        fecha = venta.get('fecha', '')
        if isinstance(fecha, str):
            fecha_str = fecha[:19] if len(fecha) > 19 else fecha
        else:
            fecha_str = fecha.strftime('%d/%m/%Y %H:%M') if fecha else ''
        lines.append(f"Fecha: {fecha_str}")
        
        if venta.get('vendedor'):
            lines.append(f"Atendido por: {venta['vendedor']}")
        
        lines.append("-" * self.width)
        
        if venta.get('cliente_nombre'):
            lines.append(f"Cliente: {venta['cliente_nombre']}")
            if venta.get('cliente_dni'):
                lines.append(f"DNI: {venta['cliente_dni']}")
            lines.append("-" * self.width)
        
        lines.append(self._format_line("DESCRIPCION", "CANT", "P.U.", "TOTAL"))
        lines.append("-" * self.width)
        
        for item in venta.get('detalles', venta.get('items', [])):
            desc = item.get('descripcion', '')[:20]
            cant = str(item.get('cantidad', 1))
            pu = f"{item.get('precio_unitario', 0):.2f}"
            total = f"{item.get('subtotal', 0):.2f}"
            lines.append(self._format_line(desc, cant, pu, total))
        
        lines.append("-" * self.width)
        
        total_venta = venta.get('total', 0)
        lines.append(self._right_align(f"TOTAL: S/ {total_venta:.2f}"))
        
        lines.append("")
        lines.append(self._center("¡Gracias por su compra!"))
        lines.append(self._center("Vuelva pronto"))
        lines.append("")
        
        return "\n".join(lines)
    
    def _center(self, text: str) -> str:
        """Centra el texto"""
        return text.center(self.width)
    
    def _right_align(self, text: str) -> str:
        """Alinea el texto a la derecha"""
        return text.rjust(self.width)
    
    def _format_line(self, desc: str, cant: str, pu: str, total: str) -> str:
        """Formatea una línea de producto"""
        desc_width = self.width - 18
        return f"{desc:<{desc_width}}{cant:>4}{pu:>7}{total:>7}"
    
    def desconectar(self):
        """Desconecta la impresora"""
        if self.printer:
            try:
                self.printer.close()
            except:
                pass
            self.printer = None


def imprimir_ticket_venta(venta: dict) -> tuple[bool, str]:
    """Función de conveniencia para imprimir un ticket"""
    printer = TicketPrinter()
    printer.conectar()
    result = printer.imprimir_ticket(venta)
    printer.desconectar()
    return result
