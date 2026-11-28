"""
Servicio de autenticación
"""
import bcrypt
from typing import Optional, Tuple
from database import get_db, Usuario


class AuthService:
    _current_user: Optional[Usuario] = None
    
    @classmethod
    def login(cls, username: str, password: str) -> Tuple[bool, str]:
        """Intenta autenticar al usuario"""
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM usuarios WHERE username = ? AND activo = 1",
                (username,)
            )
            row = cursor.fetchone()
            
            if not row:
                return False, "Usuario no encontrado"
            
            if not bcrypt.checkpw(password.encode('utf-8'), row['password_hash'].encode('utf-8')):
                return False, "Contraseña incorrecta"
            
            cls._current_user = Usuario(
                id=row['id'],
                username=row['username'],
                password_hash=row['password_hash'],
                nombre_completo=row['nombre_completo'] or row['username'],
                rol=row['rol'],
                activo=bool(row['activo']),
                created_at=row['created_at']
            )
            
            return True, "Login exitoso"
    
    @classmethod
    def logout(cls):
        """Cierra la sesión del usuario"""
        cls._current_user = None
    
    @classmethod
    def get_current_user(cls) -> Optional[Usuario]:
        """Retorna el usuario actual"""
        return cls._current_user
    
    @classmethod
    def is_admin(cls) -> bool:
        """Verifica si el usuario actual es administrador"""
        return cls._current_user is not None and cls._current_user.rol == "admin"
    
    @classmethod
    def is_logged_in(cls) -> bool:
        """Verifica si hay un usuario autenticado"""
        return cls._current_user is not None


class UsuarioService:
    @staticmethod
    def crear_usuario(username: str, password: str, nombre_completo: str, rol: str) -> Tuple[bool, str]:
        """Crea un nuevo usuario"""
        try:
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            with get_db() as conn:
                conn.execute("""
                    INSERT INTO usuarios (username, password_hash, nombre_completo, rol)
                    VALUES (?, ?, ?, ?)
                """, (username, password_hash, nombre_completo, rol))
            
            return True, "Usuario creado exitosamente"
        except Exception as e:
            if "UNIQUE constraint" in str(e):
                return False, "El nombre de usuario ya existe"
            return False, f"Error al crear usuario: {str(e)}"
    
    @staticmethod
    def actualizar_usuario(user_id: int, nombre_completo: str, rol: str, activo: bool) -> Tuple[bool, str]:
        """Actualiza un usuario existente"""
        try:
            with get_db() as conn:
                conn.execute("""
                    UPDATE usuarios SET nombre_completo = ?, rol = ?, activo = ?
                    WHERE id = ?
                """, (nombre_completo, rol, int(activo), user_id))
            return True, "Usuario actualizado"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def cambiar_password(user_id: int, nueva_password: str) -> Tuple[bool, str]:
        """Cambia la contraseña de un usuario"""
        try:
            password_hash = bcrypt.hashpw(nueva_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            with get_db() as conn:
                conn.execute("UPDATE usuarios SET password_hash = ? WHERE id = ?", (password_hash, user_id))
            return True, "Contraseña actualizada"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def listar_usuarios():
        """Lista todos los usuarios"""
        with get_db() as conn:
            cursor = conn.execute("""
                SELECT id, username, nombre_completo, rol, activo, created_at 
                FROM usuarios ORDER BY username
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def eliminar_usuario(user_id: int) -> Tuple[bool, str]:
        """Desactiva un usuario (no elimina físicamente)"""
        try:
            with get_db() as conn:
                conn.execute("UPDATE usuarios SET activo = 0 WHERE id = ?", (user_id,))
            return True, "Usuario eliminado"
        except Exception as e:
            return False, f"Error: {str(e)}"
