from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from ..models import ProgresoRegistroHost, EstadoRegistroHost


@login_required
def seleccion_servicios_view(request):
    progreso, created = ProgresoRegistroHost.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        progreso.servicio_hospedaje = request.POST.get('hospedaje') == 'on'
        progreso.servicio_cuidado_casa = request.POST.get('cuidado_casa') == 'on'
        progreso.servicio_visitas = request.POST.get('visitas') == 'on'
        progreso.servicio_guarderia = request.POST.get('guarderia') == 'on'
        progreso.servicio_paseos = request.POST.get('paseos') == 'on'
        progreso.servicio_entrenamiento = request.POST.get('entrenamiento') == 'on'
        
        servicios_seleccionados = any([
            progreso.servicio_hospedaje,
            progreso.servicio_cuidado_casa,
            progreso.servicio_visitas,
            progreso.servicio_guarderia,
            progreso.servicio_paseos,
            progreso.servicio_entrenamiento
        ])
        
        if not servicios_seleccionados:
            messages.error(request, 'Selecciona al menos un servicio para continuar')
            return render(request, 'host_registration/seleccion_servicios.html', {'progreso': progreso})
        
        progreso.servicios_completado = True
        progreso.estado_actual = EstadoRegistroHost.CONFIGURACION
        progreso.save()
        
        return redirect('host_registration:bienvenida')
    
    context = {
        'progreso': progreso
    }
    return render(request, 'host_registration/seleccion_servicios.html', context)


@login_required
def bienvenida_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicios_completado:
        return redirect('host_registration:seleccion_servicios')
    
    if request.method == 'POST':
        return redirect('host_registration:centro_progreso')
    
    context = {
        'progreso': progreso
    }
    return render(request, 'host_registration/bienvenida.html', context)


@login_required
def centro_progreso_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    # Si el perfil está aprobado, redirigir a configuración SuperAmigo
    if progreso.estado_actual == 'aprobado':
        return redirect('superamigo:configuracion')
    
    if not progreso.servicios_completado:
        return redirect('host_registration:seleccion_servicios')
    
    pasos = []
    
    if any([progreso.servicio_hospedaje, progreso.servicio_cuidado_casa, 
            progreso.servicio_visitas, progreso.servicio_guarderia,
            progreso.servicio_paseos, progreso.servicio_entrenamiento]):
        pasos.append({
            'titulo': 'Configuración de Servicios',
            'descripcion': 'Configura tarifas y disponibilidad',
            'completado': progreso.configuracion_completado,
            'url': 'host_registration:configuracion_servicios'
        })
    
    pasos.extend([
        {
            'titulo': 'Perfil Básico',
            'descripcion': 'Tu información y experiencia',
            'completado': progreso.perfil_basico_completado,
            'url': 'host_registration:perfil_basico'
        },
        {
            'titulo': 'Galería de Fotos',
            'descripcion': 'Muestra tu espacio',
            'completado': progreso.fotos_completado,
            'url': 'host_registration:galeria_fotos'
        },
        {
            'titulo': 'Tus Mascotas',
            'descripcion': 'Cuéntanos sobre tus mascotas',
            'completado': progreso.mascotas_completado,
            'url': 'host_registration:mis_mascotas'
        },
        {
            'titulo': 'Testimonios',
            'descripcion': 'Referencias personales',
            'completado': progreso.testimonios_completado,
            'url': 'host_registration:testimonios'
        },
        {
            'titulo': 'Verificación Final',
            'descripcion': 'Verificación de antecedentes y pago',
            'completado': progreso.verificacion_completado,
            'url': 'host_registration:verificacion'
        }
    ])
    
    pasos_completados = sum(1 for paso in pasos if paso['completado'])
    pasos_pendientes = len(pasos) - pasos_completados
    
    servicios_activos = sum([
        1 if progreso.servicio_hospedaje else 0,
        1 if progreso.servicio_cuidado_casa else 0,
        1 if progreso.servicio_visitas else 0,
        1 if progreso.servicio_guarderia else 0,
        1 if progreso.servicio_paseos else 0,
        1 if progreso.servicio_entrenamiento else 0
    ])
    
    context = {
        'progreso': progreso,
        'pasos': pasos,
        'pasos_completados': pasos_completados,
        'pasos_pendientes': pasos_pendientes,
        'servicios_activos': servicios_activos,
        'en_revision': progreso.estado_actual == EstadoRegistroHost.PENDIENTE_REVISION,
        'rechazado': progreso.estado_actual == EstadoRegistroHost.RECHAZADO,
    }
    if context['en_revision'] or context['rechazado'] or pasos_pendientes == 0:
        context.update(_resumen_perfil(request.user, progreso))
    return render(request, 'host_registration/centro_progreso.html', context)


SERVICIOS_RESUMEN = (
    ('servicio_hospedaje', 'Hospedaje', 'house-heart', 'ConfiguracionHospedaje', 'tarifa_base_noche', 'noche'),
    ('servicio_cuidado_casa', 'Cuidado en casa', 'sofa', 'ConfiguracionCuidadoCasa', 'tarifa_base_noche', 'noche'),
    ('servicio_visitas', 'Visitas', 'door-open', 'ConfiguracionVisitas', 'tarifa_por_visita', 'visita'),
    ('servicio_guarderia', 'Guardería', 'sun', 'ConfiguracionGuarderia', 'tarifa_base_dia', 'día'),
    ('servicio_paseos', 'Paseos', 'footprints', 'ConfiguracionPaseos', 'tarifa_base_paseo', 'paseo'),
    ('servicio_entrenamiento', 'Entrenamiento', 'graduation-cap', 'ConfiguracionEntrenamiento', 'tarifa_base_sesion', 'sesión'),
)


def _resumen_perfil(user, progreso):
    """Lo que el cuidador ya cargó, para mostrarle cómo lo verán las familias."""
    from .. import models as hr
    fotos = hr.FotoGaleriaHost.objects.filter(user=user)
    servicios = []
    for flag, nombre, icono, modelo, campo, unidad in SERVICIOS_RESUMEN:
        if getattr(progreso, flag, False):
            cfg = getattr(hr, modelo).objects.filter(user=user).first()
            servicios.append({'nombre': nombre, 'icono': icono, 'unidad': unidad,
                              'tarifa': getattr(cfg, campo, None) if cfg else None})
    return {
        'info': hr.InformacionBasicaHost.objects.filter(user=user).first(),
        'portada': fotos.filter(es_foto_principal=True).first() or fotos.first(),
        'n_fotos': fotos.count(),
        'n_mascotas': hr.MascotaHost.objects.filter(user=user).count(),
        'n_testimonios': hr.TestimonioHost.objects.filter(user=user).count(),
        'servicios_resumen': servicios,
    }
