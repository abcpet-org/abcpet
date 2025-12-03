"""
Host Registration Integration
============================

Archivo de configuración para integrar el módulo de registro de hosts
con el sistema principal de ABCPet.
"""

from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# URLs para integrar en el urls.py principal
def get_host_registration_urls():
    """
    Retorna las URLs del módulo de registro de hosts
    para ser incluidas en el urls.py principal.
    
    Uso:
        from abcpet_app.host_registration.integration import get_host_registration_urls
        
        urlpatterns = [
            path('host/', include(get_host_registration_urls())),
        ]
    """
    from .views import (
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
    
    return [
        # Rutas principales
        path('', register_host, name='register_host'),
        path('register/', register_host, name='register_host_register'),
        path('success/', register_host_success, name='register_host_success'),
        
        # Registro multi-paso
        path('step1/', register_host_step1, name='register_host_step1'),
        path('step2/', register_host_step2, name='register_host_step2'),
        path('step3/', register_host_step3, name='register_host_step3'),
        
        # Vista basada en clases (CBV)
        path('cbv/', HostRegistrationView.as_view(), name='register_host_cbv'),
        
        # APIs y validación
        path('validate-field/', validate_host_field, name='validate_host_field'),
        path('pricing-suggestions/', get_pricing_suggestions, name='get_pricing_suggestions'),
        
        # Gestión de perfil
        path('edit/', edit_host_profile, name='edit_host_profile'),
        path('dashboard/', host_dashboard, name='host_dashboard'),
    ]


# Configuración de archivos estáticos para el módulo
def get_static_files_config():
    """
    Retorna la configuración de archivos estáticos para el módulo.
    Agregar a STATICFILES_DIRS en settings.py
    """
    import os
    from django.conf import settings
    
    module_static_dir = os.path.join(
        settings.BASE_DIR, 
        'abcpet_app', 
        'host_registration', 
        'static'
    )
    
    return module_static_dir


# Configuración de templates para el módulo
def get_templates_config():
    """
    Retorna la configuración de templates para el módulo.
    Agregar a TEMPLATES[0]['DIRS'] en settings.py
    """
    import os
    from django.conf import settings
    
    module_templates_dir = os.path.join(
        settings.BASE_DIR,
        'abcpet_app', 
        'host_registration', 
        'templates'
    )
    
    return module_templates_dir


# Context processors para el módulo
def host_registration_context(request):
    """
    Context processor para agregar variables globales
    relacionadas con el registro de hosts.
    
    Agregar a TEMPLATES[0]['OPTIONS']['context_processors'] en settings.py:
    'abcpet_app.host_registration.integration.host_registration_context'
    """
    from .utils.helpers import get_available_comunas
    
    return {
        'available_comunas': get_available_comunas(),
        'host_registration_version': '1.0.0',
        'host_module_active': True
    }


# Configuración de medios para uploads
def get_media_config():
    """
    Retorna la configuración de archivos de medios para hosts.
    """
    return {
        'MEDIA_URL': '/media/',
        'HOST_UPLOAD_PATH': 'hosts/',
        'MAX_IMAGE_SIZE': 5 * 1024 * 1024,  # 5MB
        'ALLOWED_IMAGE_FORMATS': ['JPEG', 'JPG', 'PNG', 'WEBP']
    }


# Middleware personalizado para el módulo (opcional)
class HostRegistrationMiddleware:
    """
    Middleware personalizado para el módulo de registro de hosts.
    
    Agregar a MIDDLEWARE en settings.py:
    'abcpet_app.host_registration.integration.HostRegistrationMiddleware'
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Lógica antes de la vista
        if request.path.startswith('/host/'):
            request.is_host_registration = True
        
        response = self.get_response(request)
        
        # Lógica después de la vista
        return response


# Configuración de apps para settings.py
def get_required_apps():
    """
    Retorna las apps requeridas para el funcionamiento del módulo.
    """
    return [
        'django.contrib.auth',
        'django.contrib.contenttypes',
        'django.contrib.sessions',
        'django.contrib.messages',
        'django.contrib.staticfiles',
        'abcpet_app',  # App principal
    ]


# Configuración completa para settings.py
def configure_settings():
    """
    Configuración completa para agregar a settings.py.
    
    Ejemplo de uso en settings.py:
    
    from abcpet_app.host_registration.integration import configure_settings
    configure_settings()
    """
    
    # Agregar directorio de templates
    templates_dir = get_templates_config()
    if hasattr(settings, 'TEMPLATES') and settings.TEMPLATES:
        if templates_dir not in settings.TEMPLATES[0]['DIRS']:
            settings.TEMPLATES[0]['DIRS'].append(templates_dir)
    
    # Agregar directorio de archivos estáticos
    static_dir = get_static_files_config()
    if hasattr(settings, 'STATICFILES_DIRS'):
        if static_dir not in settings.STATICFILES_DIRS:
            settings.STATICFILES_DIRS.append(static_dir)
    else:
        settings.STATICFILES_DIRS = [static_dir]
    
    # Configuración de medios
    media_config = get_media_config()
    for key, value in media_config.items():
        setattr(settings, key, value)


# Funciones de utilidad para la integración
def is_host_registration_enabled():
    """
    Verifica si el módulo de registro de hosts está habilitado.
    """
    return getattr(settings, 'HOST_REGISTRATION_ENABLED', True)


def get_host_registration_settings():
    """
    Retorna todas las configuraciones del módulo.
    """
    return {
        'enabled': is_host_registration_enabled(),
        'version': '1.0.0',
        'templates_dir': get_templates_config(),
        'static_dir': get_static_files_config(),
        'media_config': get_media_config(),
        'required_apps': get_required_apps()
    }


# Instrucciones de instalación
INSTALLATION_INSTRUCTIONS = """
Instrucciones de Instalación del Módulo Host Registration
========================================================

1. En urls.py principal:
   ```python
   from django.urls import path, include
   from abcpet_app.host_registration.integration import get_host_registration_urls
   
   urlpatterns = [
       path('host/', include(get_host_registration_urls())),
       # ... otras URLs
   ]
   ```

2. En settings.py:
   ```python
   from abcpet_app.host_registration.integration import configure_settings
   
   # Al final del archivo
   configure_settings()
   ```

3. Ejecutar migraciones:
   ```bash
   python manage.py collectstatic
   python manage.py migrate
   ```

4. URLs disponibles:
   - /host/ - Formulario principal
   - /host/success/ - Página de éxito
   - /host/step1/ - Registro paso 1
   - /host/step2/ - Registro paso 2
   - /host/step3/ - Registro paso 3
   - /host/edit/ - Editar perfil
   - /host/dashboard/ - Dashboard
"""
