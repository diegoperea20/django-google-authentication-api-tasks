from django.urls import path, re_path
from rest_framework import routers
from .api import ProjectViewSet
from . import views

router = routers.DefaultRouter()
router.register('api/projects', ProjectViewSet, 'project')

urlpatterns = [
    # Rutas de autenticación JWT
    path('api/register', views.register, name='register'),
    path('api/login', views.login, name='login'),
    path('api/protected', views.protected, name='protected'),
    path('api/user/profile', views.get_profile, name='get_profile'),
    
    # Rutas de autenticación Google OAuth
    path('api/login/google', views.google_login, name='google_login'),
    path('authorize/google', views.authorize_google, name='authorize_google'),
    path('api/auth/google/exchange', views.exchange_google_code, name='exchange_google_code'),
    
    # Rutas de tareas (CRUD RESTful - exactamente como Flask)
    path('api/tasks', views.tasks_api, name='tasks_api'),
    path('api/tasks/<int:id>', views.task_detail_api, name='task_detail_api'),
    path('api/tasks/user/<str:user>', views.get_tasks_by_user, name='get_tasks_by_user'),
    path('api/tasks/user/<str:user>/deleteall', views.delete_all_tasks_by_user, name='delete_all_tasks_by_user'),

    # Rutas de filtros especiales (conteo y comparación de títulos)
    path('api/tasks/countsames/<str:user>', views.get_same_count, name='get_same_count'),
    path('api/tasks/countsame/<str:user>', views.get_same_title_email, name='get_same_title_email'),

    # Rutas adicionales
    path('api/health', views.health, name='health'),
    path('api/stats', views.get_stats, name='get_stats'),
    
    # Router de proyectos
] + router.urls + [
    # Catch-all para cualquier otra ruta (devuelve 404 JSON estilo Flask)
    re_path(r'^.*$', views.error_404),
]