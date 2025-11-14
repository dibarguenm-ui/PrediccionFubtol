# ⚽ Predicción BetPlay - Plataforma IA para Liga Colombiana

Plataforma web inteligente que utiliza inteligencia artificial generativa y análisis de datos históricos para predecir resultados de partidos de la Liga BetPlay colombiana, proporcionando estadísticas detalladas y probabilidades de diferentes escenarios de juego.

## 🚀 Características Implementadas

### Módulo de Autenticación (✅ Completado)
- ✅ Registro de usuarios con validación completa
- ✅ Login con JWT (JSON Web Tokens)
- ✅ Logout con blacklist de tokens
- ✅ Refresh tokens automático
- ✅ Perfil de usuario personalizado
- ✅ Cambio de contraseña
- ✅ Protección de rutas privadas
- ✅ Variables de entorno seguras

### Próximas Funcionalidades (🚧 En Desarrollo)
- 🚧 Integración con IA (Gemini) para predicciones
- 🚧 Análisis de datos históricos de equipos
- 🚧 Sistema de predicciones por partido
- 🚧 Dashboard de estadísticas
- 🚧 Historial de predicciones y precisión

---

## 📁 Estructura del Proyecto

```
prediccion_project/
├── backend/                    # Django REST API
│   ├── prediccion_project/    # Configuración principal
│   │   ├── settings.py        # Configuración con JWT
│   │   └── urls.py
│   ├── users/                 # App de usuarios
│   │   ├── models.py         # Modelo User extendido
│   │   ├── serializers.py    # Serializers JWT
│   │   ├── views.py          # Vistas de autenticación
│   │   ├── urls.py           # Rutas de API
│   │   ├── tests.py          # Tests unitarios
│   │   └── admin.py
│   ├── requirements.txt       # Dependencias Python
│   ├── .env                   # Variables de entorno
│   └── Dockerfile
├── frontend/                  # React + Vite
│   ├── src/
│   │   ├── components/       # Componentes reutilizables
│   │   │   ├── PrivateRoute.jsx
│   │   │   ├── FormInput.jsx
│   │   │   ├── Button.jsx
│   │   │   └── Alert.jsx
│   │   ├── pages/            # Páginas principales
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   └── Dashboard.jsx
│   │   ├── context/          # Context API
│   │   │   └── AuthContext.jsx
│   │   ├── services/         # Servicios API
│   │   │   └── authService.js
│   │   ├── styles/           # Estilos CSS
│   │   │   ├── global.css
│   │   │   ├── auth.css
│   │   │   └── dashboard.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
├── docker-compose.yml         # Orquestación de contenedores
├── .gitignore
└── README.md

```

---

## 🛠️ Instalación y Configuración

### Opción 1: Instalación Manual

#### 1️⃣ Backend (Django)

```bash
# Crear entorno virtual
cd backend
python -m venv env

# Activar entorno virtual
# Windows:
env\Scripts\activate
# Linux/Mac:
source env/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
# Copiar .env.example a .env y configurar
copy .env.example .env

# Crear base de datos PostgreSQL
# Nombre: prediccion_db
# Usuario: postgres
# Editar contraseña en .env

# Ejecutar migraciones
python manage.py makemigrations
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver
```

**API Backend:** http://127.0.0.1:8000

#### 2️⃣ Frontend (React)

```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
npm run dev
```

**Frontend:** http://localhost:5173

---

### Opción 2: Docker (Recomendado)

```bash
# Levantar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down
```

---

## 🔐 Endpoints de API

### Autenticación

| Método | Endpoint | Descripción | Autenticación |
|--------|----------|-------------|---------------|
| POST | `/api/users/register/` | Registro de usuario | No |
| POST | `/api/users/login/` | Login | No |
| POST | `/api/users/logout/` | Logout | Sí |
| POST | `/api/users/token/refresh/` | Refrescar token | No |
| GET | `/api/users/profile/` | Obtener perfil | Sí |
| PUT | `/api/users/profile/update/` | Actualizar perfil | Sí |
| POST | `/api/users/change-password/` | Cambiar contraseña | Sí |
| GET | `/api/users/list/` | Listar usuarios | Sí (admin) |

### Ejemplo de Registro

```json
POST /api/users/register/
{
  "username": "juanperez",
  "email": "juan@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!",
  "first_name": "Juan",
  "last_name": "Pérez",
  "team_preference": "Atlético Nacional",
  "phone": "+57 300 123 4567"
}
```

### Ejemplo de Login

```json
POST /api/users/login/
{
  "username": "juanperez",
  "password": "SecurePass123!"
}
```

**Respuesta:**
```json
{
  "message": "Login exitoso",
  "user": {
    "id": 1,
    "username": "juanperez",
    "email": "juan@example.com",
    "team_preference": "Atlético Nacional",
    "is_premium": false
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Ejecutar todos los tests
python manage.py test

# Ejecutar tests específicos
python manage.py test users.tests.RegisterViewTest

# Con pytest (más detalles)
pytest

# Con cobertura
pytest --cov=users --cov-report=html
```

### Frontend Tests

```bash
cd frontend

# Lint
npm run lint
```

---

## 🔧 Tecnologías Utilizadas

### Backend
- **Django 4.2+** - Framework web
- **Django REST Framework** - API REST
- **PostgreSQL** - Base de datos
- **Simple JWT** - Autenticación JWT
- **python-decouple** - Variables de entorno
- **Pillow** - Manejo de imágenes

### Frontend
- **React 18** - Librería UI
- **React Router Dom** - Navegación
- **Axios** - Cliente HTTP
- **Vite** - Build tool
- **CSS3** - Estilos

### DevOps
- **Docker** - Contenedores
- **Docker Compose** - Orquestación
- **PostgreSQL** - Base de datos

---

## 📝 Variables de Entorno

### Backend (.env)

```env
SECRET_KEY=tu-clave-secreta-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=prediccion_db
DB_USER=postgres
DB_PASSWORD=tu-password-aqui
DB_HOST=localhost
DB_PORT=5432

CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440
```

---

## 🎯 Próximos Pasos

1. **Integración con Gemini (Google AI)**
   - Análisis de estadísticas
   - Generación de predicciones
   - Insights contextuales

2. **Módulo de Predicciones**
   - Scraping de datos Liga BetPlay
   - Análisis histórico de equipos
   - Cálculo de probabilidades

3. **Dashboard Avanzado**
   - Gráficos de estadísticas
   - Comparativas de equipos
   - Historial de predicciones

4. **Sistema Premium**
   - Suscripciones
   - Funciones exclusivas
   - Notificaciones

---

## 👨‍💻 Desarrollo

```bash
# Instalar dependencias de desarrollo
pip install pytest pytest-django black flake8

# Formatear código
black .

# Linting
flake8

# Crear migración
python manage.py makemigrations

# Ver SQL de migración
python manage.py sqlmigrate users 0001
```

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.

---

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📧 Contacto

Para consultas o sugerencias, contacta al equipo de desarrollo.

---

**Estado del Proyecto:** 🟢 Activo - Módulo de autenticación completado ✅
