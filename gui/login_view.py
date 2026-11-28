"""
Vista de Login
"""
import customtkinter as ctk
from config import APP_NAME, THEME_COLOR, FONT_FAMILY
from .components import StyledButton, StyledEntry, StyledLabel, Card


class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_login_success):
        super().__init__(master, fg_color=("#f0f0f0", "#1a1a1a"))
        self.on_login_success = on_login_success
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura la interfaz de login"""
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        card = Card(center_frame)
        card.pack(padx=40, pady=40)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=50, pady=40)
        
        icon_label = ctk.CTkLabel(
            inner, 
            text="🏪", 
            font=(FONT_FAMILY, 48)
        )
        icon_label.pack(pady=(0, 10))
        
        title = StyledLabel(inner, text="POS Ferias", size="title")
        title.configure(text_color=THEME_COLOR)
        title.pack(pady=(0, 5))
        
        subtitle = StyledLabel(inner, text="Sistema de Punto de Venta", size="normal")
        subtitle.configure(text_color="gray")
        subtitle.pack(pady=(0, 30))
        
        user_label = StyledLabel(inner, text="Usuario")
        user_label.pack(anchor="w")
        
        self.user_entry = StyledEntry(inner, placeholder="Ingrese su usuario", width=280)
        self.user_entry.pack(pady=(5, 15))
        
        pass_label = StyledLabel(inner, text="Contraseña")
        pass_label.pack(anchor="w")
        
        self.pass_entry = StyledEntry(inner, placeholder="Ingrese su contraseña", width=280)
        self.pass_entry.configure(show="•")
        self.pass_entry.pack(pady=(5, 25))
        
        self.error_label = StyledLabel(inner, text="", size="small")
        self.error_label.configure(text_color="#ea4335")
        self.error_label.pack(pady=(0, 10))
        
        login_btn = StyledButton(inner, text="Iniciar Sesión", command=self._do_login, width=280)
        login_btn.pack(pady=(0, 20))
        
        self.pass_entry.bind("<Return>", lambda e: self._do_login())
        self.user_entry.bind("<Return>", lambda e: self.pass_entry.focus())
        
        self.user_entry.focus()
    
    def _do_login(self):
        """Procesa el login"""
        from modules.auth import AuthService
        
        username = self.user_entry.get().strip()
        password = self.pass_entry.get()
        
        if not username or not password:
            self.error_label.configure(text="Ingrese usuario y contraseña")
            return
        
        success, message = AuthService.login(username, password)
        
        if success:
            self.on_login_success()
        else:
            self.error_label.configure(text=message)
            self.pass_entry.delete(0, "end")
            self.pass_entry.focus()
