"""
Host Registration Views
======================

Importaciones centralizadas para las vistas del módulo de registro de hosts.
Este archivo simplifica las importaciones y actúa como punto de entrada único.
"""

# Importar todas las vistas desde los módulos específicos
from .views.host_registration_views import (
    register_host,
    register_host_success,
    register_host_step1,
    register_host_step2,
    register_host_step3,
    validate_host_field,
    get_pricing_suggestions,
    edit_host_profile,
    host_dashboard,
    HostRegistrationView
)

from .views.base_views import (
    BaseHostView,
    HostListView,
    HostDetailView,
    HostUpdateView
)

# Hacer disponibles todas las vistas para importación
__all__ = [
    # Vistas principales
    'register_host',
    'register_host_success',
    'register_host_step1',
    'register_host_step2', 
    'register_host_step3',
    'validate_host_field',
    'get_pricing_suggestions',
    'edit_host_profile',
    'host_dashboard',
    
    # Vistas basadas en clases
    'HostRegistrationView',
    'BaseHostView',
    'HostListView',
    'HostDetailView',
    'HostUpdateView'
]
