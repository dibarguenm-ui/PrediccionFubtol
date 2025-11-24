from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    UserProfileView,
    UserUpdateView,
    ChangePasswordView,
    UserListView,
    AdminUserStatsView,
    AdminUserListView,
    AdminUserDetailView,
    AdminUserUpdateView,
    AdminUserDeleteView,
    AdminToggleUserStatusView,
    AdminTogglePremiumView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
)

urlpatterns = [
    # Autenticación
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # Perfil de usuario
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('me/update/', UserUpdateView.as_view(), name='user-update'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    
    # Recuperación de contraseña
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    
    # Listar usuarios
    path('users/', UserListView.as_view(), name='user-list'),
    
    # Admin - Estadísticas
    path('admin/stats/', AdminUserStatsView.as_view(), name='admin-stats'),
    
    # Admin - Gestión de usuarios
    path('admin/users/', AdminUserListView.as_view(), name='admin-user-list'),
    path('admin/users/<int:user_id>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('admin/users/<int:user_id>/update/', AdminUserUpdateView.as_view(), name='admin-user-update'),
    path('admin/users/<int:user_id>/delete/', AdminUserDeleteView.as_view(), name='admin-user-delete'),
    path('admin/users/<int:user_id>/toggle-status/', AdminToggleUserStatusView.as_view(), name='admin-toggle-status'),
    path('admin/users/<int:user_id>/toggle-premium/', AdminTogglePremiumView.as_view(), name='admin-toggle-premium'),
]
