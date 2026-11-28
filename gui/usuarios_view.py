"""
Vista de Gestión de Usuarios (Solo Admin)
"""
import customtkinter as ctk
from config import THEME_COLOR, FONT_FAMILY
from modules.auth import UsuarioService, AuthService
from .components import (
    StyledButton, StyledEntry, StyledLabel, Card, DataTable, MessageBox
)


class UsuariosView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._setup_ui()
        self._load_users()
    
    def _setup_ui(self):
        """Configura la interfaz de usuarios"""
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 15))
        
        title = StyledLabel(top_frame, text="Gestión de Usuarios", size="title")
        title.pack(side="left")
        
        StyledButton(top_frame, text="+ Nuevo Usuario", 
                    command=self._show_user_form, width=140).pack(side="right")
        
        table_card = Card(self)
        table_card.pack(fill="both", expand=True)
        
        self.users_table = DataTable(
            table_card,
            columns=("ID", "Usuario", "Nombre Completo", "Rol", "Estado", "Creado")
        )
        self.users_table.pack(fill="both", expand=True, padx=20, pady=20)
        self.users_table.set_column_width("ID", 50)
        self.users_table.set_column_width("Usuario", 120)
        self.users_table.set_column_width("Nombre Completo", 200)
        self.users_table.set_column_width("Rol", 100)
        self.users_table.set_column_width("Estado", 80)
        self.users_table.set_column_width("Creado", 150)
        
        self.users_table.bind_double_click(self._edit_user)
    
    def _load_users(self):
        """Carga los usuarios"""
        self.users_table.clear()
        usuarios = UsuarioService.listar_usuarios()
        
        for u in usuarios:
            estado = "Activo" if u['activo'] else "Inactivo"
            rol = "Administrador" if u['rol'] == 'admin' else "Vendedor"
            fecha = str(u['created_at'])[:19] if u['created_at'] else ""
            
            self.users_table.insert((
                u['id'],
                u['username'],
                u['nombre_completo'] or u['username'],
                rol,
                estado,
                fecha
            ))
    
    def _show_user_form(self, usuario=None):
        """Muestra el formulario de usuario"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Editar Usuario" if usuario else "Nuevo Usuario")
        dialog.geometry("450x500")
        dialog.transient()
        dialog.grab_set()
        
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        StyledLabel(form_frame, text="Usuario:", size="small").pack(anchor="w")
        username_entry = StyledEntry(form_frame)
        username_entry.pack(fill="x", pady=(5, 15))
        if usuario:
            username_entry.insert(0, usuario['username'])
            username_entry.configure(state="disabled")
        
        StyledLabel(form_frame, text="Nombre Completo:", size="small").pack(anchor="w")
        nombre_entry = StyledEntry(form_frame)
        nombre_entry.pack(fill="x", pady=(5, 15))
        if usuario:
            nombre_entry.insert(0, usuario['nombre_completo'] or '')
        
        if not usuario:
            StyledLabel(form_frame, text="Contraseña:", size="small").pack(anchor="w")
            password_entry = StyledEntry(form_frame)
            password_entry.configure(show="•")
            password_entry.pack(fill="x", pady=(5, 15))
            
            StyledLabel(form_frame, text="Confirmar Contraseña:", size="small").pack(anchor="w")
            confirm_entry = StyledEntry(form_frame)
            confirm_entry.configure(show="•")
            confirm_entry.pack(fill="x", pady=(5, 15))
        
        StyledLabel(form_frame, text="Rol:", size="small").pack(anchor="w")
        rol_combo = ctk.CTkComboBox(form_frame, values=["vendedor", "admin"], width=200)
        rol_combo.pack(anchor="w", pady=(5, 15))
        if usuario:
            rol_combo.set(usuario['rol'])
        else:
            rol_combo.set("vendedor")
        
        if usuario:
            StyledLabel(form_frame, text="Estado:", size="small").pack(anchor="w")
            activo_switch = ctk.CTkSwitch(form_frame, text="Activo")
            activo_switch.pack(anchor="w", pady=(5, 15))
            if usuario['activo']:
                activo_switch.select()
        
        def save():
            if not usuario:
                username = username_entry.get().strip()
                password = password_entry.get()
                confirm = confirm_entry.get()
                nombre = nombre_entry.get().strip()
                rol = rol_combo.get()
                
                if not username or not password:
                    MessageBox.show_error("Error", "Usuario y contraseña son obligatorios")
                    return
                
                if password != confirm:
                    MessageBox.show_error("Error", "Las contraseñas no coinciden")
                    return
                
                if len(password) < 4:
                    MessageBox.show_error("Error", "La contraseña debe tener al menos 4 caracteres")
                    return
                
                success, msg = UsuarioService.crear_usuario(username, password, nombre, rol)
            else:
                nombre = nombre_entry.get().strip()
                rol = rol_combo.get()
                activo = activo_switch.get()
                
                success, msg = UsuarioService.actualizar_usuario(
                    usuario['id'], nombre, rol, activo
                )
            
            if success:
                dialog.destroy()
                self._load_users()
                MessageBox.show_info("Éxito", msg)
            else:
                MessageBox.show_error("Error", msg)
        
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 0))
        
        StyledButton(btn_frame, text="Guardar", command=save, width=100).pack(side="left", padx=5)
        StyledButton(btn_frame, text="Cancelar", command=dialog.destroy, 
                    variant="secondary", width=100).pack(side="left", padx=5)
        
        if usuario:
            def change_password():
                self._show_change_password_dialog(usuario)
            
            def delete():
                current_user = AuthService.get_current_user()
                if current_user and current_user.id == usuario['id']:
                    MessageBox.show_error("Error", "No puede eliminar su propio usuario")
                    return
                
                def on_confirm(confirmed):
                    if confirmed:
                        success, msg = UsuarioService.eliminar_usuario(usuario['id'])
                        if success:
                            dialog.destroy()
                            self._load_users()
                        else:
                            MessageBox.show_error("Error", msg)
                
                MessageBox.ask_confirm("Confirmar", 
                    "¿Está seguro de eliminar este usuario?", on_confirm)
            
            StyledButton(btn_frame, text="🔑 Cambiar Contraseña", 
                        command=change_password, variant="secondary", width=150).pack(side="left", padx=5)
            
            current_user = AuthService.get_current_user()
            if not current_user or current_user.id != usuario['id']:
                StyledButton(btn_frame, text="Eliminar", command=delete, 
                            variant="danger", width=100).pack(side="right", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 450) // 2
        y = (dialog.winfo_screenheight() - 500) // 2
        dialog.geometry(f"+{x}+{y}")
    
    def _edit_user(self, event=None):
        """Edita el usuario seleccionado"""
        selected = self.users_table.get_selected()
        if selected:
            usuarios = UsuarioService.listar_usuarios()
            for u in usuarios:
                if u['id'] == selected[0]:
                    self._show_user_form(u)
                    break
    
    def _show_change_password_dialog(self, usuario):
        """Muestra diálogo para cambiar contraseña"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Cambiar Contraseña")
        dialog.geometry("350x250")
        dialog.transient()
        dialog.grab_set()
        
        form = ctk.CTkFrame(dialog, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=30, pady=30)
        
        StyledLabel(form, text=f"Usuario: {usuario['username']}", size="normal").pack(anchor="w", pady=(0, 15))
        
        StyledLabel(form, text="Nueva Contraseña:", size="small").pack(anchor="w")
        password_entry = StyledEntry(form)
        password_entry.configure(show="•")
        password_entry.pack(fill="x", pady=(5, 15))
        
        StyledLabel(form, text="Confirmar Contraseña:", size="small").pack(anchor="w")
        confirm_entry = StyledEntry(form)
        confirm_entry.configure(show="•")
        confirm_entry.pack(fill="x", pady=(5, 15))
        
        def save():
            password = password_entry.get()
            confirm = confirm_entry.get()
            
            if password != confirm:
                MessageBox.show_error("Error", "Las contraseñas no coinciden")
                return
            
            if len(password) < 4:
                MessageBox.show_error("Error", "La contraseña debe tener al menos 4 caracteres")
                return
            
            success, msg = UsuarioService.cambiar_password(usuario['id'], password)
            
            if success:
                dialog.destroy()
                MessageBox.show_info("Éxito", msg)
            else:
                MessageBox.show_error("Error", msg)
        
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        StyledButton(btn_frame, text="Guardar", command=save, width=100).pack(side="left", padx=5)
        StyledButton(btn_frame, text="Cancelar", command=dialog.destroy, 
                    variant="secondary", width=100).pack(side="left", padx=5)
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 350) // 2
        y = (dialog.winfo_screenheight() - 250) // 2
        dialog.geometry(f"+{x}+{y}")
