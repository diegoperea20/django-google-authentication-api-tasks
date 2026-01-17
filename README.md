# Django Google Authentication API tasks

[Spanish version](#spanish)

Django authentication API that replicates Flask functionality, including JWT authentication and Google OAuth aplications tasks.

same project in others backends:

[Fastapi](https://github.com/diegoperea20/fastapi-google-auth-backend-tasks)

[Flask](https://github.com/diegoperea20/flask-rest-api-with-jwt-google-oauth-tasks)

Frontend

[Nextjs](https://github.com/diegoperea20/nextjs-frontend-jwt-api-backend-integration-tasks)


## Features

- ✅ JWT Authentication (registration, login, protected routes)
- ✅ Google OAuth Authentication
- ✅ Rate limiting
- ✅ Configured CORS
- ✅ Custom User Model
- ✅ Secure handling of temporary OAuth codes

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Create a virtual environment (recommended)**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Or use miniconda

```bash
conda create -n environment_name python=3.10
```

3. **Configure environment variables:**
Create a `.env` file in the project root with the following variables:

```env
SECRET_KEY=your-secret-key-here-change-in-production
JWT_SECRET_KEY=your-jwt-secret-here-change-in-production
DATABASE_URL=sqlite:///app.db
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
CORS_ORIGINS=http://localhost:3000
```

### Configure Google OAuth 2.0

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable Google+ API
4. Go to "Credentials" > "Create credentials" > "OAuth 2.0 Client ID"
5. Configure:
   - Application type: Web application
   - Authorized redirect URIs: `http://localhost:8000/authorize/google/`
6. Copy the Client ID and Client Secret to your `.env` file

Create Google Console Project and enable Google+ API

<p align="center">
  <img src="README-images/googleConsole.png" alt="Step3">
</p>

<p align="center">
  <img src="README-images/enableGoogleplus.png" alt="Step4">
</p>

3. **Run migrations:**
```bash
python manage.py makemigrations
python manage.py migrate
```

4. **Create superuser (optional):**
```bash
python manage.py createsuperuser
```

5. **Run the server:**
```bash
python manage.py runserver
```

## Endpoints

### JWT Authentication

- `POST /api/register` - New user registration
- `POST /api/login` - User login
- `GET /api/protected` - Protected route (requires JWT)
- `GET /api/user/profile` - User profile (requires JWT)

### Google OAuth Authentication

- `GET /api/login/google` - Starts the OAuth process with Google
- `GET /authorize/google/` - Google OAuth callback
- `POST /api/auth/google/exchange` - Exchanges temporary code for JWT

### Others

- `GET /api/health` - Health check
- `GET /api/stats` - System statistics (requires JWT)

## Usage

### User registration

```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Login

```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Protected route

```bash
curl -X GET http://localhost:8000/api/protected \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Google OAuth

1. Navigate to `http://localhost:8000/api/login/google`
2. You will be redirected to Google for authentication
3. After authenticating, you will be redirected to the frontend with a temporary code
4. The frontend must exchange the code for a JWT using `/api/auth/google/exchange`

## Google OAuth Configuration

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable Google+ API
4. Create OAuth 2.0 credentials
5. Add authorized redirect URIs:
   - `http://localhost:8000/authorize/google/` (development)
   - Your production URL (production)
6. Copy the Client ID and Client Secret to your `.env` file

## Project Structure

```
django-google/
├── djgoogle/          # Django project configuration
│   ├── settings.py    # Settings (JWT, CORS, OAuth)
│   └── urls.py        # Primary URLs
├── projects/          # Main App
│   ├── models.py      # Custom User model
│   ├── views.py       # Authentication views
│   ├── utils.py       # Helper functions
│   └── urls.py        # App URLs
├── requirements.txt   # Dependencies
└── .env            # Environment variables (not versioned)
```

## Security Notes

- ⚠️ In production, change `SECRET_KEY` and `JWT_SECRET_KEY`
- ⚠️ Set `DEBUG=False` in production
- ⚠️ Use HTTPS in production
- ⚠️ Consider using Redis to store temporary authentication codes instead of memory
- ⚠️ Configure appropriate rate limiting for production

## Differences with Flask

This project replicates the Flask functionality but using Django best practices:

- Uses `djangorestframework` for REST APIs
- Uses `djangorestframework-simplejwt` for JWT
- Uses `django-cors-headers` for CORS
- Uses `django-ratelimit` for rate limiting
- Custom User model extending `AbstractBaseUser`


### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Diego Ivan Perea Montealegre**

- GitHub: [@diegoperea20](https://github.com/diegoperea20)

---

Created by [Diego Ivan Perea Montealegre](https://github.com/diegoperea20)

# Spanish


# Django Google Authentication API tareas

Mismo proyecto en otros backends:

[Fastapi](https://github.com/diegoperea20/fastapi-google-auth-backend-tasks)

[Flask](https://github.com/diegoperea20/flask-rest-api-with-jwt-google-oauth-tasks)

Frontend

[Nextjs](https://github.com/diegoperea20/nextjs-frontend-jwt-api-backend-integration-tasks)

API de autenticación con Django que replica la funcionalidad de Flask, incluyendo autenticación JWT y Google OAuth aplicacion de tareas.

## Características

- ✅ Autenticación JWT (registro, login, rutas protegidas)
- ✅ Autenticación con Google OAuth
- ✅ Rate limiting
- ✅ CORS configurado
- ✅ Modelo de usuario personalizado
- ✅ Manejo seguro de códigos temporales para OAuth

## Instalación

1. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

2. **Create a virtual environment (recommended)**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Or use miniconda

```bash
conda create -n environment_name python=3.10
```

3. **Configurar variables de entorno:**
Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
SECRET_KEY=your-secret-key-here-change-in-production
JWT_SECRET_KEY=your-jwt-secret-here-change-in-production
DATABASE_URL=sqlite:///app.db
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
CORS_ORIGINS=http://localhost:3000
```

### Configure Google OAuth 2.0

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable Google+ API
4. Go to "Credentials" > "Create credentials" > "OAuth 2.0 Client ID"
5. Configure:
   - Application type: Web application
   - Authorized redirect URIs: `http://localhost:8000/authorize/google`
6. Copy the Client ID and Client Secret to your `.env` file

Create Google Console Project and enable Google+ API

<p align="center">
  <img src="README-images/googleConsole.png" alt="Step3">
</p>

<p align="center">
  <img src="README-images/enableGoogleplus.png" alt="Step4">
</p>

3. **Ejecutar migraciones:**
```bash
python manage.py makemigrations
python manage.py migrate
```

4. **Crear superusuario (opcional):**
```bash
python manage.py createsuperuser
```

5. **Ejecutar el servidor:**
```bash
python manage.py runserver
```

## Endpoints

### Autenticación JWT

- `POST /api/register` - Registro de nuevo usuario
- `POST /api/login` - Login de usuario
- `GET /api/protected` - Ruta protegida (requiere JWT)
- `GET /api/user/profile` - Perfil del usuario (requiere JWT)

### Autenticación Google OAuth

- `GET /api/login/google` - Inicia el proceso de OAuth con Google
- `GET /authorize/google/` - Callback de Google OAuth
- `POST /api/auth/google/exchange` - Intercambia código temporal por JWT

### Otros

- `GET /api/health` - Health check
- `GET /api/stats` - Estadísticas del sistema (requiere JWT)

## Uso

### Registro de usuario

```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Login

```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Ruta protegida

```bash
curl -X GET http://localhost:8000/api/protected \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Google OAuth

1. Navega a `http://localhost:8000/api/login/google`
2. Serás redirigido a Google para autenticación
3. Después de autenticarte, serás redirigido al frontend con un código temporal
4. El frontend debe intercambiar el código por un JWT usando `/api/auth/google/exchange`

## Configuración de Google OAuth

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto o selecciona uno existente
3. Habilita la API de Google+
4. Crea credenciales OAuth 2.0
5. Agrega las URLs de redirección autorizadas:
   - `http://localhost:8000/authorize/google/` (desarrollo)
   - Tu URL de producción (producción)
6. Copia el Client ID y Client Secret a tu archivo `.env`

## Estructura del Proyecto

```
django-google/
├── djgoogle/          # Configuración del proyecto Django
│   ├── settings.py    # Configuración (JWT, CORS, OAuth)
│   └── urls.py        # URLs principales
├── projects/          # App principal
│   ├── models.py      # Modelo User personalizado
│   ├── views.py       # Vistas de autenticación
│   ├── utils.py       # Funciones auxiliares
│   └── urls.py        # URLs de la app
├── requirements.txt   # Dependencias
└── .env            # Variables de entorno (no versionado)
```

## Notas de Seguridad

- ⚠️ En producción, cambia `SECRET_KEY` y `JWT_SECRET_KEY`
- ⚠️ Configura `DEBUG=False` en producción
- ⚠️ Usa HTTPS en producción
- ⚠️ Considera usar Redis para almacenar códigos de autenticación temporales en lugar de memoria
- ⚠️ Configura rate limiting apropiado para producción

## Diferencias con Flask

Este proyecto replica la funcionalidad de Flask pero con las mejores prácticas de Django:

- Usa `djangorestframework` para APIs REST
- Usa `djangorestframework-simplejwt` para JWT
- Usa `django-cors-headers` para CORS
- Usa `django-ratelimit` para rate limiting
- Modelo User personalizado que extiende `AbstractBaseUser`


### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Diego Ivan Perea Montealegre**

- GitHub: [@diegoperea20](https://github.com/diegoperea20)

---

Created by [Diego Ivan Perea Montealegre](https://github.com/diegoperea20)

