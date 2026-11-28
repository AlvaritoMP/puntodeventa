"""
Vista de Ventas (Pantalla Principal de POS)
"""
import customtkinter as ctk
from tkinter import ttk
from config import THEME_COLOR, SUCCESS_COLOR, ERROR_COLOR, FONT_FAMILY
from database import ItemVenta
from modules.productos import ProductoService
from modules.ventas import VentaService
from modules.auth import AuthService
from modules.config import FeriaService
from utils.printer import imprimir_ticket_venta
from .components import (
    StyledButton, StyledEntry, StyledLabel, Card, DataTable, MessageBox
)


class VentasView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.items = []
        self._setup_ui()
        self._update_numero_nota()
    
    def _setup_ui(self):
        """Configura la interfaz de ventas"""
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 15))
        
        title = StyledLabel(top_frame, text="Nueva Venta", size="title")
        title.pack(side="left")
        
        self.nota_label = StyledLabel(top_frame, text="Nota: ---", size="large")
        self.nota_label.configure(text_color=THEME_COLOR)
        self.nota_label.pack(side="right")
        
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True)
        
        left_panel = ctk.CTkFrame(main_container, fg_color="transparent")
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        scan_card = Card(left_panel)
        scan_card.pack(fill="x", pady=(0, 15))
        
        scan_inner = ctk.CTkFrame(scan_card, fg_color="transparent")
        scan_inner.pack(fill="x", padx=20, pady=15)
        
        scan_label = StyledLabel(scan_inner, text="📱 Escanear Código EAN", size="normal")
        scan_label.pack(anchor="w")
        
        scan_row = ctk.CTkFrame(scan_inner, fg_color="transparent")
        scan_row.pack(fill="x", pady=(10, 0))
        
        self.ean_entry = StyledEntry(scan_row, placeholder="Escanee o ingrese código EAN...", width=400)
        self.ean_entry.pack(side="left", padx=(0, 10))
        self.ean_entry.bind("<Return>", self._on_ean_scan)
        
        add_btn = StyledButton(scan_row, text="Agregar", command=self._on_ean_scan, width=100)
        add_btn.pack(side="left", padx=(0, 10))
        
        search_btn = StyledButton(scan_row, text="Buscar Producto", 
                                 command=self._show_search_dialog, variant="secondary", width=130)
        search_btn.pack(side="left")
        
        items_card = Card(left_panel)
        items_card.pack(fill="both", expand=True)
        
        items_header = ctk.CTkFrame(items_card, fg_color="transparent")
        items_header.pack(fill="x", padx=20, pady=(15, 10))
        
        items_label = StyledLabel(items_header, text="Productos en la Venta", size="large")
        items_label.pack(side="left")
        
        clear_btn = StyledButton(items_header, text="Limpiar", 
                                command=self._clear_items, variant="secondary", width=80)
        clear_btn.pack(side="right")
        
        self.items_table = DataTable(
            items_card, 
            columns=("EAN", "Descripción", "Cant.", "P. Unit.", "Subtotal")
        )
        self.items_table.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.items_table.set_column_width("EAN", 120)
        self.items_table.set_column_width("Descripción", 300)
        self.items_table.set_column_width("Cant.", 60)
        self.items_table.set_column_width("P. Unit.", 100)
        self.items_table.set_column_width("Subtotal", 100)
        self.items_table.bind_double_click(self._edit_quantity)
        
        right_panel = ctk.CTkFrame(main_container, fg_color="transparent", width=350)
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)
        
        client_card = Card(right_panel)
        client_card.pack(fill="x", pady=(0, 15))
        
        client_inner = ctk.CTkFrame(client_card, fg_color="transparent")
        client_inner.pack(fill="x", padx=20, pady=15)
        
        client_label = StyledLabel(client_inner, text="👤 Datos del Cliente (Opcional)", size="normal")
        client_label.pack(anchor="w", pady=(0, 10))
        
        name_label = StyledLabel(client_inner, text="Nombre", size="small")
        name_label.pack(anchor="w")
        self.client_name = StyledEntry(client_inner, placeholder="Nombre del cliente")
        self.client_name.pack(fill="x", pady=(5, 10))
        
        dni_label = StyledLabel(client_inner, text="DNI", size="small")
        dni_label.pack(anchor="w")
        self.client_dni = StyledEntry(client_inner, placeholder="DNI")
        self.client_dni.pack(fill="x", pady=(5, 10))
        
        email_label = StyledLabel(client_inner, text="Correo", size="small")
        email_label.pack(anchor="w")
        self.client_email = StyledEntry(client_inner, placeholder="correo@ejemplo.com")
        self.client_email.pack(fill="x", pady=(5, 0))
        
        total_card = Card(right_panel)
        total_card.pack(fill="x", pady=(0, 15))
        total_card.configure(border_width=2, border_color=THEME_COLOR)
        
        total_inner = ctk.CTkFrame(total_card, fg_color="transparent")
        total_inner.pack(fill="x", padx=20, pady=20)
        
        items_count_label = StyledLabel(total_inner, text="Items:", size="normal")
        items_count_label.pack(anchor="w")
        self.items_count = StyledLabel(total_inner, text="0", size="large")
        self.items_count.pack(anchor="w")
        
        ctk.CTkFrame(total_inner, height=1, fg_color="gray").pack(fill="x", pady=15)
        
        total_label = StyledLabel(total_inner, text="TOTAL:", size="large")
        total_label.pack(anchor="w")
        self.total_amount = StyledLabel(total_inner, text="S/ 0.00", size="title")
        self.total_amount.configure(text_color=THEME_COLOR)
        self.total_amount.pack(anchor="w")
        
        actions_card = Card(right_panel)
        actions_card.pack(fill="x")
        
        actions_inner = ctk.CTkFrame(actions_card, fg_color="transparent")
        actions_inner.pack(fill="x", padx=20, pady=20)
        
        self.process_btn = StyledButton(
            actions_inner, 
            text="💳 Procesar Venta", 
            command=self._process_sale,
            variant="success"
        )
        self.process_btn.pack(fill="x", pady=(0, 10))
        
        self.print_btn = StyledButton(
            actions_inner,
            text="🖨️ Procesar e Imprimir",
            command=lambda: self._process_sale(print_ticket=True)
        )
        self.print_btn.pack(fill="x")
        
        self.ean_entry.focus()
    
    def _update_numero_nota(self):
        """Actualiza el número de nota"""
        numero = VentaService.obtener_siguiente_numero()
        self.nota_label.configure(text=f"Nota: {numero}")
    
    def _on_ean_scan(self, event=None):
        """Procesa el escaneo de un código EAN"""
        ean = self.ean_entry.get().strip()
        if not ean:
            return
        
        producto = ProductoService.buscar_por_ean(ean)
        if not producto:
            producto = ProductoService.buscar_por_sku(ean)
        
        if producto:
            self._add_item(producto)
            self.ean_entry.delete(0, "end")
        else:
            MessageBox.show_error("Producto no encontrado", 
                                f"No se encontró producto con código: {ean}")
        
        self.ean_entry.focus()
    
    def _add_item(self, producto, cantidad=1):
        """Agrega un producto a la venta"""
        for item in self.items:
            if item.producto.id == producto.id:
                item.cantidad += cantidad
                self._refresh_items_table()
                return
        
        self.items.append(ItemVenta(producto=producto, cantidad=cantidad))
        self._refresh_items_table()
    
    def _refresh_items_table(self):
        """Actualiza la tabla de items"""
        self.items_table.clear()
        total = 0
        count = 0
        
        for item in self.items:
            self.items_table.insert((
                item.producto.ean,
                item.producto.descripcion[:40],
                item.cantidad,
                f"S/ {item.producto.precio:.2f}",
                f"S/ {item.subtotal:.2f}"
            ))
            total += item.subtotal
            count += item.cantidad
        
        self.items_count.configure(text=str(count))
        self.total_amount.configure(text=f"S/ {total:.2f}")
    
    def _clear_items(self):
        """Limpia los items de la venta"""
        self.items = []
        self._refresh_items_table()
        self.client_name.delete(0, "end")
        self.client_dni.delete(0, "end")
        self.client_email.delete(0, "end")
        self._update_numero_nota()
    
    def _edit_quantity(self, event=None):
        """Edita la cantidad de un item"""
        selected = self.items_table.get_selected()
        if not selected:
            return
        
        ean = selected[0]
        for item in self.items:
            if item.producto.ean == ean:
                self._show_quantity_dialog(item)
                break
    
    def _show_quantity_dialog(self, item):
        """Muestra diálogo para editar cantidad"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Editar Cantidad")
        dialog.geometry("300x200")
        dialog.transient()
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text=item.producto.descripcion[:30], 
                    font=(FONT_FAMILY, 13)).pack(pady=20)
        
        qty_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        qty_frame.pack()
        
        ctk.CTkLabel(qty_frame, text="Cantidad:", font=(FONT_FAMILY, 13)).pack(side="left", padx=5)
        qty_entry = StyledEntry(qty_frame, width=80)
        qty_entry.insert(0, str(item.cantidad))
        qty_entry.pack(side="left", padx=5)
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        def save():
            try:
                new_qty = int(qty_entry.get())
                if new_qty <= 0:
                    self.items.remove(item)
                else:
                    item.cantidad = new_qty
                self._refresh_items_table()
                dialog.destroy()
            except ValueError:
                pass
        
        def delete():
            self.items.remove(item)
            self._refresh_items_table()
            dialog.destroy()
        
        StyledButton(btn_frame, text="Guardar", command=save, width=80).pack(side="left", padx=5)
        StyledButton(btn_frame, text="Eliminar", command=delete, 
                    variant="danger", width=80).pack(side="left", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 300) // 2
        y = (dialog.winfo_screenheight() - 200) // 2
        dialog.geometry(f"+{x}+{y}")
    
    def _show_search_dialog(self):
        """Muestra diálogo de búsqueda de productos"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Buscar Producto")
        dialog.geometry("700x500")
        dialog.transient()
        dialog.grab_set()
        
        search_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=20)
        
        search_entry = StyledEntry(search_frame, placeholder="Buscar por descripción, EAN o SKU...", width=400)
        search_entry.pack(side="left", padx=(0, 10))
        
        results_table = DataTable(dialog, columns=("EAN", "SKU", "Descripción", "Precio"))
        results_table.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        results_table.set_column_width("EAN", 120)
        results_table.set_column_width("SKU", 100)
        results_table.set_column_width("Descripción", 300)
        results_table.set_column_width("Precio", 100)
        
        def do_search(event=None):
            term = search_entry.get().strip()
            results_table.clear()
            if term:
                productos = ProductoService.buscar(term)
                for p in productos:
                    results_table.insert((p.ean, p.sku, p.descripcion, f"S/ {p.precio:.2f}"))
        
        def select_product(event=None):
            selected = results_table.get_selected()
            if selected:
                producto = ProductoService.buscar_por_ean(selected[0])
                if producto:
                    self._add_item(producto)
                    dialog.destroy()
        
        search_entry.bind("<Return>", do_search)
        results_table.bind_double_click(select_product)
        
        StyledButton(search_frame, text="Buscar", command=do_search, width=100).pack(side="left")
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 700) // 2
        y = (dialog.winfo_screenheight() - 500) // 2
        dialog.geometry(f"+{x}+{y}")
        
        search_entry.focus()
    
    def _process_sale(self, print_ticket=False):
        """Procesa la venta"""
        if not self.items:
            MessageBox.show_error("Error", "No hay productos en la venta")
            return
        
        user = AuthService.get_current_user()
        if not user:
            MessageBox.show_error("Error", "Sesión no válida")
            return
        
        feria = FeriaService.obtener_activa()
        feria_id = feria['id'] if feria else None
        
        success, numero, nota_id = VentaService.crear_venta(
            items=self.items,
            usuario_id=user.id,
            cliente_nombre=self.client_name.get().strip(),
            cliente_dni=self.client_dni.get().strip(),
            cliente_correo=self.client_email.get().strip(),
            feria_id=feria_id
        )
        
        if success:
            MessageBox.show_info("Venta Exitosa", f"Venta {numero} registrada correctamente")
            
            if print_ticket:
                venta = VentaService.obtener_venta(nota_id)
                if venta:
                    imprimir_ticket_venta(venta)
            
            self._clear_items()
        else:
            MessageBox.show_error("Error", numero)
