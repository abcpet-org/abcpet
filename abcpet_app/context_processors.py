from .models import UserProfile
from .host_registration.models import ProgresoRegistroHost


def add_user_profile(request):
    user_profile = None
    if request.user.is_authenticated:
        user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    return {'user_profile': user_profile}


def cache_busting_version(request):
    """
    🔄 Context processor para cache busting automático
    Agrega la versión de deploy a todos los templates
    """
    try:
        from .version import STATIC_VERSION
        return {'STATIC_VERSION': STATIC_VERSION}
    except ImportError:
        # Fallback si no existe el archivo de versión
        return {'STATIC_VERSION': 'dev'}


def superamigo_status(request):
    """
    🐾 Context processor para sistema dual vista Usuario/SuperAmigo
    
    Variables disponibles en todos los templates:
    - es_superamigo_aprobado: True si el usuario tiene perfil host aprobado
    - vista_superamigo: True si está viendo la interfaz SuperAmigo
    """
    context = {
        'es_superamigo_aprobado': False,
        'vista_superamigo': False,
    }
    
    if request.user.is_authenticated:
        # Verificar si el usuario tiene perfil SuperAmigo aprobado
        try:
            progreso = ProgresoRegistroHost.objects.get(user=request.user)
            context['es_superamigo_aprobado'] = progreso.estado_actual == 'aprobado'
        except ProgresoRegistroHost.DoesNotExist:
            context['es_superamigo_aprobado'] = False
        
        # Determinar qué vista está activa
        # Prioridad 1: Query param explícito (máxima prioridad para cambios manuales)
        vista_param = request.GET.get('vista')
        if vista_param in ['usuario', 'superamigo']:
            # El usuario está cambiando de vista explícitamente
            request.session['vista_activa'] = vista_param
            context['vista_superamigo'] = (vista_param == 'superamigo')
        else:
            # Prioridad 2: Detectar por URL actual
            current_path = request.path
            if current_path.startswith('/superamigo/'):
                # Está en una URL de SuperAmigo, activar vista SuperAmigo
                request.session['vista_activa'] = 'superamigo'
                context['vista_superamigo'] = True
            else:
                # Prioridad 3: Leer desde sesión
                vista_activa = request.session.get('vista_activa', 'usuario')
                context['vista_superamigo'] = (vista_activa == 'superamigo')
        
        # Si no es SuperAmigo aprobado, forzar vista usuario
        if not context['es_superamigo_aprobado']:
            context['vista_superamigo'] = False
            request.session['vista_activa'] = 'usuario'
    
    return context


def notificaciones_contador(request):
    """
    🔔 Context processor para mostrar contadores de notificaciones en el header
    
    Variables disponibles:
    - mensajes_no_leidos_total: Contador de mensajes sin leer
    - solicitudes_pendientes_total: Contador de solicitudes pendientes (solo SuperAmigos)
    - notifications_count: Total de notificaciones sin leer
    """
    context = {
        'mensajes_no_leidos_total': 0,
        'solicitudes_pendientes_total': 0,
        'notifications_count': 0,
    }
    
    if request.user.is_authenticated:
        try:
            from .host_registration.models import SolicitudReserva, MensajeSolicitud
            
            # Verificar si es SuperAmigo
            es_superamigo = False
            try:
                progreso = ProgresoRegistroHost.objects.get(user=request.user)
                es_superamigo = progreso.estado_actual == 'aprobado'
            except ProgresoRegistroHost.DoesNotExist:
                pass
            
            if es_superamigo:
                # Contador para SuperAmigos: mensajes como receptor
                mensajes_no_leidos = MensajeSolicitud.objects.filter(
                    solicitud__superamigo=request.user,
                    leido=False
                ).exclude(remitente=request.user).count()
                
                # Solicitudes pendientes no leídas
                solicitudes_no_leidas = SolicitudReserva.objects.filter(
                    superamigo=request.user,
                    leida_por_superamigo=False
                ).count()
                
                context['mensajes_no_leidos_total'] = mensajes_no_leidos
                context['solicitudes_pendientes_total'] = solicitudes_no_leidas
                context['notifications_count'] = mensajes_no_leidos + solicitudes_no_leidas
            else:
                # Contador para usuarios: mensajes como cliente
                mensajes_no_leidos = MensajeSolicitud.objects.filter(
                    solicitud__cliente=request.user,
                    leido=False
                ).exclude(remitente=request.user).count()
                
                context['mensajes_no_leidos_total'] = mensajes_no_leidos
                context['notifications_count'] = mensajes_no_leidos
                
        except Exception as e:
            # Si hay algún error, no romper el sitio
            pass
    
    return context