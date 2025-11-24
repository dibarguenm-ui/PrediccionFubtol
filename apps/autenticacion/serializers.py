from rest_framework import serializers
from .models import User
from django.contrib.auth.password_validation import validate_password


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer para registro de nuevos usuarios"""
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True, 
        required=True,
        style={'input_type': 'password'},
        label="Confirmar contraseña"
    )

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'password', 'password2', 
            'first_name', 'last_name', 'team_preference', 'phone'
        )
        extra_kwargs = {
            'first_name': {'required': False},
            'last_name': {'required': False},
            'phone': {'required': False},
        }

    def validate_username(self, value):
        """Validar que el username tenga al menos 3 caracteres"""
        if len(value) < 3:
            raise serializers.ValidationError("El nombre de usuario debe tener al menos 3 caracteres.")
        return value

    def validate_email(self, value):
        """Validar que el email sea único"""
        if User.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError("Este correo electrónico ya está registrado.")
        return value.lower()

    def validate(self, attrs):
        """Validar que las contraseñas coincidan"""
        if attrs.get('password') != attrs.get('password2'):
            raise serializers.ValidationError({
                'password': 'Las contraseñas no coinciden.'
            })
        return attrs

    def create(self, validated_data):
        """Crear nuevo usuario"""
        validated_data.pop('password2', None)
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer para login de usuarios"""
    username = serializers.CharField(required=True)
    password = serializers.CharField(
        required=True, 
        write_only=True,
        style={'input_type': 'password'}
    )


class UserSerializer(serializers.ModelSerializer):
    """Serializer para información del usuario"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 
            'full_name', 'team_preference', 'is_premium', 'avatar', 
            'phone', 'bio', 'date_joined', 'total_predictions', 'last_prediction'
        )
        read_only_fields = (
            'id', 'date_joined', 'is_premium', 'total_predictions', 'last_prediction'
        )


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer para actualizar perfil de usuario"""
    
    class Meta:
        model = User
        fields = (
            'first_name', 'last_name', 'team_preference', 
            'phone', 'bio', 'avatar'
        )


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer para cambio de contraseña"""
    old_password = serializers.CharField(
        required=True, 
        write_only=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True, 
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True, 
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        if attrs.get('new_password') != attrs.get('new_password2'):
            raise serializers.ValidationError({
                'new_password': 'Las contraseñas nuevas no coinciden.'
            })
        return attrs


class AdminUserSerializer(serializers.ModelSerializer):
    """Serializer para administración de usuarios (solo admin)"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 
            'full_name', 'team_preference', 'is_premium', 'is_active',
            'is_staff', 'is_superuser', 'avatar', 'phone', 'bio', 
            'date_joined', 'last_login', 'total_predictions', 'last_prediction'
        )
        read_only_fields = ('id', 'date_joined', 'last_login')


class UserStatsSerializer(serializers.Serializer):
    """Serializer para estadísticas de usuarios"""
    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    premium_users = serializers.IntegerField()
    staff_users = serializers.IntegerField()
    new_users_today = serializers.IntegerField()
    new_users_week = serializers.IntegerField()
    new_users_month = serializers.IntegerField()
