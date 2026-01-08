from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
import secrets


class UserManager(BaseUserManager):
    """Manager personalizado para el modelo User"""
    
    def create_user(self, username, password=None, **extra_fields):
        """Crea y guarda un usuario con username y password"""
        if not username:
            raise ValueError('El username es requerido')
        
        user = self.model(username=username, **extra_fields)
        if password:
            user.set_password(password)
        else:
            # Para usuarios OAuth sin contraseña, establecer un password hash especial
            user.set_password(None)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, password=None, **extra_fields):
        """Crea un superusuario"""
        if not password:
            raise ValueError('Los superusuarios deben tener una contraseña')
        user = self.create_user(username, password, **extra_fields)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    """Modelo de Usuario personalizado
    
    Similar al modelo de Flask, con campos username, password (hash),
    created_at y last_login
    """
    username = models.CharField(max_length=150, unique=True, null=False, blank=False)
    created_at = models.DateTimeField(default=timezone.now)
    # last_login y password vienen de AbstractBaseUser
    
    # Campos requeridos para Django admin
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'users'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
    
    def set_password(self, raw_password):
        """Establece el hash de la contraseña (sobrescribe el método de AbstractBaseUser)"""
        if raw_password:
            super().set_password(raw_password)
        else:
            # Para usuarios OAuth sin contraseña, usar un hash especial
            # que nunca coincidirá con ninguna contraseña
            self.password = make_password(secrets.token_urlsafe(32))
    
    def check_password(self, raw_password):
        """Verifica la contraseña contra el hash almacenado"""
        # Si no hay password (usuario OAuth), siempre retornar False
        if not self.password:
            return False
        return super().check_password(raw_password)
    
    def update_last_login(self):
        """Actualiza el timestamp del último login"""
        self.last_login = timezone.now()
        self.save(update_fields=['last_login'])
    
    def to_dict(self):
        """Convierte el usuario a diccionario para JSON"""
        return {
            'id': self.id,
            'username': self.username,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
        }
    
    def __str__(self):
        return self.username
    
    def has_perm(self, perm, obj=None):
        """Requerido para Django admin"""
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        """Requerido para Django admin"""
        return self.is_superuser


# Modelo original de Project (mantener si se necesita)
class Project(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    
    class Meta:
        db_table = 'projects'


class Task(models.Model):
    """Modelo de Tarea
    
    Replica el modelo Task de Flask
    """
    user = models.CharField(max_length=200)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'tasks'
        verbose_name = 'Tarea'
        verbose_name_plural = 'Tareas'

    def to_dict(self):
        """Convierte la tarea a diccionario para JSON"""
        return {
            'id': self.id,
            'user': self.user,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __str__(self):
        return f"{self.title} ({self.user})"
