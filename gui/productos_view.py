"""
Vista de Gestión de Productos
"""
import customtkinter as ctk
from tkinter import filedialog
from config import THEME_COLOR, FONT_FAMILY
from database import Producto
from modules.productos import ProductoService
from modules.auth import AuthService
from utils.excel_handler import ExcelHandler
from .components import (
    StyledButton, StyledEntry, StyledLabel, Card, DataTable, SearchBar, MessageBox
)


class ProductosView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._setup_ui()
        self._load_products()
    
    def _setup_ui(self):
        """Configura la interfaz de productos"""
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 15))
        
        title = StyledLabel(top_frame, text="Gestión de Productos", size="title")
        title.pack(side="left")
        
        count_label = StyledLabel(top_frame, text="", size="normal")
        count_label.configure(text_color="gray")
        count_label.pack(side="left", padx=20)
        self.count_label = count_label
        
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(fill="x", pady=(0, 15))
        
        self.search_bar = SearchBar(actions_frame, 
                                   placeholder="Buscar por EAN, SKU o descripción...",
                                   command=self._search_products)
        self.search_bar.pack(side="left")
        
        btn_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        btn_frame.pack(side="right")
        
        if AuthService.is_admin():
            StyledButton(btn_frame, text="+ Nuevo Producto", 
                        command=self._show_product_form, width=140).pack(side="left", padx=5)
            
            StyledButton(btn_frame, text="📥 Importar Excel", 
                        command=self._import_excel, variant="secondary", width=130).pack(side="left", padx=5)
        
        StyledButton(btn_frame, text="📤 Exportar Excel", 
                    command=self._export_excel, variant="secondary", width=130).pack(side="left", padx=5)
        
        table_card = Card(self)
        table_card.pack(fill="both", expand=True)
        
        self.products_table = DataTable(
            table_card,
            columns=("ID", "EAN", "SKU", "Descripción", "Precio", "Marca", "Categoría", "Stock")
        )
        self.products_table.pack(fill="both", expand=True, padx=20, pady=20)
        self.products_table.set_column_width("ID", 50)
        self.products_table.set_column_width("EAN", 120)
        self.products_table.set_column_width("SKU", 100)
        self.products_table.set_column_width("Descripción", 300)
        self.products_table.set_column_width("Precio", 100)
        self.products_table.set_column_width("Marca", 120)
        self.products_table.set_column_width("Categoría", 120)
        self.products_table.set_column_width("Stock", 60)
        
        if AuthService.is_admin():
            self.products_table.bind_double_click(self._edit_product)
    
    def _load_products(self):
        """Carga los productos"""
        self.products_table.clear()
        productos = ProductoService.listar_todos()
        
        for p in productos:
            self.products_table.insert((
                p.id, p.ean, p.sku, p.descripcion, 
                f"S/ {p.precio:.2f}", p.marca, p.categoria, p.stock
            ))
        
        self.count_label.configure(text=f"Total: {len(productos)} productos")
    
    def _search_products(self):
        """Busca productos"""
        term = self.search_bar.get().strip()
        self.products_table.clear()
        
        if term:
            productos = ProductoService.buscar(term)
        else:
            productos = ProductoService.listar_todos()
        
        for p in productos:
            self.products_table.insert((
                p.id, p.ean, p.sku, p.descripcion,
                f"S/ {p.precio:.2f}", p.marca, p.categoria, p.stock
            ))
        
        self.count_label.configure(text=f"Mostrando: {len(productos)} productos")
    
    def _show_product_form(self, producto=None):
        """Muestra el formulario de producto"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Editar Producto" if producto else "Nuevo Producto")
        dialog.geometry("500x600")
        dialog.transient()
        dialog.grab_set()
        
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        fields = [
            ("EAN", "ean"),
            ("SKU", "sku"),
            ("Descripción", "descripcion"),
            ("Precio", "precio"),
            ("Marca", "marca"),
            ("Categoría", "categoria"),
            ("División", "division"),
            ("Stock", "stock"),
        ]
        
        entries = {}
        for label_text, field_name in fields:
            StyledLabel(form_frame, text=label_text, size="small").pack(anchor="w")
            entry = StyledEntry(form_frame)
            entry.pack(fill="x", pady=(5, 15))
            entries[field_name] = entry
            
            if producto:
                value = getattr(producto, field_name, "")
                entry.insert(0, str(value) if value else "")
        
        def save():
            try:
                precio = float(entries['precio'].get() or 0)
                stock = int(entries['stock'].get() or 0)
            except ValueError:
                MessageBox.show_error("Error", "Precio y Stock deben ser números")
                return
            
            new_producto = Producto(
                id=producto.id if producto else None,
                ean=entries['ean'].get().strip(),
                sku=entries['sku'].get().strip(),
                descripcion=entries['descripcion'].get().strip(),
                precio=precio,
                marca=entries['marca'].get().strip(),
                categoria=entries['categoria'].get().strip(),
                division=entries['division'].get().strip(),
                stock=stock,
                activo=True
            )
            
            if not new_producto.descripcion:
                MessageBox.show_error("Error", "La descripción es obligatoria")
                return
            
            if producto:
                success, msg = ProductoService.actualizar(new_producto)
            else:
                success, msg, _ = ProductoService.crear(new_producto)
            
            if success:
                dialog.destroy()
                self._load_products()
                MessageBox.show_info("Éxito", msg)
            else:
                MessageBox.show_error("Error", msg)
        
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        StyledButton(btn_frame, text="Guardar", command=save, width=100).pack(side="left", padx=5)
        StyledButton(btn_frame, text="Cancelar", command=dialog.destroy, 
                    variant="secondary", width=100).pack(side="left", padx=5)
        
        if producto:
            def delete():
                def on_confirm(confirmed):
                    if confirmed:
                        success, msg = ProductoService.eliminar(producto.id)
                        if success:
                            dialog.destroy()
                            self._load_products()
                        else:
                            MessageBox.show_error("Error", msg)
                
                MessageBox.ask_confirm("Confirmar", 
                    "¿Está seguro de eliminar este producto?", on_confirm)
            
            StyledButton(btn_frame, text="Eliminar", command=delete, 
                        variant="danger", width=100).pack(side="right", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 500) // 2
        y = (dialog.winfo_screenheight() - 600) // 2
        dialog.geometry(f"+{x}+{y}")
    
    def _edit_product(self, event=None):
        """Edita el producto seleccionado"""
        selected = self.products_table.get_selected()
        if selected:
            producto = ProductoService.obtener_por_id(selected[0])
            if producto:
                self._show_product_form(producto)
    
    def _import_excel(self):
        """Importa productos desde Excel"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo Excel",
            filetypes=[("Excel files", "*.xlsx *.xls")]
        )
        
        if filepath:
            success, msg, count = ExcelHandler.importar_productos(filepath)
            if success:
                MessageBox.show_info("Importación Exitosa", 
                                   f"Se importaron {count} productos")
                self._load_products()
            else:
                MessageBox.show_error("Error de Importación", msg)
    
    def _export_excel(self):
        """Exporta el catálogo a Excel"""
        filepath = filedialog.asksaveasfilename(
            title="Guardar catálogo",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        
        if filepath:
            success, msg = ExcelHandler.exportar_catalogo(filepath)
            if success:
                MessageBox.show_info("Exportación Exitosa", msg)
            else:
                MessageBox.show_error("Error", msg)
