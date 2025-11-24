"""
Servicio de Usuarios
Maneja la lógica de negocio para usuarios
"""
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from rest_framework import status

from ..models import User


class UserService:
    """Servicio para gestión de usuarios"""
    
    @staticmethod
    def update_user_profile(user, first_name=None, last_name=None, team_preference=None, phone=None, bio=None, avatar=None):
        """
        Actualizar perfil del usuario
        """
        try:
            if first_name is not None:
                user.first_name = first_name
            if last_name is not None:
                user.last_name = last_name
            if team_preference is not None:
                user.team_preference = team_preference
            if phone is not None:
                user.phone = phone
            if bio is not None:
                user.bio = bio
            if avatar is not None:
                user.avatar = avatar
            
            user.save()
            
            return {
                'success': True,
                'message': 'Perfil actualizado exitosamente',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'team_preference': user.team_preference,
                    'is_premium': user.is_premium,
                    'phone': user.phone,
                    'bio': user.bio,
                },
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al actualizar perfil: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
    
    @staticmethod
    def change_password(user, old_password, new_password):
        """
        Cambiar contraseña del usuario
        """
        try:
            if not user.check_password(old_password):
                return {
                    'success': False,
                    'message': 'La contraseña actual es incorrecta',
                    'status': status.HTTP_400_BAD_REQUEST
                }
            
            user.set_password(new_password)
            user.save()
            
            return {
                'success': True,
                'message': 'Contraseña cambiada exitosamente',
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al cambiar contraseña: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }


class AdminUserService:
    """Servicio para administración de usuarios"""
    
    @staticmethod
    def get_user_stats():
        """
        Obtener estadísticas de usuarios
        """
        try:
            now = timezone.now()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            week_start = now - timedelta(days=7)
            month_start = now - timedelta(days=30)
            
            stats = {
                'total_users': User.objects.count(),
                'active_users': User.objects.filter(is_active=True).count(),
                'premium_users': User.objects.filter(is_premium=True).count(),
                'staff_users': User.objects.filter(is_staff=True).count(),
                'new_users_today': User.objects.filter(date_joined__gte=today_start).count(),
                'new_users_week': User.objects.filter(date_joined__gte=week_start).count(),
                'new_users_month': User.objects.filter(date_joined__gte=month_start).count(),
            }
            
            return {
                'success': True,
                'stats': stats,
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al obtener estadísticas: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
    
    @staticmethod
    def get_users_filtered(search=None, is_premium=None, is_active=None, is_staff=None):
        """
        Obtener usuarios con filtros
        """
        try:
            queryset = User.objects.all().order_by('-date_joined')
            
            # Búsqueda por término
            if search:
                queryset = queryset.filter(
                    Q(username__icontains=search) |
                    Q(email__icontains=search) |
                    Q(first_name__icontains=search) |
                    Q(last_name__icontains=search)
                )
            
            # Filtro por estado premium
            if is_premium is not None:
                queryset = queryset.filter(is_premium=is_premium)
            
            # Filtro por estado activo
            if is_active is not None:
                queryset = queryset.filter(is_active=is_active)
            
            # Filtro por staff
            if is_staff is not None:
                queryset = queryset.filter(is_staff=is_staff)
            
            return {
                'success': True,
                'users': queryset,
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al filtrar usuarios: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
    
    @staticmethod
    def get_user_by_id(user_id):
        """
        Obtener usuario por ID
        """
        try:
            user = User.objects.get(id=user_id)
            return {
                'success': True,
                'user': user,
                'status': status.HTTP_200_OK
            }
        
        except User.DoesNotExist:
            return {
                'success': False,
                'message': 'Usuario no encontrado',
                'status': status.HTTP_404_NOT_FOUND
            }
    
    @staticmethod
    def update_user(user, **kwargs):
        """
        Actualizar usuario por admin
        """
        try:
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            user.save()
            
            return {
                'success': True,
                'message': 'Usuario actualizado exitosamente',
                'user': user,
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al actualizar usuario: {str(e)}',
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
    
    @staticmethod
    def delete_user(user_id, current_user_id):
        """
        Eliminar usuario (prevenir auto-eliminación)
        """
        try:
            user = User.objects.get(id=user_id)
            
            # Prevenir auto-eliminación
            if user.id == current_user_id:
                return {
                    'success': False,
                    'message': 'No puedes eliminar tu propia cuenta',
                    'status': status.HTTP_400_BAD_REQUEST
                }
            
            username = user.username
            user.delete()
            
            return {
                'success': True,
                'message': f'Usuario {username} eliminado exitosamente',
                'status': status.HTTP_200_OK
            }
        
        except User.DoesNotExist:
            return {
                'success': False,
                'message': 'Usuario no encontrado',
                'status': status.HTTP_404_NOT_FOUND
            }
    
    @staticmethod
    def toggle_user_status(user_id, current_user_id):
        """
        Activar/desactivar usuario
        """
        try:
            user = User.objects.get(id=user_id)
            
            # Prevenir cambio de propio estado
            if user.id == current_user_id:
                return {
                    'success': False,
                    'message': 'No puedes cambiar tu propio estado',
                    'status': status.HTTP_400_BAD_REQUEST
                }
            
            user.is_active = not user.is_active
            user.save()
            
            status_text = 'activado' if user.is_active else 'desactivado'
            return {
                'success': True,
                'message': f'Usuario {status_text} exitosamente',
                'is_active': user.is_active,
                'status': status.HTTP_200_OK
            }
        
        except User.DoesNotExist:
            return {
                'success': False,
                'message': 'Usuario no encontrado',
                'status': status.HTTP_404_NOT_FOUND
            }
    
    @staticmethod
    def toggle_premium(user_id):
        """
        Activar/desactivar premium
        """
        try:
            user = User.objects.get(id=user_id)
            user.is_premium = not user.is_premium
            user.save()
            
            status_text = 'activado' if user.is_premium else 'desactivado'
            return {
                'success': True,
                'message': f'Premium {status_text} exitosamente',
                'is_premium': user.is_premium,
                'status': status.HTTP_200_OK
            }
        
        except User.DoesNotExist:
            return {
                'success': False,
                'message': 'Usuario no encontrado',
                'status': status.HTTP_404_NOT_FOUND
            }
