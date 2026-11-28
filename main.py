#!/usr/bin/env python3
"""
POS Ferias - Sistema de Punto de Venta para Ferias Móviles
Copyright 2024 - Sistema portable de gestión de ventas para ferias de perfumes
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from config import APP_NAME, APP_VERSION, THEME_COLOR
from database.init_db import init_database


class POSApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1280x800")
        self.minsize(1024, 700)
        
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self._center_window()
        
        init_database()
        
        self.current_view = None
        self._show_login()
    
    def _center_window(self):
        """Centra la ventana en la pantalla"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"+{x}+{y}")
    
    def _clear_view(self):
        """Limpia la vista actual"""
        if self.current_view:
            self.current_view.destroy()
            self.current_view = None
    
    def _show_login(self):
        """Muestra la pantalla de login"""
        self._clear_view()
        from gui.login_view import LoginView
        self.current_view = LoginView(self, self._on_login_success)
        self.current_view.pack(fill="both", expand=True)
    
    def _on_login_success(self):
        """Callback cuando el login es exitoso"""
        self._clear_view()
        from gui.main_view import MainView
        self.current_view = MainView(self, self._on_logout)
        self.current_view.pack(fill="both", expand=True)
    
    def _on_logout(self):
        """Callback cuando el usuario cierra sesión"""
        self._show_login()


def main():
    """Punto de entrada principal"""
    print(f"\n{'='*50}")
    print(f"  {APP_NAME}")
    print(f"  Versión {APP_VERSION}")
    print(f"{'='*50}\n")
    
    app = POSApp()
    app.mainloop()


if __name__ == "__main__":
    main()
