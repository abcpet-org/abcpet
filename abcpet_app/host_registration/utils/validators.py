"""
Validators Module
================

Validadores personalizados para el sistema de registro de hosts.
"""

import re
from typing import Tuple, Any
from django.core.exceptions import ValidationError
from django.core.validators import validate_email as django_validate_email

from .helpers import validate_phone_number, validate_email


def validate_host_data(field_name: str, field_value: Any) -> Tuple[bool, str]:
    """
    Valida campos individuales del formulario de host
    
    Args:
        field_name: Nombre del campo
        field_value: Valor del campo
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    try:
        if field_name == 'nombre_host':
            return validate_host_name(field_value)
        elif field_name == 'email_host':
            return validate_host_email(field_value)
        elif field_name == 'telefono_host':
            return validate_host_phone(field_value)
        elif field_name == 'direccion':
            return validate_host_address(field_value)
        elif field_name.startswith('precio_'):
            return validate_price(field_value)
        elif field_name == 'descripcion_host':
            return validate_description(field_value)
        else:
            return True, "Campo válido"
    except Exception as e:
        return False, f"Error de validación: {str(e)}"


def validate_host_name(name: str) -> Tuple[bool, str]:
    """
    Valida el nombre del host
    
    Args:
        name: Nombre del host
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not name or len(name.strip()) < 2:
        return False, "El nombre debe tener al menos 2 caracteres"
    
    if len(name) > 100:
        return False, "El nombre no puede tener más de 100 caracteres"
    
    # Verificar que solo contenga letras, espacios y algunos caracteres especiales
    if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-\.]+$', name.strip()):
        return False, "El nombre solo puede contener letras, espacios, guiones y puntos"
    
    return True, "Nombre válido"


def validate_host_email(email: str) -> Tuple[bool, str]:
    """
    Valida el email del host
    
    Args:
        email: Email del host
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not email:
        return False, "El email es requerido"
    
    try:
        django_validate_email(email)
        return True, "Email válido"
    except ValidationError:
        return False, "Formato de email inválido"


def validate_host_phone(phone: str) -> Tuple[bool, str]:
    """
    Valida el teléfono del host
    
    Args:
        phone: Teléfono del host
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not phone:
        return False, "El teléfono es requerido"
    
    if validate_phone_number(phone):
        return True, "Teléfono válido"
    else:
        return False, "Formato de teléfono inválido. Use formato chileno (ej: +56912345678 o 912345678)"


def validate_host_address(address: str) -> Tuple[bool, str]:
    """
    Valida la dirección del host
    
    Args:
        address: Dirección del host
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not address or len(address.strip()) < 5:
        return False, "La dirección debe tener al menos 5 caracteres"
    
    if len(address) > 200:
        return False, "La dirección no puede tener más de 200 caracteres"
    
    # Verificar que contenga al menos un número (típico en direcciones)
    if not re.search(r'\d', address):
        return False, "La dirección debe incluir un número"
    
    return True, "Dirección válida"


def validate_price(price: Any) -> Tuple[bool, str]:
    """
    Valida precios de servicios
    
    Args:
        price: Precio a validar
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    try:
        price_value = int(price) if price else 0
    except (ValueError, TypeError):
        return False, "El precio debe ser un número válido"
    
    if price_value < 0:
        return False, "El precio no puede ser negativo"
    
    if price_value > 1000000:
        return False, "El precio no puede ser mayor a $1.000.000"
    
    # Validar rangos razonables por tipo de servicio
    if price_value > 0:
        if price_value < 5000:
            return False, "El precio mínimo es $5.000"
        if price_value > 100000:
            return False, "El precio máximo es $100.000"
    
    return True, "Precio válido"


def validate_description(description: str) -> Tuple[bool, str]:
    """
    Valida la descripción del host
    
    Args:
        description: Descripción del host
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not description:
        return False, "La descripción es requerida"
    
    if len(description.strip()) < 20:
        return False, "La descripción debe tener al menos 20 caracteres"
    
    if len(description) > 1000:
        return False, "La descripción no puede tener más de 1000 caracteres"
    
    # Verificar que no sea solo espacios o caracteres repetidos
    if len(set(description.strip().replace(' ', ''))) < 5:
        return False, "La descripción debe ser más descriptiva"
    
    return True, "Descripción válida"


def validate_image_file(file) -> Tuple[bool, str]:
    """
    Valida archivos de imagen
    
    Args:
        file: Archivo de imagen
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not file:
        return True, "Sin imagen"  # Las imágenes pueden ser opcionales
    
    # Verificar tamaño (máximo 5MB)
    if file.size > 5 * 1024 * 1024:
        return False, "La imagen no puede ser mayor a 5MB"
    
    # Verificar tipo de archivo
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
    if file.content_type not in allowed_types:
        return False, "Solo se permiten imágenes en formato JPG, PNG o WebP"
    
    # Verificar extensión
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp']
    if not any(file.name.lower().endswith(ext) for ext in allowed_extensions):
        return False, "Extensión de archivo no válida"
    
    return True, "Imagen válida"


def validate_service_combination(services_data: dict) -> Tuple[bool, str]:
    """
    Valida que la combinación de servicios sea coherente
    
    Args:
        services_data: Datos de servicios del formulario
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    # Verificar que al menos un servicio esté seleccionado
    service_fields = ['servicios_hotel', 'servicios_paseo', 'servicios_casa', 'servicios_guarderia']
    selected_services = [field for field in service_fields if services_data.get(field)]
    
    if not selected_services:
        return False, "Debe seleccionar al menos un servicio"
    
    # Verificar que los servicios seleccionados tengan precios
    price_mapping = {
        'servicios_hotel': 'precio_hotel_dia',
        'servicios_paseo': 'precio_paseo', 
        'servicios_casa': 'precio_cuidado_casa_dia',
        'servicios_guarderia': 'precio_guarderia_dia'
    }
    
    for service_field in selected_services:
        price_field = price_mapping.get(service_field)
        if price_field and not services_data.get(price_field):
            service_name = service_field.replace('servicios_', '').replace('_', ' ').title()
            return False, f"Debe especificar el precio para el servicio de {service_name}"
    
    return True, "Combinación de servicios válida"


class HostFormValidator:
    """
    Clase validadora para formularios de host con validación completa
    """
    
    def __init__(self, form_data: dict):
        self.form_data = form_data
        self.errors = {}
    
    def validate_all(self) -> Tuple[bool, dict]:
        """
        Ejecuta todas las validaciones
        
        Returns:
            Tupla (es_válido, diccionario_de_errores)
        """
        # Validar campos individuales
        for field_name, field_value in self.form_data.items():
            is_valid, message = validate_host_data(field_name, field_value)
            if not is_valid:
                self.errors[field_name] = message
        
        # Validar combinación de servicios
        is_valid, message = validate_service_combination(self.form_data)
        if not is_valid:
            self.errors['services'] = message
        
        return len(self.errors) == 0, self.errors
    
    def get_field_error(self, field_name: str) -> str:
        """
        Obtiene el error de un campo específico
        
        Args:
            field_name: Nombre del campo
            
        Returns:
            Mensaje de error o string vacío
        """
        return self.errors.get(field_name, '')
    
    def has_errors(self) -> bool:
        """
        Verifica si hay errores de validación
        
        Returns:
            True si hay errores
        """
        return len(self.errors) > 0
