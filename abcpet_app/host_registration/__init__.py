"""
ABCPet Host Registration Module
=============================

Este módulo contiene toda la funcionalidad relacionada con el registro de hosts,
organizada de manera modular y escalable.

Estructura:
- views/: Vistas del registro de hosts
- forms/: Formularios y validaciones
- templates/: Plantillas HTML
- static/: Archivos CSS y JavaScript
- utils/: Utilidades y funciones auxiliares
"""

__version__ = '1.0.0'
__author__ = 'ABCPet Development Team'

# Importaciones principales para facilitar el uso del módulo
# Nota: Las importaciones se hacen de forma lazy para evitar errores de importación circular

def get_views():
    """Importación lazy de vistas"""
    from .views import host_registration_views
    return host_registration_views

def get_forms():
    """Importación lazy de formularios"""
    from .forms import host_forms
    return host_forms

def get_utils():
    """Importación lazy de utilidades"""
    from .utils import helpers, validators
    return helpers, validators
