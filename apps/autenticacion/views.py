from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import logout
from django.conf import settings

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
from .controllers.auth_controller import AuthenticationController, PasswordResetController
from .services.user_service import UserService, AdminUserService
from .services.email_service import EmailService


# ============================================
# VISTAS DE AUTENTICACIÓN
# ============================================

class RegisterView(APIView):
    """Vista para registro de nuevos usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            result = AuthenticationController.register_user(
                username=serializer.validated_data['username'],
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password'],
                first_name=serializer.validated_data.get('first_name'),
                last_name=serializer.validated_data.get('last_name'),
                team_preference=serializer.validated_data.get('team_preference'),
                phone=serializer.validated_data.get('phone'),
            )
            
            return Response(
                {
                    'message': result['message'],
                    'user': result.get('user'),
                    'tokens': result.get('tokens')
                },
                status=result['status']
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Vista para login de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            result = AuthenticationController.login_user(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            
            return Response(
                {
                    'message': result['message'],
                    'user': result.get('user'),
                    'tokens': result.get('tokens')
                },
                status=result['status']
            )
        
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
        result = AuthenticationController.get_user_profile(request.user)
        return Response(result['user'], status=result['status'])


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
            result = UserService.update_user_profile(
                request.user,
                first_name=serializer.validated_data.get('first_name'),
                last_name=serializer.validated_data.get('last_name'),
                team_preference=serializer.validated_data.get('team_preference'),
                phone=serializer.validated_data.get('phone'),
                bio=serializer.validated_data.get('bio'),
                avatar=serializer.validated_data.get('avatar'),
            )
            
            return Response(
                {
                    'message': result['message'],
                    'user': result.get('user')
                },
                status=result['status']
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """Vista para cambiar contraseña"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            result = UserService.change_password(
                request.user,
                serializer.validated_data['old_password'],
                serializer.validated_data['new_password']
            )
            
            return Response(
                {'message': result['message']},
                status=result['status']
            )
        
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
        result = AdminUserService.get_user_stats()
        
        if result['success']:
            serializer = UserStatsSerializer(result['stats'])
            return Response(serializer.data, status=result['status'])
        
        return Response(
            {'error': result['message']},
            status=result['status']
        )


class AdminUserListView(generics.ListAPIView):
    """Vista para listar todos los usuarios con búsqueda y filtrado (solo administradores)"""
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        search = self.request.query_params.get('search', None)
        is_premium = self.request.query_params.get('is_premium', None)
        is_active = self.request.query_params.get('is_active', None)
        is_staff = self.request.query_params.get('is_staff', None)
        
        # Convertir strings a booleanos
        is_premium = is_premium.lower() == 'true' if is_premium else None
        is_active = is_active.lower() == 'true' if is_active else None
        is_staff = is_staff.lower() == 'true' if is_staff else None
        
        result = AdminUserService.get_users_filtered(
            search=search,
            is_premium=is_premium,
            is_active=is_active,
            is_staff=is_staff
        )
        
        return result['users']


class AdminUserDetailView(APIView):
    """Vista para obtener detalles de un usuario específico (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def get(self, request, user_id):
        result = AdminUserService.get_user_by_id(user_id)
        
        if result['success']:
            serializer = AdminUserSerializer(result['user'])
            return Response(serializer.data, status=result['status'])
        
        return Response(
            {'error': result['message']},
            status=result['status']
        )


class AdminUserUpdateView(APIView):
    """Vista para actualizar usuario (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def put(self, request, user_id):
        result = AdminUserService.get_user_by_id(user_id)
        
        if not result['success']:
            return Response(
                {'error': result['message']},
                status=result['status']
            )
        
        user = result['user']
        serializer = AdminUserSerializer(user, data=request.data, partial=True)
        
        if serializer.is_valid():
            update_result = AdminUserService.update_user(user, **serializer.validated_data)
            
            return Response(
                {
                    'message': update_result['message'],
                    'user': AdminUserSerializer(update_result['user']).data
                },
                status=update_result['status']
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminUserDeleteView(APIView):
    """Vista para eliminar usuario (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def delete(self, request, user_id):
        result = AdminUserService.delete_user(user_id, request.user.id)
        
        return Response(
            {'message': result['message']},
            status=result['status']
        )


class AdminToggleUserStatusView(APIView):
    """Vista para activar/desactivar usuario (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def post(self, request, user_id):
        result = AdminUserService.toggle_user_status(user_id, request.user.id)
        
        return Response(
            {
                'message': result['message'],
                'is_active': result.get('is_active')
            },
            status=result['status']
        )


class AdminTogglePremiumView(APIView):
    """Vista para activar/desactivar premium (solo administradores)"""
    permission_classes = [IsAdminUser]
    
    def post(self, request, user_id):
        result = AdminUserService.toggle_premium(user_id)
        
        return Response(
            {
                'message': result['message'],
                'is_premium': result.get('is_premium')
            },
            status=result['status']
        )


# ============================================
# VISTAS DE RECUPERACIÓN DE CONTRASEÑA
# ============================================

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
        
        result = PasswordResetController.generate_reset_token(email)
        
        if not result['success']:
            return Response(
                {'error': result['message']},
                status=result['status']
            )
        
        user = result['user']
        token = result['token']
        uid = result['uid']
        
        # Construir URL del frontend
        frontend_url = settings.CORS_ALLOWED_ORIGINS[0] if settings.CORS_ALLOWED_ORIGINS else 'http://localhost:5173'
        reset_url = f"{frontend_url}/reset-password/{uid}/{token}"
        
        # Enviar email
        email_result = EmailService.send_password_reset_email(user, reset_url)
        
        return Response(
            {'message': email_result['message']},
            status=email_result['status']
        )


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
        
        result = PasswordResetController.reset_password(uid, token, new_password)
        
        return Response(
            {'message': result['message']},
            status=result['status']
        )
