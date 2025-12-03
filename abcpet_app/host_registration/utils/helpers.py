"""
Helper Functions Module
======================

Funciones auxiliares para el sistema de registro de hosts.
"""

import re
from typing import List, Dict, Optional, Tuple


def get_available_comunas() -> List[str]:
    """
    Retorna la lista de comunas disponibles para ABCPet Host
    """
    return [
        'Lo Barnechea', 
        'Vitacura', 
        'Las Condes', 
        'La Reina', 
        'Peñalolén', 
        'Ñuñoa', 
        'Providencia'
    ]


def map_comuna_to_host(comuna_profile: str) -> Optional[str]:
    """
    Mapea la comuna del perfil de usuario a la comuna del host
    
    Args:
        comuna_profile: Comuna del perfil de usuario
        
    Returns:
        Comuna mapeada para el host o None si no es válida
    """
    mapeo_comunas = {
        'Lo Barnechea': 'lo_barnechea',
        'Vitacura': 'vitacura', 
        'Las Condes': 'las_condes',
        'La Reina': 'la_reina',
        'Peñalolén': 'penalolen',
        'Ñuñoa': 'nunoa',
        'Providencia': 'providencia'
    }
    
    return mapeo_comunas.get(comuna_profile)


def format_price(price: int) -> str:
    """
    Formatea el precio con separadores de miles
    
    Args:
        price: Precio en pesos chilenos
        
    Returns:
        Precio formateado como string
    """
    return f"${price:,}".replace(',', '.')


def validate_phone_number(phone: str) -> bool:
    """
    Valida formato de número telefónico chileno
    
    Args:
        phone: Número de teléfono
        
    Returns:
        True si el formato es válido
    """
    # Remover espacios y caracteres especiales
    clean_phone = re.sub(r'[^\d+]', '', phone)
    
    # Patrones válidos para Chile
    patterns = [
        r'^\+569\d{8}$',  # +569XXXXXXXX (celular)
        r'^9\d{8}$',      # 9XXXXXXXX (celular)
        r'^\d{8}$',       # XXXXXXXX (fijo Santiago)
        r'^\d{9}$'        # XXXXXXXXX (fijo con código de área)
    ]
    
    return any(re.match(pattern, clean_phone) for pattern in patterns)


def validate_email(email: str) -> bool:
    """
    Valida formato de email
    
    Args:
        email: Dirección de email
        
    Returns:
        True si el formato es válido
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def calculate_service_recommendation(comuna: str, existing_hosts_count: int) -> Dict[str, int]:
    """
    Calcula precios recomendados basados en la comuna y competencia
    
    Args:
        comuna: Comuna del host
        existing_hosts_count: Número de hosts existentes en la comuna
        
    Returns:
        Diccionario con precios recomendados
    """
    # Precios base por comuna (clasificación por nivel socioeconómico)
    precios_base = {
        'vitacura': {'hotel': 35000, 'paseo': 20000, 'casa': 40000, 'guarderia': 25000},
        'las_condes': {'hotel': 35000, 'paseo': 20000, 'casa': 40000, 'guarderia': 25000},
        'lo_barnechea': {'hotel': 30000, 'paseo': 18000, 'casa': 35000, 'guarderia': 23000},
        'providencia': {'hotel': 28000, 'paseo': 16000, 'casa': 32000, 'guarderia': 20000},
        'nunoa': {'hotel': 25000, 'paseo': 15000, 'casa': 30000, 'guarderia': 18000},
        'la_reina': {'hotel': 25000, 'paseo': 15000, 'casa': 30000, 'guarderia': 18000},
        'penalolen': {'hotel': 22000, 'paseo': 13000, 'casa': 27000, 'guarderia': 16000}
    }
    
    base_prices = precios_base.get(comuna.lower(), precios_base['nunoa'])
    
    # Ajustar precios basado en competencia
    if existing_hosts_count > 10:
        # Alta competencia - reducir precios 10%
        factor = 0.9
    elif existing_hosts_count < 3:
        # Baja competencia - aumentar precios 10%
        factor = 1.1
    else:
        # Competencia normal
        factor = 1.0
    
    return {
        'hotel_dia': int(base_prices['hotel'] * factor),
        'paseo': int(base_prices['paseo'] * factor),
        'cuidado_casa_dia': int(base_prices['casa'] * factor),
        'guarderia_dia': int(base_prices['guarderia'] * factor)
    }


def get_form_steps() -> List[Dict[str, str]]:
    """
    Retorna la configuración de pasos del formulario multi-paso
    
    Returns:
        Lista de diccionarios con información de cada paso
    """
    return [
        {
            'step': 'step1',
            'title': 'Información Básica',
            'description': 'Completa tu información personal y de contacto',
            'progress': 33,
            'fields': ['nombre_host', 'email_host', 'telefono_host', 'direccion', 'comuna_host']
        },
        {
            'step': 'step2', 
            'title': 'Servicios y Precios',
            'description': 'Define los servicios que ofreces y sus precios',
            'progress': 66,
            'fields': ['servicios_hotel', 'precio_hotel_dia', 'servicios_paseo', 'precio_paseo']
        },
        {
            'step': 'step3',
            'title': 'Fotos y Finalización',
            'description': 'Sube fotos de tu espacio y finaliza tu registro',
            'progress': 100,
            'fields': ['foto_perfil_host', 'foto_casa_1', 'foto_casa_2', 'descripcion_host']
        }
    ]


def clean_form_data(data: Dict) -> Dict:
    """
    Limpia y normaliza los datos del formulario
    
    Args:
        data: Datos del formulario
        
    Returns:
        Datos limpiados
    """
    cleaned_data = {}
    
    for key, value in data.items():
        if isinstance(value, str):
            # Limpiar strings
            cleaned_value = value.strip()
            if key.endswith('_host') and 'telefono' in key:
                # Normalizar teléfono
                cleaned_value = re.sub(r'[^\d+]', '', cleaned_value)
            elif key == 'email_host':
                # Normalizar email
                cleaned_value = cleaned_value.lower()
            cleaned_data[key] = cleaned_value
        else:
            cleaned_data[key] = value
    
    return cleaned_data


def generate_host_slug(nombre_host: str, comuna: str) -> str:
    """
    Genera un slug único para el host
    
    Args:
        nombre_host: Nombre del host
        comuna: Comuna del host
        
    Returns:
        Slug único
    """
    import slugify
    from datetime import datetime
    
    base_slug = f"{nombre_host}-{comuna}"
    slug = slugify.slugify(base_slug)
    
    # Agregar timestamp para unicidad
    timestamp = datetime.now().strftime("%Y%m%d")
    return f"{slug}-{timestamp}"


def get_image_upload_path(instance, filename: str, field_type: str) -> str:
    """
    Genera la ruta de subida para imágenes de hosts
    
    Args:
        instance: Instancia del modelo
        filename: Nombre del archivo
        field_type: Tipo de campo (perfil, casa1, casa2, etc.)
        
    Returns:
        Ruta de subida
    """
    import os
    from datetime import datetime
    
    # Obtener extensión del archivo
    ext = os.path.splitext(filename)[1]
    
    # Generar nombre único
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_filename = f"{field_type}_{timestamp}{ext}"
    
    # Ruta organizada por usuario y fecha
    year_month = datetime.now().strftime("%Y/%m")
    return f"hosts/{instance.user.id}/{year_month}/{new_filename}"
