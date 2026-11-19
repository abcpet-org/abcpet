"""
Host Registration URLs
=====================

URLs para el sistema de registro de hosts ABCPet.
"""

from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'host_registration'

urlpatterns = [
    # Rutas principales (el formulario antiguo redirige al flujo modular nuevo)
    path('', RedirectView.as_view(pattern_name='host_registration:centro_progreso'), name='register_host'),
    path('register/', RedirectView.as_view(pattern_name='host_registration:centro_progreso'), name='register'),
    path('success/', views.register_host_success, name='register_host_success'),
    
    # Registro multi-paso
    path('step1/', views.register_host_step1, name='register_host_step1'),
    path('step2/', views.register_host_step2, name='register_host_step2'),
    path('step3/', views.register_host_step3, name='register_host_step3'),
    
    # Vista basada en clases (CBV)
    path('cbv/', views.HostRegistrationView.as_view(), name='register_host_cbv'),
    
    # APIs y validación
    path('validate-field/', views.validate_host_field, name='validate_host_field'),
    path('pricing-suggestions/', views.get_pricing_suggestions, name='get_pricing_suggestions'),
    
    # Gestión de perfil
    path('edit/', views.edit_host_profile, name='edit_host_profile'),
    path('dashboard/', views.host_dashboard, name='host_dashboard'),
    
    # Nuevo flujo modular
    path('nuevo/servicios/', views.seleccion_servicios_view, name='seleccion_servicios'),
    path('nuevo/bienvenida/', views.bienvenida_view, name='bienvenida'),
    path('nuevo/progreso/', views.centro_progreso_view, name='centro_progreso'),
    
    # Configuración de servicios
    path('nuevo/configuracion/', views.configuracion_servicios_view, name='configuracion_servicios'),
    path('nuevo/config/hospedaje/', views.config_hospedaje_view, name='config_hospedaje'),
    path('nuevo/config/cuidado-casa/', views.config_cuidado_casa_view, name='config_cuidado_casa'),
    path('nuevo/config/visitas/', views.config_visitas_view, name='config_visitas'),
    path('nuevo/config/guarderia/', views.config_guarderia_view, name='config_guarderia'),
    path('nuevo/config/paseos/', views.config_paseos_view, name='config_paseos'),
    path('nuevo/config/entrenamiento/', views.config_entrenamiento_view, name='config_entrenamiento'),
    
    # Build Trust
    path('nuevo/perfil-basico/', views.perfil_basico_view, name='perfil_basico'),
    path('nuevo/galeria/', views.galeria_fotos_view, name='galeria_fotos'),
    path('nuevo/mascotas/', views.mis_mascotas_view, name='mis_mascotas'),
    path('nuevo/testimonios/', views.testimonios_view, name='testimonios'),
    
    # Verificación
    path('nuevo/verificacion/', views.verificacion_view, name='verificacion'),
    path('nuevo/pago-fee/', views.pago_fee_view, name='pago_fee'),
    path('nuevo/confirmacion/', views.confirmacion_view, name='confirmacion'),
]
