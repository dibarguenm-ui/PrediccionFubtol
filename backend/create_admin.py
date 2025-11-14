import os
import sys
import django

# Configurar Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'prediccion_project.settings')

# Forzar la contraseña correcta antes de setup
os.environ['DB_PASSWORD'] = 'Libros@2025!Bd#'

django.setup()

from users.models import User

# Crear superusuario
username = 'admin'
email = 'admin@prediccion.com'
password = 'admin123'

try:
    if User.objects.filter(username=username).exists():
        print(f"⚠️  El usuario '{username}' ya existe")
        user = User.objects.get(username=username)
        if not user.is_staff:
            user.is_staff = True
            user.is_superuser = True
            user.save()
            print(f"✅ Usuario '{username}' actualizado a administrador")
    else:
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        print(f"✅ Superusuario creado exitosamente")
        print(f"   Usuario: {username}")
        print(f"   Email: {email}")
        print(f"   Contraseña: {password}")
        print(f"\n🔐 Por favor, cambia la contraseña después del primer login")
        
except Exception as e:
    print(f"❌ Error al crear superusuario: {e}")
