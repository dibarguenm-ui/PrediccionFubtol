"""
Controlador de Autenticación
Maneja la lógica de negocio para registro, login y gestión de contraseñas
"""
from django.contrib.auth import authenticate
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from rest_framework.response import Response
from django.conf import settings

from ..models import User


class AuthenticationController:
    """Controlador de autenticación"""
    
    @staticmethod
    def register_user(username, email, password, first_name=None, last_name=None, team_preference=None, phone=None):
        """
        Registrar un nuevo usuario
        """
        try:
            # Validar que el usuario no exista
            if User.objects.filter(username=username).exists():
                return {
                    'success': False,
                    'message': 'El nombre de usuario ya existe',
                    'status': status.HTTP_400_BAD_REQUEST
                }
            
            if User.objects.filter(email=email.lower()).exists():
                return {
                    'success': False,
                    'message': 'El correo electrónico ya está registrado',
                    'status': status.HTTP_400_BAD_REQUEST
                }
            
            # Crear usuario
            user = User.objects.create_user(
                username=username,
                email=email.lower(),
                password=password,
                first_name=first_name or '',
                last_name=last_name or '',
            )
            
            if team_preference:
                user.team_preference = team_preference
            if phone:
                user.phone = phone
            user.save()
            
            # Generar tokens
            refresh = RefreshToken.for_user(user)
            
            return {
                'success': True,
                'message': 'Usuario creado exitosamente',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'team_preference': user.team_preference,
                    'is_staff': user.is_staff
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'status': status.HTTP_201_CREATED
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al registrar usuario: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
    
    @staticmethod
    def login_user(username, password):
        """
        Autenticar usuario
        """
        try:
            # Intentar autenticar con username
            user = authenticate(username=username, password=password)
            
            if not user:
                # Intentar con email
                try:
                    user_obj = User.objects.get(email=username.lower())
                    user = authenticate(username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass
            
            if not user:
                return {
                    'success': False,
                    'message': 'Credenciales inválidas',
                    'status': status.HTTP_401_UNAUTHORIZED
                }
            
            if not user.is_active:
                return {
                    'success': False,
                    'message': 'Esta cuenta está desactivada',
                    'status': status.HTTP_403_FORBIDDEN
                }
            
            # Generar tokens
            refresh = RefreshToken.for_user(user)
            
            return {
                'success': True,
                'message': 'Login exitoso',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'team_preference': user.team_preference,
                    'is_premium': user.is_premium,
                    'is_staff': user.is_staff,
                    'date_joined': user.date_joined
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error en login: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
    
    @staticmethod
    def get_user_profile(user):
        """
        Obtener perfil del usuario autenticado
        """
        try:
            return {
                'success': True,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'full_name': user.get_full_name(),
                    'team_preference': user.team_preference,
                    'is_premium': user.is_premium,
                    'phone': user.phone,
                    'bio': user.bio,
                    'date_joined': user.date_joined,
                    'total_predictions': user.total_predictions,
                    'last_prediction': user.last_prediction
                },
                'status': status.HTTP_200_OK
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al obtener perfil: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }


class PasswordResetController:
    """Controlador para recuperación de contraseña"""
    
    @staticmethod
    def generate_reset_token(email):
        """
        Generar token para recuperación de contraseña
        """
        try:
            user = User.objects.get(email=email.lower())
            
            # Generar token y uid
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            return {
                'success': True,
                'user': user,
                'token': token,
                'uid': uid,
                'status': status.HTTP_200_OK
            }
        
        except User.DoesNotExist:
            return {
                'success': False,
                'message': 'No existe una cuenta asociada a este correo',
                'status': status.HTTP_404_NOT_FOUND
            }
    
    @staticmethod
    def reset_password(uid, token, new_password):
        """
        Restablecer contraseña con token
        """
        try:
            # Decodificar el uid
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
            
            # Verificar el token
            if not default_token_generator.check_token(user, token):
                return {
                    'success': False,
                    'message': 'El enlace de recuperación es inválido o ha expirado',
                    'status': status.HTTP_400_BAD_REQUEST
                }
            
            # Cambiar la contraseña
            user.set_password(new_password)
            user.save()
            
            return {
                'success': True,
                'message': 'Contraseña actualizada exitosamente',
                'status': status.HTTP_200_OK
            }
        
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return {
                'success': False,
                'message': 'El enlace de recuperación es inválido',
                'status': status.HTTP_400_BAD_REQUEST
            }
