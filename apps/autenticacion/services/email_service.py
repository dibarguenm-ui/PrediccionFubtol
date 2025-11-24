"""
Servicio de Email
Maneja el envío de correos electrónicos
"""
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import status
import traceback


class EmailService:
    """Servicio para enviar correos electrónicos"""
    
    @staticmethod
    def send_password_reset_email(user, reset_url):
        """
        Enviar correo de recuperación de contraseña
        """
        try:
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
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            
            return {
                'success': True,
                'message': 'Se ha enviado un enlace de recuperación a tu correo electrónico',
                'status': status.HTTP_200_OK
            }
        
        except Exception as e:
            # Log del error completo para debugging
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
                return {
                    'success': False,
                    'message': 'Error de autenticación con el servidor de email. Verifica las credenciales en .env',
                    'status': status.HTTP_500_INTERNAL_SERVER_ERROR
                }
            elif 'connection' in error_msg.lower():
                return {
                    'success': False,
                    'message': 'No se pudo conectar al servidor de email. Verifica tu conexión a internet.',
                    'status': status.HTTP_500_INTERNAL_SERVER_ERROR
                }
            else:
                return {
                    'success': False,
                    'message': f'Error al enviar el correo: {error_msg}',
                    'status': status.HTTP_500_INTERNAL_SERVER_ERROR
                }
