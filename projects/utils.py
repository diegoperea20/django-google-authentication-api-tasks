"""
Funciones auxiliares para autenticación
Similar a las funciones auxiliares en Flask
"""
import time
import secrets
import json
from django.conf import settings
from django.core.cache import cache

# Almacenamiento temporal de códigos de autenticación
# NOTA: En producción, usar Redis en lugar de memoria
# Estructura: {code: {'token': token, 'user': user_dict, 'expires_at': timestamp, 'created_at': timestamp}}
auth_codes = {}


def clean_expired_codes():
    """Limpia los códigos de autenticación expirados del almacenamiento en memoria"""
    current_time = time.time()
    expired_codes = [
        code for code, data in auth_codes.items()
        if data['expires_at'] < current_time
    ]
    for code in expired_codes:
        auth_codes.pop(code, None)
    
    if expired_codes:
        print(f"Limpiados {len(expired_codes)} códigos expirados")


def store_auth_code(code, token, user_dict):
    """Almacena un código de autenticación temporal
    
    Args:
        code: Código temporal único
        token: JWT token
        user_dict: Diccionario con datos del usuario
    """
    expires_at = time.time() + 300  # 5 minutos
    
    # OPCIÓN 1: Usando Redis/Cache (recomendado para producción)
    # cache_key = f"auth_code:{code}"
    # code_data = {
    #     'token': token,
    #     'user': user_dict,
    #     'created_at': time.time()
    # }
    # cache.set(cache_key, json.dumps(code_data), timeout=300)  # 5 minutos
    
    # OPCIÓN 2: Usando memoria (actual, solo para desarrollo)
    auth_codes[code] = {
        'token': token,
        'user': user_dict,
        'expires_at': expires_at,
        'created_at': time.time()
    }
    
    # Limpiar códigos expirados periódicamente
    clean_expired_codes()


def retrieve_auth_code(code):
    """Recupera y elimina un código de autenticación
    
    Args:
        code: Código temporal a recuperar
        
    Returns:
        dict: Datos del código o None si no existe/expiró
    """
    # OPCIÓN 1: Usando Redis/Cache (descomenta cuando tengas Redis)
    # cache_key = f"auth_code:{code}"
    # code_data_str = cache.get(cache_key)
    # 
    # if not code_data_str:
    #     return None
    # 
    # try:
    #     code_data = json.loads(code_data_str)
    #     # Eliminar el código inmediatamente (one-time use)
    #     cache.delete(cache_key)
    #     return code_data
    # except json.JSONDecodeError:
    #     print("Código corrupto en cache")
    #     cache.delete(cache_key)
    #     return None
    
    # OPCIÓN 2: Usando memoria (actual, solo para desarrollo)
    if code not in auth_codes:
        return None
    
    code_data = auth_codes[code]
    
    # Verificar expiración
    if code_data['expires_at'] < time.time():
        auth_codes.pop(code, None)
        return None
    
    # Eliminar el código después de recuperarlo (one-time use)
    auth_codes.pop(code, None)
    
    return code_data


def get_active_codes_count():
    """Obtiene el número de códigos activos"""
    # Para versión con memoria
    return len(auth_codes)
    
    # Para versión con Redis/Cache, descomenta:
    # keys = cache.keys("auth_code:*")
    # return len(keys) if keys else 0

