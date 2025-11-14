from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth import logout
from django.db.models import Q, Count
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta

from .serializers import (
    RegisterSerializer, 
    LoginSerializer, 
    UserSerializer,
    UserUpdateSerializer,
    ChangePasswordSerializer,
    AdminUserSerializer,
    UserStatsSerializer
)
from .models import User


class RegisterView(APIView):
    """Vista para registro de nuevos usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generar tokens JWT
            refresh = RefreshToken.for_user(user)
            
            return Response({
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
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Vista para login de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generar tokens JWT
            refresh = RefreshToken.for_user(user)
            
            return Response({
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
                }
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """Vista para logout de usuarios"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            logout(request)
            return Response({
                'message': 'Logout exitoso'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': 'Token inválido o ya usado'
            }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """Vista para obtener perfil del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UserUpdateView(APIView):
    """Vista para actualizar perfil del usuario"""
    permission_classes = [IsAuthenticated]
    
    def put(self, request):
        serializer = UserUpdateSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Perfil actualizado exitosamente',
                'user': UserSerializer(request.user).data
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """Vista para cambiar contraseña"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            # Cambiar la contraseña
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            
            return Response({
                'message': 'Contraseña cambiada exitosamente'
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserListView(generics.ListAPIView):
    """Vista para listar usuarios (solo para administradores)"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtrar usuarios según permisos"""
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)


# ============================================
# VISTAS DE ADMINISTRADOR
# ============================================

class AdminUserStatsView(APIView):
    """Vista para estadísticas de usuarios (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def get(self, request):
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
        
        serializer = UserStatsSerializer(stats)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminUserListView(generics.ListAPIView):
    """Vista para listar todos los usuarios con búsqueda y filtrado (solo administradores)"""
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        queryset = User.objects.all().order_by('-date_joined')
        
        # Búsqueda por término
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(email__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search)
            )
        
        # Filtro por estado premium
        is_premium = self.request.query_params.get('is_premium', None)
        if is_premium is not None:
            queryset = queryset.filter(is_premium=is_premium.lower() == 'true')
        
        # Filtro por estado activo
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        # Filtro por staff
        is_staff = self.request.query_params.get('is_staff', None)
        if is_staff is not None:
            queryset = queryset.filter(is_staff=is_staff.lower() == 'true')
        
        return queryset


class AdminUserDetailView(APIView):
    """Vista para obtener detalles de un usuario específico (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            serializer = AdminUserSerializer(user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class AdminUserUpdateView(APIView):
    """Vista para actualizar usuario (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def put(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = AdminUserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Usuario actualizado exitosamente',
                'user': serializer.data
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminUserDeleteView(APIView):
    """Vista para eliminar usuario (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def delete(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            
            # Prevenir que se elimine a sí mismo
            if user.id == request.user.id:
                return Response(
                    {'error': 'No puedes eliminar tu propia cuenta'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            username = user.username
            user.delete()
            
            return Response({
                'message': f'Usuario {username} eliminado exitosamente'
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class AdminToggleUserStatusView(APIView):
    """Vista para activar/desactivar usuario (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            
            # Prevenir que se desactive a sí mismo
            if user.id == request.user.id:
                return Response(
                    {'error': 'No puedes cambiar tu propio estado'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user.is_active = not user.is_active
            user.save()
            
            status_text = 'activado' if user.is_active else 'desactivado'
            return Response({
                'message': f'Usuario {status_text} exitosamente',
                'is_active': user.is_active
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class AdminTogglePremiumView(APIView):
    """Vista para activar/desactivar premium (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            user.is_premium = not user.is_premium
            user.save()
            
            status_text = 'activado' if user.is_premium else 'desactivado'
            return Response({
                'message': f'Premium {status_text} exitosamente',
                'is_premium': user.is_premium
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class PasswordResetRequestView(APIView):
    """Vista para solicitar recuperación de contraseña"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        
        if not email:
            return Response(
                {'error': 'El email es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
            
            # Generar token y uid
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # URL del frontend para resetear contraseña
            frontend_url = settings.CORS_ALLOWED_ORIGINS[0] if settings.CORS_ALLOWED_ORIGINS else 'http://localhost:5173'
            reset_url = f"{frontend_url}/reset-password/{uid}/{token}"
            
            # Enviar email
            subject = 'Recuperación de Contraseña - Predicción App'
            message = f"""
Hola {user.username},

Has solicitado restablecer tu contraseña.

Haz clic en el siguiente enlace para crear una nueva contraseña:
{reset_url}

Este enlace expirará en 24 horas.

Si no solicitaste este cambio, puedes ignorar este correo.

Saludos,
El equipo de Predicción App
            """
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
                
                return Response({
                    'message': 'Se ha enviado un enlace de recuperación a tu correo electrónico'
                }, status=status.HTTP_200_OK)
                
            except Exception as e:
                # Log del error completo para debugging
                import traceback
                print(f"\n{'='*60}")
                print(f"ERROR AL ENVIAR EMAIL:")
                print(f"{'='*60}")
                print(f"Tipo de error: {type(e).__name__}")
                print(f"Mensaje: {str(e)}")
                print(f"Email destino: {user.email}")
                print(f"Email origen: {settings.DEFAULT_FROM_EMAIL}")
                print(f"Backend: {settings.EMAIL_BACKEND}")
                print(f"Host: {settings.EMAIL_HOST}")
                print(f"Usuario: {settings.EMAIL_HOST_USER}")
                print(f"\nTraceback completo:")
                traceback.print_exc()
                print(f"{'='*60}\n")
                
                # Mensaje más descriptivo para el usuario
                error_msg = str(e)
                if 'authentication' in error_msg.lower():
                    return Response({
                        'error': 'Error de autenticación con el servidor de email. Verifica las credenciales en .env'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                elif 'connection' in error_msg.lower():
                    return Response({
                        'error': 'No se pudo conectar al servidor de email. Verifica tu conexión a internet.'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                else:
                    return Response({
                        'error': f'Error al enviar el correo: {error_msg}'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except User.DoesNotExist:
            # Devolver error específico si el usuario no existe
            return Response({
                'error': 'No existe una cuenta asociada a este correo'
            }, status=status.HTTP_404_NOT_FOUND)


class PasswordResetConfirmView(APIView):
    """Vista para confirmar el reseteo de contraseña"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        uid = request.data.get('uid')
        token = request.data.get('token')
        new_password = request.data.get('new_password')
        
        if not all([uid, token, new_password]):
            return Response(
                {'error': 'Todos los campos son requeridos'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Decodificar el uid
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
            
            # Verificar el token
            if not default_token_generator.check_token(user, token):
                return Response(
                    {'error': 'El enlace de recuperación es inválido o ha expirado'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Cambiar la contraseña
            user.set_password(new_password)
            user.save()
            
            return Response({
                'message': 'Contraseña actualizada exitosamente'
            }, status=status.HTTP_200_OK)
            
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {'error': 'El enlace de recuperación es inválido'},
                status=status.HTTP_400_BAD_REQUEST
            )

