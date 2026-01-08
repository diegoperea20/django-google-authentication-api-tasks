"""
Vistas de autenticación para la API
Replica la funcionalidad de Flask en Django
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.contrib.auth import get_user_model
from django.shortcuts import redirect
from django.urls import reverse
from django.conf import settings
from django.db import IntegrityError
from django.utils import timezone
from django_ratelimit.decorators import ratelimit
import secrets
import logging

from .utils import store_auth_code, retrieve_auth_code, get_active_codes_count
from authlib.integrations.django_client import OAuth
from .models import Task
from .serializer import TaskSerializer
from django.db.models import Count

logger = logging.getLogger(__name__)

User = get_user_model()

# Configurar OAuth de Google
# Inicializar OAuth - se configura en settings.py o aquí
def get_google_oauth():
    """Obtiene el cliente OAuth de Google"""
    oauth = OAuth()
    return oauth.register(
        name='google',
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        server_metadata_url=settings.GOOGLE_DISCOVERY_URL,
        client_kwargs={'scope': 'openid profile email'}
    )

google = get_google_oauth()


# ==================== RUTAS DE AUTENTICACIÓN JWT ====================

@api_view(['POST'])
@permission_classes([AllowAny])
@ratelimit(key='ip', rate='5/m')
def register(request):
    """Registra un nuevo usuario en la base de datos"""
    try:
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')
        
        if not username or not password:
            return Response({'error': 'Username y password son requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        
        if len(username) < 3:
            return Response({'error': 'El username debe tener al menos 3 caracteres'}, status=status.HTTP_400_BAD_REQUEST)
        
        if len(password) < 6:
            return Response({'error': 'La contraseña debe tener al menos 6 caracteres'}, status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(username=username).exists():
            return Response({'error': 'El username ya existe'}, status=status.HTTP_409_CONFLICT)
        
        new_user = User.objects.create_user(username=username, password=password)
        new_user.update_last_login()
        
        access_token = AccessToken.for_user(new_user)
        logger.info(f"Usuario registrado exitosamente: {username}")
        
        return Response({
            'message': 'Usuario registrado exitosamente',
            'access_token': str(access_token),
            'user': new_user.to_dict()
        }, status=status.HTTP_201_CREATED)
    except IntegrityError:
        return Response({'error': 'El username ya existe'}, status=status.HTTP_409_CONFLICT)
    except Exception as e:
        logger.error(f'Error en registro: {str(e)}')
        return Response({'error': 'Error al registrar usuario'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
@ratelimit(key='ip', rate='10/m')
def login(request):
    """Autentica un usuario y retorna un token JWT"""
    try:
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')
        
        if not username or not password:
            return Response({'error': 'Username y password son requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'Username o password inválidos'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if user.check_password(password):
            user.update_last_login()
            access_token = AccessToken.for_user(user)
            logger.info(f"Login exitoso: {username}")
            return Response({
                'message': 'Login exitoso',
                'access_token': str(access_token),
                'user': user.to_dict()
            }, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Username o password inválidos'}, status=status.HTTP_401_UNAUTHORIZED)
    except Exception as e:
        logger.error(f'Error en login: {str(e)}')
        return Response({'error': 'Error al iniciar sesión'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def protected(request):
    """Ruta protegida"""
    return Response({
        'message': 'Acceso autorizado',
        'user': request.user.to_dict()
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """Obtiene el perfil del usuario autenticado"""
    return Response({'user': request.user.to_dict()}, status=status.HTTP_200_OK)


# ==================== RUTAS DE AUTENTICACIÓN GOOGLE OAUTH ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def google_login(request):
    """Inicia el proceso de autenticación con Google OAuth"""
    try:
        state = secrets.token_urlsafe(32)
        request.session['oauth_state'] = state
        request.session['oauth_state_time'] = timezone.now().timestamp()
        
        redirect_uri = request.build_absolute_uri(reverse('authorize_google'))
        logger.info(f"Iniciando OAuth con Google")
        return google.authorize_redirect(request, redirect_uri, state=state)
    except Exception as e:
        logger.error(f"Error en Google login: {str(e)}")
        return Response({'error': 'Error al iniciar sesión con Google'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def authorize_google(request):
    """Callback de Google OAuth"""
    try:
        frontend_url = settings.CORS_ALLOWED_ORIGINS[0] if settings.CORS_ALLOWED_ORIGINS else 'http://localhost:3000'
        state = request.GET.get('state')
        session_state = request.session.get('oauth_state')
        state_time = request.session.get('oauth_state_time', 0)
        
        if not state or not session_state or state != session_state:
            return redirect(f'{frontend_url}/auth/google/callback?error=invalid_state')
        
        if timezone.now().timestamp() - state_time > 600:
            return redirect(f'{frontend_url}/auth/google/callback?error=invalid_state')
        
        request.session.pop('oauth_state', None)
        request.session.pop('oauth_state_time', None)
        
        token = google.authorize_access_token(request)
        user_info = token.get('userinfo')
        if not user_info:
            userinfo_endpoint = google.server_metadata.get('userinfo_endpoint')
            if userinfo_endpoint:
                resp = google.get(userinfo_endpoint, token=token)
                user_info = resp.json()
        
        username = user_info.get('email')
        if not username:
            return redirect(f'{frontend_url}/auth/google/callback?error=no_email')
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            user = User.objects.create_user(username=username, password=None)
        
        user.update_last_login()
        access_token = AccessToken.for_user(user)
        auth_code = secrets.token_urlsafe(24)
        store_auth_code(auth_code, str(access_token), user.to_dict())
        
        return redirect(f'{frontend_url}/auth/google/callback?code={auth_code}')
    except Exception as e:
        logger.error(f'Error en autorización de Google: {str(e)}')
        frontend_url = settings.CORS_ALLOWED_ORIGINS[0] if settings.CORS_ALLOWED_ORIGINS else 'http://localhost:3000'
        return redirect(f'{frontend_url}/auth/google/callback?error=auth_failed')


@api_view(['POST'])
@permission_classes([AllowAny])
def exchange_google_code(request):
    """Intercambia un código temporal por un token JWT"""
    code = request.data.get('code', '').strip()
    if not code:
        return Response({'error': 'Código requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    code_data = retrieve_auth_code(code)
    if not code_data:
        return Response({'error': 'Código inválido o expirado'}, status=status.HTTP_401_UNAUTHORIZED)
    
    return Response({
        'message': 'Autenticación con Google exitosa',
        'access_token': code_data.get('token'),
        'user': code_data.get('user')
    }, status=status.HTTP_200_OK)


# ==================== RUTAS CRUD DE TASKS (RESTful) ====================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@ratelimit(key='ip', rate='20/m', method=['POST'])
def tasks_api(request):
    """Handler para /api/tasks"""
    if request.method == 'GET':
        tasks = Task.objects.all()
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        current_username = request.user.username
        user = request.data.get('user', '').strip()
        title = request.data.get('title', '').strip()
        description = request.data.get('description', '').strip()
        
        if not user or not title:
            return Response({'error': 'User y title son requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        
        if user != current_username:
            return Response({'error': 'No autorizado para crear tareas de otro usuario'}, status=status.HTTP_403_FORBIDDEN)
        
        task = Task.objects.create(user=user, title=title, description=description)
        serializer = TaskSerializer(task)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@ratelimit(key='ip', rate='20/m', method=['PUT', 'DELETE'])
def task_detail_api(request, id):
    """Handler para /api/tasks/<id>"""
    try:
        task = Task.objects.get(id=id)
    except Task.DoesNotExist:
        return Response({'error': 'Tarea no encontrada'}, status=status.HTTP_404_NOT_FOUND)
    
    if task.user != request.user.username:
        return Response({'error': 'No autorizado'}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        serializer = TaskSerializer(task)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        task.user = request.data.get('user', task.user)
        task.title = request.data.get('title', task.title)
        if 'description' in request.data:
            task.description = request.data.get('description')
        task.save()
        return Response(TaskSerializer(task).data)
    
    elif request.method == 'DELETE':
        task_data = TaskSerializer(task).data
        task.delete()
        return Response(task_data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_tasks_by_user(request, user):
    """Obtiene todas las tareas de un usuario específico"""
    if user != request.user.username:
        return Response({'error': 'No autorizado'}, status=status.HTTP_403_FORBIDDEN)
    
    tasks = Task.objects.filter(user=user)
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
@ratelimit(key='ip', rate='5/m')
def delete_all_tasks_by_user(request, user):
    """Elimina todas las tareas de un usuario"""
    if user != request.user.username:
        return Response({'error': 'No autorizado'}, status=status.HTTP_403_FORBIDDEN)
    
    deleted_count, _ = Task.objects.filter(user=user).delete()
    return Response({'message': f'Se eliminaron {deleted_count} tareas', 'user': user})


# ==================== RUTAS DE FILTROS ESPECIALES ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_same_count(request, user):
    """Obtiene el conteo de usuarios que tienen los mismos títulos que el usuario especificado"""
    try:
        current_username = request.user.username
        
        # Verificar autorización
        if user != current_username:
            return Response({'error': 'No autorizado'}, status=status.HTTP_403_FORBIDDEN)
        
        # Obtener títulos únicos del usuario
        user_titles = Task.objects.filter(user=user).values_list('title', flat=True).distinct()
        
        if not user_titles:
            return Response({
                'message': 'No tienes tareas creadas.',
                'results': []
            }, status=status.HTTP_200_OK)
        
        # Contar cuántos usuarios distintos tienen cada título del usuario
        query = Task.objects.filter(
            title__in=user_titles
        ).exclude(
            user=user
        ).values('title').annotate(
            count=Count('user', distinct=True)
        ).order_by('title')
        
        if not query:
            return Response({
                'message': 'Ningún título coincide con otros usuarios.',
                'results': []
            }, status=status.HTTP_200_OK)
        
        # Formatear resultados para que coincidan con Flask: {'Number of titles': count, 'title': title}
        result = [{'Number of titles': item['count'], 'title': item['title']} for item in query]
        
        return Response({'results': result}, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f'Error al obtener conteo de títulos: {str(e)}')
        return Response({'error': 'Error al obtener conteo de títulos'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_same_title_email(request, user):
    """Obtiene los emails de usuarios que tienen los mismos títulos que el usuario especificado"""
    try:
        current_username = request.user.username
        
        # Verificar autorización
        if user != current_username:
            return Response({'error': 'No autorizado'}, status=status.HTTP_403_FORBIDDEN)
        
        # Obtener títulos del usuario
        user_titles = Task.objects.filter(user=user).values_list('title', flat=True).distinct()
        
        # Obtener tareas de otros usuarios que tienen los mismos títulos
        tasks_with_same_titles = Task.objects.filter(
            title__in=user_titles
        ).exclude(
            user=user
        ).values('title', 'user')
        
        if not tasks_with_same_titles:
            return Response({
                'message': 'Ningún título coincide con otros usuarios.',
                'results': []
            }, status=status.HTTP_200_OK)
        
        # Agrupar por título y recopilar emails
        title_to_emails = {}
        for item in tasks_with_same_titles:
            title = item['title']
            email = item['user']
            if title not in title_to_emails:
                title_to_emails[title] = set()
            title_to_emails[title].add(email)
        
        results = [{'title': title, 'emails': list(emails)} for title, emails in title_to_emails.items()]
        
        return Response({'results': results}, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f'Error al obtener emails de títulos: {str(e)}')
        return Response({'error': 'Error al obtener emails de títulos'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ==================== RUTAS ADICIONALES ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def health(request):
    """Endpoint de salud"""
    return Response({
        'status': 'ok',
        'message': 'API Django funcionando correctamente',
        'timestamp': timezone.now().isoformat()
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_stats(request):
    """Obtiene estadísticas básicas"""
    return Response({
        'total_users': User.objects.count(),
        'active_auth_codes': get_active_codes_count(),
        'timestamp': timezone.now().isoformat()
    })
# ==================== MANEJO DE ERRORES GENERALES ====================

from django.http import JsonResponse

def error_404(request, exception=None):
    """Maneja errores 404 (Ruta no encontrada)"""
    return JsonResponse({'error': 'Ruta no encontrada'}, status=404)

def error_500(request, *args, **kwargs):
    """Maneja errores 500 (Error interno del servidor)"""
    return JsonResponse({'error': 'Error interno del servidor'}, status=500)

def error_405(request, exception=None):
    """Maneja errores 405 (Método no permitido)"""
    return JsonResponse({'error': 'Método no permitido'}, status=405)

def error_429(request, exception=None):
    """Maneja errores 429 (Rate limiting)"""
    return JsonResponse({
        'error': 'Demasiadas peticiones',
        'message': 'Has excedido el límite de peticiones. Por favor intenta más tarde.'
    }, status=429)
