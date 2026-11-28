"""
Vista de Reportes y Dashboard
"""
import customtkinter as ctk
from datetime import datetime, timedelta
from tkinter import filedialog
import io
from config import THEME_COLOR, SUCCESS_COLOR, WARNING_COLOR, FONT_FAMILY
from modules.reportes import ReporteService
from utils.excel_handler import ExcelHandler
from utils.pdf_generator import PDFGenerator
from .components import (
    StyledButton, StyledEntry, StyledLabel, Card, DataTable, StatCard, MessageBox
)


class ReportesView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._setup_ui()
        self._load_dashboard()
    
    def _setup_ui(self):
        """Configura la interfaz de reportes"""
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        top_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 15))
        
        title = StyledLabel(top_frame, text="Dashboard y Reportes", size="title")
        title.pack(side="left")
        
        refresh_btn = StyledButton(top_frame, text="🔄 Actualizar", 
                                  command=self._load_dashboard, width=120)
        refresh_btn.pack(side="right")
        
        stats_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        self.stat_ventas_hoy = StatCard(stats_frame, "Ventas Hoy", "0", color=THEME_COLOR)
        self.stat_ventas_hoy.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.stat_monto_hoy = StatCard(stats_frame, "Monto Hoy", "S/ 0.00", color=SUCCESS_COLOR)
        self.stat_monto_hoy.pack(side="left", fill="x", expand=True, padx=10)
        
        self.stat_ticket_prom = StatCard(stats_frame, "Ticket Promedio", "S/ 0.00", color=WARNING_COLOR)
        self.stat_ticket_prom.pack(side="left", fill="x", expand=True, padx=10)
        
        self.stat_ventas_mes = StatCard(stats_frame, "Ventas del Mes", "0", color=THEME_COLOR)
        self.stat_ventas_mes.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        period_card = Card(scroll)
        period_card.pack(fill="x", pady=(0, 20))
        
        period_inner = ctk.CTkFrame(period_card, fg_color="transparent")
        period_inner.pack(fill="x", padx=20, pady=15)
        
        StyledLabel(period_inner, text="Período de Reporte:", size="normal").pack(side="left", padx=(0, 15))
        
        StyledLabel(period_inner, text="Desde:", size="small").pack(side="left", padx=5)
        self.fecha_desde = StyledEntry(period_inner, width=100, placeholder="DD/MM/AAAA")
        self.fecha_desde.pack(side="left", padx=5)
        
        inicio_mes = datetime.now().replace(day=1)
        self.fecha_desde.insert(0, inicio_mes.strftime("%d/%m/%Y"))
        
        StyledLabel(period_inner, text="Hasta:", size="small").pack(side="left", padx=5)
        self.fecha_hasta = StyledEntry(period_inner, width=100, placeholder="DD/MM/AAAA")
        self.fecha_hasta.pack(side="left", padx=5)
        self.fecha_hasta.insert(0, datetime.now().strftime("%d/%m/%Y"))
        
        StyledButton(period_inner, text="Generar", command=self._generate_report, 
                    width=100).pack(side="left", padx=15)
        
        StyledButton(period_inner, text="📤 Excel", command=self._export_excel, 
                    variant="secondary", width=80).pack(side="left", padx=5)
        
        StyledButton(period_inner, text="📄 PDF", command=self._export_pdf, 
                    variant="secondary", width=80).pack(side="left", padx=5)
        
        reports_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        reports_frame.pack(fill="both", expand=True)
        
        left_col = ctk.CTkFrame(reports_frame, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        productos_card = Card(left_col)
        productos_card.pack(fill="both", expand=True, pady=(0, 15))
        
        prod_header = ctk.CTkFrame(productos_card, fg_color="transparent")
        prod_header.pack(fill="x", padx=20, pady=(15, 10))
        StyledLabel(prod_header, text="📦 Productos Más Vendidos", size="large").pack(anchor="w")
        
        self.productos_table = DataTable(
            productos_card, 
            columns=("Producto", "Marca", "Cantidad", "Monto")
        )
        self.productos_table.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.productos_table.set_column_width("Producto", 200)
        self.productos_table.set_column_width("Marca", 100)
        self.productos_table.set_column_width("Cantidad", 80)
        self.productos_table.set_column_width("Monto", 100)
        
        right_col = ctk.CTkFrame(reports_frame, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        vendedores_card = Card(right_col)
        vendedores_card.pack(fill="both", expand=True, pady=(0, 15))
        
        vend_header = ctk.CTkFrame(vendedores_card, fg_color="transparent")
        vend_header.pack(fill="x", padx=20, pady=(15, 10))
        StyledLabel(vend_header, text="👥 Ventas por Vendedor", size="large").pack(anchor="w")
        
        self.vendedores_table = DataTable(
            vendedores_card, 
            columns=("Vendedor", "Ventas", "Monto")
        )
        self.vendedores_table.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.vendedores_table.set_column_width("Vendedor", 150)
        self.vendedores_table.set_column_width("Ventas", 80)
        self.vendedores_table.set_column_width("Monto", 100)
        
        resumen_card = Card(scroll)
        resumen_card.pack(fill="x", pady=(15, 0))
        
        resumen_inner = ctk.CTkFrame(resumen_card, fg_color="transparent")
        resumen_inner.pack(fill="x", padx=20, pady=15)
        
        StyledLabel(resumen_inner, text="📊 Resumen del Período", size="large").pack(anchor="w", pady=(0, 10))
        
        self.resumen_labels = {}
        resumen_grid = ctk.CTkFrame(resumen_inner, fg_color="transparent")
        resumen_grid.pack(fill="x")
        
        labels = [
            ("Total Ventas:", "total_ventas"),
            ("Monto Total:", "monto_total"),
            ("Ticket Promedio:", "ticket_promedio"),
            ("Venta Máxima:", "venta_maxima"),
            ("Venta Mínima:", "venta_minima"),
        ]
        
        for i, (text, key) in enumerate(labels):
            StyledLabel(resumen_grid, text=text, size="normal").grid(row=0, column=i*2, padx=10, pady=5)
            lbl = StyledLabel(resumen_grid, text="-", size="normal")
            lbl.configure(text_color=THEME_COLOR)
            lbl.grid(row=0, column=i*2+1, padx=5, pady=5)
            self.resumen_labels[key] = lbl
    
    def _parse_date(self, date_str):
        """Parsea fecha en formato DD/MM/AAAA"""
        try:
            return datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            return None
    
    def _load_dashboard(self):
        """Carga los datos del dashboard"""
        hoy = ReporteService.ventas_del_dia()
        self.stat_ventas_hoy.update_value(str(hoy.get('total_ventas', 0)))
        self.stat_monto_hoy.update_value(f"S/ {hoy.get('monto_total', 0):,.2f}")
        
        mes = ReporteService.ventas_mes()
        self.stat_ventas_mes.update_value(str(mes.get('total_ventas', 0)))
        self.stat_ticket_prom.update_value(f"S/ {mes.get('ticket_promedio', 0):,.2f}")
        
        self._generate_report()
    
    def _generate_report(self):
        """Genera el reporte del período seleccionado"""
        fecha_desde = self._parse_date(self.fecha_desde.get())
        fecha_hasta = self._parse_date(self.fecha_hasta.get())
        
        if not fecha_desde or not fecha_hasta:
            MessageBox.show_error("Error", "Formato de fecha inválido. Use DD/MM/AAAA")
            return
        
        resumen = ReporteService.ventas_por_periodo(fecha_desde, fecha_hasta)
        self.resumen_labels['total_ventas'].configure(text=str(resumen.get('total_ventas', 0)))
        self.resumen_labels['monto_total'].configure(text=f"S/ {resumen.get('monto_total', 0):,.2f}")
        self.resumen_labels['ticket_promedio'].configure(text=f"S/ {resumen.get('ticket_promedio', 0):,.2f}")
        self.resumen_labels['venta_maxima'].configure(text=f"S/ {resumen.get('venta_maxima', 0):,.2f}")
        self.resumen_labels['venta_minima'].configure(text=f"S/ {resumen.get('venta_minima', 0):,.2f}")
        
        self.productos_table.clear()
        productos = ReporteService.productos_mas_vendidos(fecha_desde, fecha_hasta, 10)
        for p in productos:
            self.productos_table.insert((
                p.get('descripcion', '')[:30],
                p.get('marca', ''),
                p.get('cantidad_vendida', 0),
                f"S/ {p.get('monto_total', 0):,.2f}"
            ))
        
        self.vendedores_table.clear()
        vendedores = ReporteService.ventas_por_vendedor(fecha_desde, fecha_hasta)
        for v in vendedores:
            self.vendedores_table.insert((
                v.get('vendedor', ''),
                v.get('cantidad_ventas', 0),
                f"S/ {v.get('monto_total', 0):,.2f}"
            ))
        
        self._report_data = {
            'resumen': resumen,
            'productos_mas_vendidos': productos,
            'ventas_por_vendedor': vendedores
        }
    
    def _export_excel(self):
        """Exporta el reporte a Excel"""
        fecha_desde = self._parse_date(self.fecha_desde.get())
        fecha_hasta = self._parse_date(self.fecha_hasta.get())
        
        if not fecha_desde or not fecha_hasta:
            MessageBox.show_error("Error", "Formato de fecha inválido")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Guardar reporte Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfilename=f"reporte_ventas_{fecha_desde.strftime('%Y%m%d')}_{fecha_hasta.strftime('%Y%m%d')}.xlsx"
        )
        
        if filepath:
            datos = ReporteService.datos_exportacion(fecha_desde, fecha_hasta)
            success, msg = ExcelHandler.exportar_ventas(filepath, datos)
            
            if success:
                MessageBox.show_info("Éxito", f"Reporte guardado en {filepath}")
            else:
                MessageBox.show_error("Error", msg)
    
    def _export_pdf(self):
        """Exporta el reporte a PDF"""
        fecha_desde = self._parse_date(self.fecha_desde.get())
        fecha_hasta = self._parse_date(self.fecha_hasta.get())
        
        if not fecha_desde or not fecha_hasta:
            MessageBox.show_error("Error", "Formato de fecha inválido")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Guardar reporte PDF",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfilename=f"reporte_ventas_{fecha_desde.strftime('%Y%m%d')}_{fecha_hasta.strftime('%Y%m%d')}.pdf"
        )
        
        if filepath:
            if not hasattr(self, '_report_data'):
                self._generate_report()
            
            pdf = PDFGenerator()
            success, msg = pdf.generar_reporte_ventas(
                filepath, 
                self._report_data, 
                fecha_desde, 
                fecha_hasta
            )
            
            if success:
                MessageBox.show_info("Éxito", f"Reporte guardado en {filepath}")
            else:
                MessageBox.show_error("Error", msg)
