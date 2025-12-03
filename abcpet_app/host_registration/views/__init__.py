"""
Host Registration Views Package
==============================

Módulo de vistas para el sistema de registro de hosts ABCPet.
"""

from .host_registration_views import (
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

from .base_views import (
    BaseHostView,
    HostListView,
    HostDetailView,
    HostUpdateView
)

from .pasos_basicos import seleccion_servicios_view, bienvenida_view, centro_progreso_view
from .configuracion_servicios import (
    configuracion_servicios_view,
    config_hospedaje_view,
    config_cuidado_casa_view,
    config_visitas_view,
    config_guarderia_view,
    config_paseos_view,
    config_entrenamiento_view
)
from .build_trust import (
    perfil_basico_view,
    galeria_fotos_view,
    mis_mascotas_view,
    testimonios_view
)
from .verificacion import verificacion_view, pago_fee_view, confirmacion_view

__all__ = [
    'register_host',
    'register_host_success', 
    'register_host_step1',
    'register_host_step2',
    'register_host_step3',
    'validate_host_field',
    'get_pricing_suggestions',
    'edit_host_profile',
    'host_dashboard',
    'HostRegistrationView',
    'BaseHostView',
    'HostListView',
    'HostDetailView',
    'HostUpdateView',
    'seleccion_servicios_view',
    'bienvenida_view',
    'centro_progreso_view',
    'configuracion_servicios_view',
    'config_hospedaje_view',
    'config_cuidado_casa_view',
    'config_visitas_view',
    'config_guarderia_view',
    'config_paseos_view',
    'config_entrenamiento_view',
    'perfil_basico_view',
    'galeria_fotos_view',
    'mis_mascotas_view',
    'testimonios_view',
    'verificacion_view',
    'pago_fee_view',
    'confirmacion_view'
]
