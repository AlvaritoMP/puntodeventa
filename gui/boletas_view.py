"""
Vista de Gestión de Boletas / Historial de Ventas
"""
import customtkinter as ctk
from datetime import datetime, timedelta
from config import THEME_COLOR, ERROR_COLOR, FONT_FAMILY
from modules.boletas import BoletaService
from modules.auth import AuthService
from utils.printer import imprimir_ticket_venta
from utils.pdf_generator import PDFGenerator
from tkinter import filedialog
from .components import (
    StyledButton, StyledEntry, StyledLabel, Card, DataTable, MessageBox
)


class BoletasView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._setup_ui()
        self._load_boletas()
    
    def _setup_ui(self):
        """Configura la interfaz de boletas"""
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 15))
        
        title = StyledLabel(top_frame, text="Historial de Boletas", size="title")
        title.pack(side="left")
        
        filters_card = Card(self)
        filters_card.pack(fill="x", pady=(0, 15))
        
        filters_inner = ctk.CTkFrame(filters_card, fg_color="transparent")
        filters_inner.pack(fill="x", padx=20, pady=15)
        
        StyledLabel(filters_inner, text="N° Nota:", size="small").grid(row=0, column=0, sticky="w", padx=5)
        self.numero_entry = StyledEntry(filters_inner, width=120)
        self.numero_entry.grid(row=0, column=1, padx=5, pady=5)
        
        StyledLabel(filters_inner, text="Cliente:", size="small").grid(row=0, column=2, sticky="w", padx=5)
        self.cliente_entry = StyledEntry(filters_inner, width=150)
        self.cliente_entry.grid(row=0, column=3, padx=5, pady=5)
        
        StyledLabel(filters_inner, text="Desde:", size="small").grid(row=0, column=4, sticky="w", padx=5)
        self.fecha_desde = StyledEntry(filters_inner, width=100, placeholder="DD/MM/AAAA")
        self.fecha_desde.grid(row=0, column=5, padx=5, pady=5)
        
        StyledLabel(filters_inner, text="Hasta:", size="small").grid(row=0, column=6, sticky="w", padx=5)
        self.fecha_hasta = StyledEntry(filters_inner, width=100, placeholder="DD/MM/AAAA")
        self.fecha_hasta.grid(row=0, column=7, padx=5, pady=5)
        
        StyledLabel(filters_inner, text="Estado:", size="small").grid(row=0, column=8, sticky="w", padx=5)
        self.estado_combo = ctk.CTkComboBox(filters_inner, values=["Todas", "activa", "anulada"], width=100)
        self.estado_combo.grid(row=0, column=9, padx=5, pady=5)
        self.estado_combo.set("Todas")
        
        StyledButton(filters_inner, text="Buscar", command=self._search_boletas, 
                    width=100).grid(row=0, column=10, padx=10, pady=5)
        
        StyledButton(filters_inner, text="Hoy", command=self._filter_today, 
                    variant="secondary", width=60).grid(row=0, column=11, padx=5, pady=5)
        
        table_card = Card(self)
        table_card.pack(fill="both", expand=True)
        
        self.boletas_table = DataTable(
            table_card,
            columns=("ID", "Número", "Fecha", "Cliente", "Vendedor", "Total", "Estado")
        )
        self.boletas_table.pack(fill="both", expand=True, padx=20, pady=20)
        self.boletas_table.set_column_width("ID", 50)
        self.boletas_table.set_column_width("Número", 120)
        self.boletas_table.set_column_width("Fecha", 150)
        self.boletas_table.set_column_width("Cliente", 200)
        self.boletas_table.set_column_width("Vendedor", 150)
        self.boletas_table.set_column_width("Total", 100)
        self.boletas_table.set_column_width("Estado", 80)
        
        self.boletas_table.bind_double_click(self._show_detail)
    
    def _load_boletas(self):
        """Carga las boletas"""
        self._search_boletas()
    
    def _parse_date(self, date_str):
        """Parsea una fecha en formato DD/MM/AAAA"""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            return None
    
    def _search_boletas(self):
        """Busca boletas con los filtros"""
        self.boletas_table.clear()
        
        numero = self.numero_entry.get().strip()
        cliente = self.cliente_entry.get().strip()
        fecha_desde = self._parse_date(self.fecha_desde.get().strip())
        fecha_hasta = self._parse_date(self.fecha_hasta.get().strip())
        estado = self.estado_combo.get()
        if estado == "Todas":
            estado = ""
        
        boletas = BoletaService.buscar_boletas(
            numero=numero,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
            cliente=cliente,
            estado=estado
        )
        
        for b in boletas:
            fecha = str(b['fecha'])[:19] if b['fecha'] else ""
            estado_text = b['estado'] or "activa"
            
            self.boletas_table.insert((
                b['id'],
                b['numero'],
                fecha,
                b.get('cliente_nombre', '') or "Sin cliente",
                b.get('vendedor', ''),
                f"S/ {b['total']:.2f}",
                estado_text.upper()
            ))
    
    def _filter_today(self):
        """Filtra las boletas del día"""
        today = datetime.now().strftime("%d/%m/%Y")
        self.fecha_desde.delete(0, "end")
        self.fecha_desde.insert(0, today)
        self.fecha_hasta.delete(0, "end")
        self.fecha_hasta.insert(0, today)
        self._search_boletas()
    
    def _show_detail(self, event=None):
        """Muestra el detalle de una boleta"""
        selected = self.boletas_table.get_selected()
        if not selected:
            return
        
        nota_id = selected[0]
        boleta = BoletaService.obtener_detalle(nota_id)
        
        if not boleta:
            MessageBox.show_error("Error", "No se pudo cargar la boleta")
            return
        
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Detalle Boleta {boleta['numero']}")
        dialog.geometry("700x600")
        dialog.transient()
        dialog.grab_set()
        
        scroll_frame = ctk.CTkScrollableFrame(dialog)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        header_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        StyledLabel(header_frame, text=f"Nota de Venta N° {boleta['numero']}", 
                   size="title").pack(anchor="w")
        
        estado = boleta.get('estado', 'activa')
        estado_color = ERROR_COLOR if estado == 'anulada' else THEME_COLOR
        estado_label = StyledLabel(header_frame, text=estado.upper(), size="normal")
        estado_label.configure(text_color=estado_color)
        estado_label.pack(anchor="w")
        
        info_card = Card(scroll_frame)
        info_card.pack(fill="x", pady=(0, 15))
        
        info_inner = ctk.CTkFrame(info_card, fg_color="transparent")
        info_inner.pack(fill="x", padx=20, pady=15)
        
        fecha = str(boleta.get('fecha', ''))[:19]
        info_data = [
            ("Fecha:", fecha),
            ("Vendedor:", boleta.get('vendedor', '')),
            ("Cliente:", boleta.get('cliente_nombre', '') or "Sin cliente"),
            ("DNI:", boleta.get('cliente_dni', '') or "-"),
            ("Correo:", boleta.get('cliente_correo', '') or "-"),
            ("Feria:", boleta.get('feria_nombre', '') or "-"),
        ]
        
        for i, (label, value) in enumerate(info_data):
            row = i // 2
            col = (i % 2) * 2
            StyledLabel(info_inner, text=label, size="small").grid(row=row, column=col, sticky="w", padx=5, pady=3)
            StyledLabel(info_inner, text=str(value), size="normal").grid(row=row, column=col+1, sticky="w", padx=5, pady=3)
        
        items_label = StyledLabel(scroll_frame, text="Productos:", size="large")
        items_label.pack(anchor="w", pady=(10, 5))
        
        items_table = DataTable(scroll_frame, columns=("EAN", "Descripción", "Cant.", "P.Unit.", "Subtotal"))
        items_table.pack(fill="x", pady=(0, 15))
        items_table.set_column_width("EAN", 100)
        items_table.set_column_width("Descripción", 250)
        items_table.set_column_width("Cant.", 60)
        items_table.set_column_width("P.Unit.", 80)
        items_table.set_column_width("Subtotal", 80)
        
        for item in boleta.get('items', []):
            items_table.insert((
                item.get('ean', ''),
                item.get('descripcion', '')[:35],
                item.get('cantidad', 0),
                f"S/ {item.get('precio_unitario', 0):.2f}",
                f"S/ {item.get('subtotal', 0):.2f}"
            ))
        
        total_label = StyledLabel(scroll_frame, text=f"TOTAL: S/ {boleta['total']:.2f}", size="title")
        total_label.configure(text_color=THEME_COLOR)
        total_label.pack(anchor="e", pady=10)
        
        btn_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10)
        
        def reprint():
            imprimir_ticket_venta(boleta)
            MessageBox.show_info("Ticket", "Ticket enviado a imprimir")
        
        def export_pdf():
            filepath = filedialog.asksaveasfilename(
                title="Guardar nota de venta",
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfilename=f"nota_{boleta['numero']}.pdf"
            )
            if filepath:
                pdf = PDFGenerator()
                success, msg = pdf.generar_nota_venta(filepath, boleta)
                if success:
                    MessageBox.show_info("Éxito", f"Nota guardada en {filepath}")
                else:
                    MessageBox.show_error("Error", msg)
        
        StyledButton(btn_frame, text="🖨️ Reimprimir Ticket", 
                    command=reprint, width=150).pack(side="left", padx=5)
        StyledButton(btn_frame, text="📄 Exportar PDF", 
                    command=export_pdf, variant="secondary", width=130).pack(side="left", padx=5)
        
        if AuthService.is_admin() and estado != 'anulada':
            def edit_client():
                self._edit_boleta_client(boleta, dialog)
            
            def anular():
                def on_confirm(confirmed):
                    if confirmed:
                        user = AuthService.get_current_user()
                        success, msg = BoletaService.anular_boleta(nota_id, user.id)
                        if success:
                            dialog.destroy()
                            self._search_boletas()
                            MessageBox.show_info("Éxito", msg)
                        else:
                            MessageBox.show_error("Error", msg)
                
                MessageBox.ask_confirm("Anular Boleta", 
                    "¿Está seguro de anular esta boleta?", on_confirm)
            
            StyledButton(btn_frame, text="✏️ Editar Cliente", 
                        command=edit_client, variant="secondary", width=130).pack(side="left", padx=5)
            StyledButton(btn_frame, text="❌ Anular", 
                        command=anular, variant="danger", width=100).pack(side="right", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 700) // 2
        y = (dialog.winfo_screenheight() - 600) // 2
        dialog.geometry(f"+{x}+{y}")
    
    def _edit_boleta_client(self, boleta, parent_dialog):
        """Edita los datos del cliente de una boleta"""
        dialog = ctk.CTkToplevel(parent_dialog)
        dialog.title("Editar Datos del Cliente")
        dialog.geometry("400x300")
        dialog.transient()
        dialog.grab_set()
        
        form = ctk.CTkFrame(dialog, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=30, pady=30)
        
        StyledLabel(form, text="Nombre:", size="small").pack(anchor="w")
        name_entry = StyledEntry(form)
        name_entry.pack(fill="x", pady=(5, 15))
        name_entry.insert(0, boleta.get('cliente_nombre', '') or '')
        
        StyledLabel(form, text="DNI:", size="small").pack(anchor="w")
        dni_entry = StyledEntry(form)
        dni_entry.pack(fill="x", pady=(5, 15))
        dni_entry.insert(0, boleta.get('cliente_dni', '') or '')
        
        StyledLabel(form, text="Correo:", size="small").pack(anchor="w")
        email_entry = StyledEntry(form)
        email_entry.pack(fill="x", pady=(5, 15))
        email_entry.insert(0, boleta.get('cliente_correo', '') or '')
        
        def save():
            user = AuthService.get_current_user()
            success, msg = BoletaService.editar_boleta(
                boleta['id'],
                name_entry.get().strip(),
                dni_entry.get().strip(),
                email_entry.get().strip(),
                user.id
            )
            
            if success:
                dialog.destroy()
                parent_dialog.destroy()
                self._search_boletas()
                MessageBox.show_info("Éxito", msg)
            else:
                MessageBox.show_error("Error", msg)
        
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        StyledButton(btn_frame, text="Guardar", command=save, width=100).pack(side="left", padx=5)
        StyledButton(btn_frame, text="Cancelar", command=dialog.destroy, 
                    variant="secondary", width=100).pack(side="left", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 400) // 2
        y = (dialog.winfo_screenheight() - 300) // 2
        dialog.geometry(f"+{x}+{y}")
