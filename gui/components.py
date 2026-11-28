"""
Componentes reutilizables de la GUI
"""
import customtkinter as ctk
from tkinter import ttk
from config import THEME_COLOR, SUCCESS_COLOR, ERROR_COLOR, FONT_FAMILY


class StyledButton(ctk.CTkButton):
    """Botón estilizado"""
    def __init__(self, master, text, command=None, variant="primary", **kwargs):
        colors = {
            "primary": (THEME_COLOR, "#1557b0"),
            "success": (SUCCESS_COLOR, "#2d8a46"),
            "danger": (ERROR_COLOR, "#c5221f"),
            "secondary": ("#6c757d", "#545b62"),
        }
        fg_color, hover_color = colors.get(variant, colors["primary"])
        
        super().__init__(
            master,
            text=text,
            command=command,
            fg_color=fg_color,
            hover_color=hover_color,
            font=(FONT_FAMILY, 13),
            height=36,
            corner_radius=8,
            **kwargs
        )


class StyledEntry(ctk.CTkEntry):
    """Campo de entrada estilizado"""
    def __init__(self, master, placeholder="", **kwargs):
        super().__init__(
            master,
            placeholder_text=placeholder,
            font=(FONT_FAMILY, 13),
            height=36,
            corner_radius=8,
            border_width=1,
            **kwargs
        )


class StyledLabel(ctk.CTkLabel):
    """Etiqueta estilizada"""
    def __init__(self, master, text, size="normal", **kwargs):
        sizes = {
            "small": 11,
            "normal": 13,
            "large": 16,
            "title": 24,
        }
        font_size = sizes.get(size, 13)
        
        super().__init__(
            master,
            text=text,
            font=(FONT_FAMILY, font_size),
            **kwargs
        )


class Card(ctk.CTkFrame):
    """Tarjeta contenedora"""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            corner_radius=12,
            fg_color=("white", "#2b2b2b"),
            **kwargs
        )


class DataTable(ctk.CTkFrame):
    """Tabla de datos con Treeview"""
    def __init__(self, master, columns, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       font=(FONT_FAMILY, 11),
                       rowheight=30,
                       background="#ffffff",
                       fieldbackground="#ffffff")
        style.configure("Treeview.Heading", 
                       font=(FONT_FAMILY, 11, "bold"),
                       background=THEME_COLOR,
                       foreground="white")
        style.map("Treeview", background=[("selected", THEME_COLOR)])
        
        container = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        container.pack(fill="both", expand=True, padx=2, pady=2)
        
        self.tree = ttk.Treeview(container, columns=columns, show="headings", selectmode="browse")
        
        scrollbar_y = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, minwidth=50)
    
    def set_column_width(self, column, width):
        """Establece el ancho de una columna"""
        self.tree.column(column, width=width)
    
    def clear(self):
        """Limpia la tabla"""
        for item in self.tree.get_children():
            self.tree.delete(item)
    
    def insert(self, values):
        """Inserta una fila"""
        return self.tree.insert("", "end", values=values)
    
    def get_selected(self):
        """Obtiene la fila seleccionada"""
        selection = self.tree.selection()
        if selection:
            return self.tree.item(selection[0])["values"]
        return None
    
    def bind_select(self, callback):
        """Vincula evento de selección"""
        self.tree.bind("<<TreeviewSelect>>", callback)
    
    def bind_double_click(self, callback):
        """Vincula evento de doble click"""
        self.tree.bind("<Double-1>", callback)


class SearchBar(ctk.CTkFrame):
    """Barra de búsqueda"""
    def __init__(self, master, placeholder="Buscar...", command=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.entry = StyledEntry(self, placeholder=placeholder, width=300)
        self.entry.pack(side="left", padx=(0, 10))
        
        self.btn = StyledButton(self, text="Buscar", command=command, width=100)
        self.btn.pack(side="left")
        
        self.entry.bind("<Return>", lambda e: command() if command else None)
    
    def get(self):
        """Obtiene el texto de búsqueda"""
        return self.entry.get()
    
    def clear(self):
        """Limpia el campo"""
        self.entry.delete(0, "end")


class StatCard(Card):
    """Tarjeta de estadística"""
    def __init__(self, master, title, value, icon="", color=THEME_COLOR, **kwargs):
        super().__init__(master, **kwargs)
        
        self.configure(border_width=2, border_color=color)
        
        title_label = StyledLabel(self, text=title, size="small")
        title_label.pack(pady=(15, 5))
        
        self.value_label = StyledLabel(self, text=value, size="title")
        self.value_label.configure(text_color=color)
        self.value_label.pack(pady=(0, 15))
    
    def update_value(self, value):
        """Actualiza el valor"""
        self.value_label.configure(text=value)


class MessageBox:
    """Cuadros de diálogo"""
    @staticmethod
    def show_info(title, message):
        """Muestra mensaje de información"""
        dialog = ctk.CTkToplevel()
        dialog.title(title)
        dialog.geometry("400x150")
        dialog.transient()
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text=message, font=(FONT_FAMILY, 13), wraplength=350).pack(pady=30)
        StyledButton(dialog, text="Aceptar", command=dialog.destroy, width=100).pack()
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 400) // 2
        y = (dialog.winfo_screenheight() - 150) // 2
        dialog.geometry(f"+{x}+{y}")
    
    @staticmethod
    def show_error(title, message):
        """Muestra mensaje de error"""
        dialog = ctk.CTkToplevel()
        dialog.title(title)
        dialog.geometry("400x150")
        dialog.transient()
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text=message, font=(FONT_FAMILY, 13), 
                    text_color=ERROR_COLOR, wraplength=350).pack(pady=30)
        StyledButton(dialog, text="Aceptar", command=dialog.destroy, 
                    variant="danger", width=100).pack()
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 400) // 2
        y = (dialog.winfo_screenheight() - 150) // 2
        dialog.geometry(f"+{x}+{y}")
    
    @staticmethod
    def ask_confirm(title, message, callback):
        """Muestra confirmación"""
        dialog = ctk.CTkToplevel()
        dialog.title(title)
        dialog.geometry("400x180")
        dialog.transient()
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text=message, font=(FONT_FAMILY, 13), wraplength=350).pack(pady=30)
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        def on_yes():
            dialog.destroy()
            callback(True)
        
        def on_no():
            dialog.destroy()
            callback(False)
        
        StyledButton(btn_frame, text="Sí", command=on_yes, 
                    variant="primary", width=80).pack(side="left", padx=10)
        StyledButton(btn_frame, text="No", command=on_no, 
                    variant="secondary", width=80).pack(side="left", padx=10)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 400) // 2
        y = (dialog.winfo_screenheight() - 180) // 2
        dialog.geometry(f"+{x}+{y}")
