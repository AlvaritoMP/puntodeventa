"""
Generador de reportes en PDF
"""
import os
from datetime import datetime
from typing import List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT


class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
        self.empresa_nombre = ""
        self.empresa_ruc = ""
        self.empresa_direccion = ""
        self._load_config()
    
    def _load_config(self):
        """Carga la configuración de la empresa"""
        try:
            from modules.config import ConfigService
            self.empresa_nombre = ConfigService.obtener('empresa_nombre') or "Mi Empresa"
            self.empresa_ruc = ConfigService.obtener('empresa_ruc') or ""
            self.empresa_direccion = ConfigService.obtener('empresa_direccion') or ""
        except:
            pass
    
    def _setup_styles(self):
        """Configura estilos personalizados"""
        self.styles.add(ParagraphStyle(
            name='TitleCenter',
            parent=self.styles['Heading1'],
            alignment=TA_CENTER,
            fontSize=18,
            spaceAfter=20
        ))
        self.styles.add(ParagraphStyle(
            name='SubtitleCenter',
            parent=self.styles['Normal'],
            alignment=TA_CENTER,
            fontSize=12,
            spaceAfter=10
        ))
        self.styles.add(ParagraphStyle(
            name='RightAlign',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT
        ))
    
    def generar_reporte_ventas(
        self, 
        filepath: str, 
        datos: dict, 
        fecha_desde: datetime, 
        fecha_hasta: datetime
    ) -> tuple[bool, str]:
        """Genera un reporte PDF de ventas"""
        try:
            self._load_config()
            
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=1*cm,
                leftMargin=1*cm,
                topMargin=1*cm,
                bottomMargin=1*cm
            )
            
            elements = []
            
            elements.append(Paragraph(self.empresa_nombre, self.styles['TitleCenter']))
            if self.empresa_ruc:
                elements.append(Paragraph(f"RUC: {self.empresa_ruc}", self.styles['SubtitleCenter']))
            
            elements.append(Paragraph("REPORTE DE VENTAS", self.styles['TitleCenter']))
            
            periodo = f"Período: {fecha_desde.strftime('%d/%m/%Y')} - {fecha_hasta.strftime('%d/%m/%Y')}"
            elements.append(Paragraph(periodo, self.styles['SubtitleCenter']))
            elements.append(Spacer(1, 20))
            
            resumen = datos.get('resumen', {})
            resumen_data = [
                ['RESUMEN GENERAL', ''],
                ['Total de Ventas', str(resumen.get('total_ventas', 0))],
                ['Monto Total', f"S/ {resumen.get('monto_total', 0):,.2f}"],
                ['Ticket Promedio', f"S/ {resumen.get('ticket_promedio', 0):,.2f}"],
                ['Venta Máxima', f"S/ {resumen.get('venta_maxima', 0):,.2f}"],
                ['Venta Mínima', f"S/ {resumen.get('venta_minima', 0):,.2f}"],
            ]
            
            resumen_table = Table(resumen_data, colWidths=[8*cm, 6*cm])
            resumen_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('SPAN', (0, 0), (-1, 0)),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ]))
            elements.append(resumen_table)
            elements.append(Spacer(1, 20))
            
            productos = datos.get('productos_mas_vendidos', [])
            if productos:
                elements.append(Paragraph("PRODUCTOS MÁS VENDIDOS", self.styles['Heading2']))
                elements.append(Spacer(1, 10))
                
                prod_data = [['#', 'Producto', 'Marca', 'Cantidad', 'Monto']]
                for i, p in enumerate(productos[:10], 1):
                    prod_data.append([
                        str(i),
                        p.get('descripcion', '')[:40],
                        p.get('marca', ''),
                        str(p.get('cantidad_vendida', 0)),
                        f"S/ {p.get('monto_total', 0):,.2f}"
                    ])
                
                prod_table = Table(prod_data, colWidths=[1*cm, 8*cm, 3*cm, 2*cm, 3*cm])
                prod_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (3, 1), (4, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                ]))
                elements.append(prod_table)
                elements.append(Spacer(1, 20))
            
            vendedores = datos.get('ventas_por_vendedor', [])
            if vendedores:
                elements.append(Paragraph("VENTAS POR VENDEDOR", self.styles['Heading2']))
                elements.append(Spacer(1, 10))
                
                vend_data = [['Vendedor', 'Cantidad', 'Monto']]
                for v in vendedores:
                    vend_data.append([
                        v.get('vendedor', ''),
                        str(v.get('cantidad_ventas', 0)),
                        f"S/ {v.get('monto_total', 0):,.2f}"
                    ])
                
                vend_table = Table(vend_data, colWidths=[8*cm, 3*cm, 4*cm])
                vend_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (1, 1), (2, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ]))
                elements.append(vend_table)
            
            elements.append(Spacer(1, 30))
            fecha_gen = datetime.now().strftime('%d/%m/%Y %H:%M')
            elements.append(Paragraph(
                f"Reporte generado el {fecha_gen}",
                self.styles['RightAlign']
            ))
            
            doc.build(elements)
            return True, "Reporte generado exitosamente"
        
        except Exception as e:
            return False, f"Error al generar PDF: {str(e)}"
    
    def generar_nota_venta(self, filepath: str, venta: dict) -> tuple[bool, str]:
        """Genera una nota de venta en PDF"""
        try:
            self._load_config()
            
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2*cm,
                bottomMargin=2*cm
            )
            
            elements = []
            
            elements.append(Paragraph(self.empresa_nombre, self.styles['TitleCenter']))
            if self.empresa_ruc:
                elements.append(Paragraph(f"RUC: {self.empresa_ruc}", self.styles['SubtitleCenter']))
            if self.empresa_direccion:
                elements.append(Paragraph(self.empresa_direccion, self.styles['SubtitleCenter']))
            
            elements.append(Spacer(1, 20))
            elements.append(Paragraph("NOTA DE VENTA", self.styles['TitleCenter']))
            elements.append(Paragraph(f"N° {venta.get('numero', '')}", self.styles['SubtitleCenter']))
            elements.append(Spacer(1, 20))
            
            fecha = venta.get('fecha', '')
            if isinstance(fecha, str):
                fecha_str = fecha[:19]
            else:
                fecha_str = fecha.strftime('%d/%m/%Y %H:%M') if fecha else ''
            
            info_data = [
                ['Fecha:', fecha_str, 'Vendedor:', venta.get('vendedor', '')],
            ]
            
            if venta.get('cliente_nombre'):
                info_data.append(['Cliente:', venta.get('cliente_nombre', ''), 'DNI:', venta.get('cliente_dni', '')])
            
            info_table = Table(info_data, colWidths=[2.5*cm, 5*cm, 2.5*cm, 5*cm])
            info_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
            ]))
            elements.append(info_table)
            elements.append(Spacer(1, 20))
            
            items_data = [['Código', 'Descripción', 'Cant.', 'P. Unit.', 'Subtotal']]
            for item in venta.get('detalles', venta.get('items', [])):
                items_data.append([
                    item.get('sku', item.get('ean', '')),
                    item.get('descripcion', '')[:40],
                    str(item.get('cantidad', 1)),
                    f"S/ {item.get('precio_unitario', 0):.2f}",
                    f"S/ {item.get('subtotal', 0):.2f}"
                ])
            
            items_table = Table(items_data, colWidths=[3*cm, 7*cm, 1.5*cm, 2.5*cm, 2.5*cm])
            items_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            elements.append(items_table)
            elements.append(Spacer(1, 20))
            
            total_data = [['', '', '', 'TOTAL:', f"S/ {venta.get('total', 0):.2f}"]]
            total_table = Table(total_data, colWidths=[3*cm, 7*cm, 1.5*cm, 2.5*cm, 2.5*cm])
            total_table.setStyle(TableStyle([
                ('FONTNAME', (3, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (3, 0), (-1, 0), 12),
                ('ALIGN', (3, 0), (-1, 0), 'RIGHT'),
            ]))
            elements.append(total_table)
            
            doc.build(elements)
            return True, "Nota de venta generada"
        
        except Exception as e:
            return False, f"Error al generar PDF: {str(e)}"
