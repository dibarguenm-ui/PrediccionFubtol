from django.contrib.auth import authenticate
from ..models import Usuario


class AutenticacionController:
    """Controlador de lógica de autenticación"""
    
    @staticmethod
    def autenticar_usuario(username, password):
        """Autenticar usuario por username o email"""
        user = authenticate(username=username, password=password)
        
        if not user:
            try:
                usuario = Usuario.objects.get(email=username.lower())
                user = authenticate(username=usuario.username, password=password)
            except Usuario.DoesNotExist:
                pass
        
        return user
    
    @staticmethod
    def obtener_usuario(username_o_email):
        """Obtener usuario por username o email"""
        try:
            return Usuario.objects.get(username=username_o_email)
        except Usuario.DoesNotExist:
            try:
                return Usuario.objects.get(email=username_o_email.lower())
            except Usuario.DoesNotExist:
                return None
    
    @staticmethod
    def crear_usuario(username, email, password, **kwargs):
        """Crear nuevo usuario"""
        if Usuario.objects.filter(username=username).exists():
            raise ValueError('El nombre de usuario ya existe.')
        
        if Usuario.objects.filter(email=email.lower()).exists():
            raise ValueError('El correo electrónico ya está registrado.')
        
        user = Usuario.objects.create_user(
            username=username,
            email=email.lower(),
            password=password,
            **kwargs
        )
        return user
