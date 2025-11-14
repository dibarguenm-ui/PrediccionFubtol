from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinLengthValidator
from django.utils import timezone

class User(AbstractUser):
    """
    Modelo de usuario personalizado para la plataforma de predicciones
    de la Liga BetPlay.
    """
    email = models.EmailField(unique=True, verbose_name="Correo electrónico")
    team_preference = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Equipo favorito",
        help_text="Equipo preferido de la Liga BetPlay"
    )
    is_premium = models.BooleanField(
        default=False, 
        verbose_name="Usuario Premium",
        help_text="Indica si el usuario tiene acceso a funciones premium"
    )
    avatar = models.ImageField(
        upload_to='avatars/', 
        blank=True, 
        null=True,
        verbose_name="Avatar"
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name="Teléfono"
    )
    date_joined = models.DateTimeField(
        default=timezone.now,
        verbose_name="Fecha de registro"
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Biografía"
    )
    
    # Campos para rastreo de actividad
    last_prediction = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="Última predicción"
    )
    total_predictions = models.IntegerField(
        default=0,
        verbose_name="Total de predicciones realizadas"
    )
    
    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.username} ({self.email})"
    
    def get_full_name(self):
        """Retorna el nombre completo del usuario"""
        return f"{self.first_name} {self.last_name}".strip() or self.username
