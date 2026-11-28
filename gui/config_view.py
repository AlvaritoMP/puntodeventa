"""
Vista de Configuración del Sistema
"""
import customtkinter as ctk
from datetime import datetime
from config import THEME_COLOR, FONT_FAMILY
from modules.config import ConfigService, FeriaService
from .components import (
    StyledButton, StyledEntry, StyledLabel, Card, DataTable, MessageBox
)


class ConfigView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._setup_ui()
        self._load_config()
    
    def _setup_ui(self):
        """Configura la interfaz de configuración"""
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        title = StyledLabel(scroll, text="Configuración del Sistema", size="title")
        title.pack(anchor="w", pady=(0, 20))
        
        empresa_card = Card(scroll)
        empresa_card.pack(fill="x", pady=(0, 20))
        
        empresa_header = ctk.CTkFrame(empresa_card, fg_color="transparent")
        empresa_header.pack(fill="x", padx=20, pady=(15, 10))
        StyledLabel(empresa_header, text="🏢 Datos de la Empresa", size="large").pack(anchor="w")
        
        empresa_form = ctk.CTkFrame(empresa_card, fg_color="transparent")
        empresa_form.pack(fill="x", padx=20, pady=(0, 20))
        
        row1 = ctk.CTkFrame(empresa_form, fg_color="transparent")
        row1.pack(fill="x", pady=5)
        
        col1 = ctk.CTkFrame(row1, fg_color="transparent")
        col1.pack(side="left", fill="x", expand=True, padx=(0, 10))
        StyledLabel(col1, text="Nombre de la Empresa:", size="small").pack(anchor="w")
        self.empresa_nombre = StyledEntry(col1)
        self.empresa_nombre.pack(fill="x", pady=(5, 0))
        
        col2 = ctk.CTkFrame(row1, fg_color="transparent")
        col2.pack(side="left", fill="x", expand=True, padx=(10, 0))
        StyledLabel(col2, text="RUC:", size="small").pack(anchor="w")
        self.empresa_ruc = StyledEntry(col2)
        self.empresa_ruc.pack(fill="x", pady=(5, 0))
        
        row2 = ctk.CTkFrame(empresa_form, fg_color="transparent")
        row2.pack(fill="x", pady=10)
        
        col3 = ctk.CTkFrame(row2, fg_color="transparent")
        col3.pack(side="left", fill="x", expand=True, padx=(0, 10))
        StyledLabel(col3, text="Dirección:", size="small").pack(anchor="w")
        self.empresa_direccion = StyledEntry(col3)
        self.empresa_direccion.pack(fill="x", pady=(5, 0))
        
        col4 = ctk.CTkFrame(row2, fg_color="transparent")
        col4.pack(side="left", fill="x", expand=True, padx=(10, 0))
        StyledLabel(col4, text="Teléfono:", size="small").pack(anchor="w")
        self.empresa_telefono = StyledEntry(col4)
        self.empresa_telefono.pack(fill="x", pady=(5, 0))
        
        row3 = ctk.CTkFrame(empresa_form, fg_color="transparent")
        row3.pack(fill="x", pady=10)
        
        col5 = ctk.CTkFrame(row3, fg_color="transparent")
        col5.pack(side="left", fill="x", expand=True, padx=(0, 10))
        StyledLabel(col5, text="Prefijo de Nota (ej: P001):", size="small").pack(anchor="w")
        self.nota_prefix = StyledEntry(col5, width=150)
        self.nota_prefix.pack(anchor="w", pady=(5, 0))
        
        StyledButton(empresa_form, text="💾 Guardar Configuración", 
                    command=self._save_config, width=200).pack(anchor="w", pady=(10, 0))
        
        ferias_card = Card(scroll)
        ferias_card.pack(fill="x", pady=(0, 20))
        
        ferias_header = ctk.CTkFrame(ferias_card, fg_color="transparent")
        ferias_header.pack(fill="x", padx=20, pady=(15, 10))
        
        StyledLabel(ferias_header, text="🎪 Gestión de Ferias", size="large").pack(side="left")
        StyledButton(ferias_header, text="+ Nueva Feria", 
                    command=self._show_feria_form, width=120).pack(side="right")
        
        self.ferias_table = DataTable(
            ferias_card,
            columns=("ID", "Nombre", "Ubicación", "Inicio", "Fin", "Estado")
        )
        self.ferias_table.pack(fill="x", padx=20, pady=(0, 20))
        self.ferias_table.set_column_width("ID", 50)
        self.ferias_table.set_column_width("Nombre", 200)
        self.ferias_table.set_column_width("Ubicación", 200)
        self.ferias_table.set_column_width("Inicio", 100)
        self.ferias_table.set_column_width("Fin", 100)
        self.ferias_table.set_column_width("Estado", 80)
        
        self.ferias_table.bind_double_click(self._edit_feria)
        
        printer_card = Card(scroll)
        printer_card.pack(fill="x")
        
        printer_header = ctk.CTkFrame(printer_card, fg_color="transparent")
        printer_header.pack(fill="x", padx=20, pady=(15, 10))
        StyledLabel(printer_header, text="🖨️ Configuración de Impresora", size="large").pack(anchor="w")
        
        printer_form = ctk.CTkFrame(printer_card, fg_color="transparent")
        printer_form.pack(fill="x", padx=20, pady=(0, 20))
        
        StyledLabel(printer_form, text="Nombre/Puerto de la Impresora:", size="small").pack(anchor="w")
        self.impresora_nombre = StyledEntry(printer_form, width=300)
        self.impresora_nombre.pack(anchor="w", pady=(5, 10))
        
        StyledLabel(printer_form, text="Ancho de Ticket (mm):", size="small").pack(anchor="w")
        self.impresora_ancho = StyledEntry(printer_form, width=100)
        self.impresora_ancho.pack(anchor="w", pady=(5, 10))
        
        printer_note = StyledLabel(printer_form, 
            text="Nota: La impresora debe ser una ticketera USB compatible con ESC/POS (80mm estándar)", 
            size="small")
        printer_note.configure(text_color="gray")
        printer_note.pack(anchor="w", pady=(5, 10))
        
        StyledButton(printer_form, text="💾 Guardar Impresora", 
                    command=self._save_printer_config, width=180).pack(anchor="w")
    
    def _load_config(self):
        """Carga la configuración actual"""
        self.empresa_nombre.delete(0, "end")
        self.empresa_nombre.insert(0, ConfigService.obtener('empresa_nombre') or '')
        
        self.empresa_ruc.delete(0, "end")
        self.empresa_ruc.insert(0, ConfigService.obtener('empresa_ruc') or '')
        
        self.empresa_direccion.delete(0, "end")
        self.empresa_direccion.insert(0, ConfigService.obtener('empresa_direccion') or '')
        
        self.empresa_telefono.delete(0, "end")
        self.empresa_telefono.insert(0, ConfigService.obtener('empresa_telefono') or '')
        
        self.nota_prefix.delete(0, "end")
        self.nota_prefix.insert(0, ConfigService.obtener('nota_prefix') or 'P001')
        
        self.impresora_nombre.delete(0, "end")
        self.impresora_nombre.insert(0, ConfigService.obtener('impresora_nombre') or '')
        
        self.impresora_ancho.delete(0, "end")
        self.impresora_ancho.insert(0, ConfigService.obtener('impresora_ancho') or '80')
        
        self._load_ferias()
    
    def _load_ferias(self):
        """Carga las ferias"""
        self.ferias_table.clear()
        ferias = FeriaService.listar_todas()
        
        for f in ferias:
            estado = "ACTIVA" if f['activa'] else "Inactiva"
            self.ferias_table.insert((
                f['id'],
                f['nombre'],
                f['ubicacion'] or '',
                f['fecha_inicio'] or '',
                f['fecha_fin'] or '',
                estado
            ))
    
    def _save_config(self):
        """Guarda la configuración de empresa"""
        configs = [
            ('empresa_nombre', self.empresa_nombre.get().strip()),
            ('empresa_ruc', self.empresa_ruc.get().strip()),
            ('empresa_direccion', self.empresa_direccion.get().strip()),
            ('empresa_telefono', self.empresa_telefono.get().strip()),
            ('nota_prefix', self.nota_prefix.get().strip() or 'P001'),
        ]
        
        for clave, valor in configs:
            ConfigService.establecer(clave, valor)
        
        MessageBox.show_info("Éxito", "Configuración guardada correctamente")
    
    def _save_printer_config(self):
        """Guarda la configuración de impresora"""
        ConfigService.establecer('impresora_nombre', self.impresora_nombre.get().strip())
        ConfigService.establecer('impresora_ancho', self.impresora_ancho.get().strip() or '80')
        
        MessageBox.show_info("Éxito", "Configuración de impresora guardada")
    
    def _show_feria_form(self, feria=None):
        """Muestra el formulario de feria"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Editar Feria" if feria else "Nueva Feria")
        dialog.geometry("450x400")
        dialog.transient()
        dialog.grab_set()
        
        form = ctk.CTkFrame(dialog, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=30, pady=30)
        
        StyledLabel(form, text="Nombre de la Feria:", size="small").pack(anchor="w")
        nombre_entry = StyledEntry(form)
        nombre_entry.pack(fill="x", pady=(5, 15))
        if feria:
            nombre_entry.insert(0, feria['nombre'])
        
        StyledLabel(form, text="Ubicación:", size="small").pack(anchor="w")
        ubicacion_entry = StyledEntry(form)
        ubicacion_entry.pack(fill="x", pady=(5, 15))
        if feria:
            ubicacion_entry.insert(0, feria['ubicacion'] or '')
        
        StyledLabel(form, text="Fecha Inicio (DD/MM/AAAA):", size="small").pack(anchor="w")
        inicio_entry = StyledEntry(form, width=150)
        inicio_entry.pack(anchor="w", pady=(5, 15))
        if feria and feria['fecha_inicio']:
            try:
                fecha = datetime.strptime(feria['fecha_inicio'], '%Y-%m-%d')
                inicio_entry.insert(0, fecha.strftime('%d/%m/%Y'))
            except:
                inicio_entry.insert(0, feria['fecha_inicio'])
        
        StyledLabel(form, text="Fecha Fin (DD/MM/AAAA):", size="small").pack(anchor="w")
        fin_entry = StyledEntry(form, width=150)
        fin_entry.pack(anchor="w", pady=(5, 15))
        if feria and feria['fecha_fin']:
            try:
                fecha = datetime.strptime(feria['fecha_fin'], '%Y-%m-%d')
                fin_entry.insert(0, fecha.strftime('%d/%m/%Y'))
            except:
                fin_entry.insert(0, feria['fecha_fin'])
        
        def parse_date(date_str):
            try:
                return datetime.strptime(date_str, "%d/%m/%Y")
            except:
                return None
        
        def save():
            nombre = nombre_entry.get().strip()
            ubicacion = ubicacion_entry.get().strip()
            fecha_inicio = parse_date(inicio_entry.get().strip())
            fecha_fin = parse_date(fin_entry.get().strip())
            
            if not nombre:
                MessageBox.show_error("Error", "El nombre es obligatorio")
                return
            
            if not fecha_inicio or not fecha_fin:
                MessageBox.show_error("Error", "Formato de fecha inválido. Use DD/MM/AAAA")
                return
            
            if feria:
                success, msg = FeriaService.actualizar(
                    feria['id'], nombre, ubicacion, fecha_inicio, fecha_fin
                )
            else:
                success, msg, _ = FeriaService.crear(nombre, ubicacion, fecha_inicio, fecha_fin)
            
            if success:
                dialog.destroy()
                self._load_ferias()
                MessageBox.show_info("Éxito", msg)
            else:
                MessageBox.show_error("Error", msg)
        
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        StyledButton(btn_frame, text="Guardar", command=save, width=100).pack(side="left", padx=5)
        StyledButton(btn_frame, text="Cancelar", command=dialog.destroy, 
                    variant="secondary", width=100).pack(side="left", padx=5)
        
        if feria:
            def activate():
                success, msg = FeriaService.activar(feria['id'])
                if success:
                    dialog.destroy()
                    self._load_ferias()
                    MessageBox.show_info("Éxito", "Feria activada. Las ventas se registrarán en esta feria.")
                else:
                    MessageBox.show_error("Error", msg)
            
            def delete():
                def on_confirm(confirmed):
                    if confirmed:
                        success, msg = FeriaService.eliminar(feria['id'])
                        if success:
                            dialog.destroy()
                            self._load_ferias()
                        else:
                            MessageBox.show_error("Error", msg)
                
                MessageBox.ask_confirm("Confirmar", 
                    "¿Está seguro de eliminar esta feria?", on_confirm)
            
            if not feria['activa']:
                StyledButton(btn_frame, text="✓ Activar", command=activate, 
                            variant="success", width=100).pack(side="left", padx=5)
            
            StyledButton(btn_frame, text="Eliminar", command=delete, 
                        variant="danger", width=100).pack(side="right", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 450) // 2
        y = (dialog.winfo_screenheight() - 400) // 2
        dialog.geometry(f"+{x}+{y}")
    
    def _edit_feria(self, event=None):
        """Edita la feria seleccionada"""
        selected = self.ferias_table.get_selected()
        if selected:
            ferias = FeriaService.listar_todas()
            for f in ferias:
                if f['id'] == selected[0]:
                    self._show_feria_form(f)
                    break
