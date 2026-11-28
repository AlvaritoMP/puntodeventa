"""
Vista Principal con navegación lateral
"""
import customtkinter as ctk
from config import APP_NAME, THEME_COLOR, FONT_FAMILY
from modules.auth import AuthService
from .components import StyledLabel


class MainView(ctk.CTkFrame):
    def __init__(self, master, on_logout):
        super().__init__(master, fg_color=("#f0f0f0", "#1a1a1a"))
        self.on_logout = on_logout
        self.current_view = None
        self.nav_buttons = {}
        self._setup_ui()
        self._show_ventas()
    
    def _setup_ui(self):
        """Configura la interfaz principal"""
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=THEME_COLOR)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", pady=20)
        
        logo_text = ctk.CTkLabel(logo_frame, text="🏪", font=(FONT_FAMILY, 36))
        logo_text.pack()
        
        title = ctk.CTkLabel(logo_frame, text="POS Ferias", 
                            font=(FONT_FAMILY, 18, "bold"), text_color="white")
        title.pack()
        
        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, pady=20)
        
        menu_items = [
            ("🛒", "Ventas", self._show_ventas),
            ("📦", "Productos", self._show_productos),
            ("📋", "Boletas", self._show_boletas),
            ("📊", "Reportes", self._show_reportes),
        ]
        
        if AuthService.is_admin():
            menu_items.extend([
                ("👥", "Usuarios", self._show_usuarios),
                ("⚙️", "Configuración", self._show_config),
            ])
        
        for icon, text, command in menu_items:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}  {text}",
                command=command,
                fg_color="transparent",
                hover_color=("#1557b0", "#1557b0"),
                anchor="w",
                height=45,
                font=(FONT_FAMILY, 14),
                text_color="white"
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[text] = btn
        
        user_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        user_frame.pack(fill="x", side="bottom", pady=20, padx=10)
        
        user = AuthService.get_current_user()
        user_name = user.nombre_completo if user else "Usuario"
        user_role = "Administrador" if user and user.rol == "admin" else "Vendedor"
        
        user_label = ctk.CTkLabel(user_frame, text=f"👤 {user_name}",
                                 font=(FONT_FAMILY, 12), text_color="white", anchor="w")
        user_label.pack(fill="x")
        
        role_label = ctk.CTkLabel(user_frame, text=user_role,
                                 font=(FONT_FAMILY, 10), text_color="#cccccc", anchor="w")
        role_label.pack(fill="x")
        
        logout_btn = ctk.CTkButton(
            user_frame,
            text="Cerrar Sesión",
            command=self._do_logout,
            fg_color="transparent",
            hover_color="#c5221f",
            border_width=1,
            border_color="white",
            height=32,
            font=(FONT_FAMILY, 12),
            text_color="white"
        )
        logout_btn.pack(fill="x", pady=(10, 0))
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)
    
    def _highlight_nav(self, active):
        """Resalta el botón de navegación activo"""
        for name, btn in self.nav_buttons.items():
            if name == active:
                btn.configure(fg_color="#1557b0")
            else:
                btn.configure(fg_color="transparent")
    
    def _clear_content(self):
        """Limpia el contenido actual"""
        if self.current_view:
            self.current_view.destroy()
    
    def _show_ventas(self):
        """Muestra la vista de ventas"""
        self._clear_content()
        self._highlight_nav("Ventas")
        from .ventas_view import VentasView
        self.current_view = VentasView(self.content_frame)
        self.current_view.pack(fill="both", expand=True)
    
    def _show_productos(self):
        """Muestra la vista de productos"""
        self._clear_content()
        self._highlight_nav("Productos")
        from .productos_view import ProductosView
        self.current_view = ProductosView(self.content_frame)
        self.current_view.pack(fill="both", expand=True)
    
    def _show_boletas(self):
        """Muestra la vista de boletas"""
        self._clear_content()
        self._highlight_nav("Boletas")
        from .boletas_view import BoletasView
        self.current_view = BoletasView(self.content_frame)
        self.current_view.pack(fill="both", expand=True)
    
    def _show_reportes(self):
        """Muestra la vista de reportes"""
        self._clear_content()
        self._highlight_nav("Reportes")
        from .reportes_view import ReportesView
        self.current_view = ReportesView(self.content_frame)
        self.current_view.pack(fill="both", expand=True)
    
    def _show_usuarios(self):
        """Muestra la vista de usuarios"""
        self._clear_content()
        self._highlight_nav("Usuarios")
        from .usuarios_view import UsuariosView
        self.current_view = UsuariosView(self.content_frame)
        self.current_view.pack(fill="both", expand=True)
    
    def _show_config(self):
        """Muestra la vista de configuración"""
        self._clear_content()
        self._highlight_nav("Configuración")
        from .config_view import ConfigView
        self.current_view = ConfigView(self.content_frame)
        self.current_view.pack(fill="both", expand=True)
    
    def _do_logout(self):
        """Cierra la sesión"""
        AuthService.logout()
        self.on_logout()
