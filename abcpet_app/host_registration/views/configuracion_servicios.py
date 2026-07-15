from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import (
    ProgresoRegistroHost,
    ConfiguracionHospedaje,
    ConfiguracionCuidadoCasa,
    ConfiguracionVisitas,
    ConfiguracionGuarderia,
    ConfiguracionPaseos,
    ConfiguracionEntrenamiento
)


@login_required
def configuracion_servicios_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')

    # Catálogo de los 6 servicios disponibles
    CATALOGO = [
        ('hospedaje',      'servicio_hospedaje',      ConfiguracionHospedaje,     'Hospedaje',        'host_registration:config_hospedaje',      'fa-house-chimney',  'En tu hogar · por noche'),
        ('cuidado_casa',   'servicio_cuidado_casa',   ConfiguracionCuidadoCasa,   'Cuidado en Casa',  'host_registration:config_cuidado_casa',   'fa-house-user',     'En casa del cliente'),
        ('guarderia',      'servicio_guarderia',      ConfiguracionGuarderia,     'Guardería',        'host_registration:config_guarderia',      'fa-sun',            'Guardería de día'),
        ('paseos',         'servicio_paseos',         ConfiguracionPaseos,        'Paseos',           'host_registration:config_paseos',         'fa-person-walking', 'Paseos por el vecindario'),
        ('visitas',        'servicio_visitas',        ConfiguracionVisitas,       'Visitas',          'host_registration:config_visitas',        'fa-door-open',      'Visitas a domicilio'),
        ('entrenamiento',  'servicio_entrenamiento',  ConfiguracionEntrenamiento, 'Entrenamiento',    'host_registration:config_entrenamiento',  'fa-graduation-cap', 'Sesiones de adiestramiento'),
    ]

    # Activar / desactivar un servicio desde el hub
    if request.method == 'POST' and request.POST.get('toggle_servicio'):
        tipo = request.POST.get('toggle_servicio')
        attr = next((c[1] for c in CATALOGO if c[0] == tipo), None)
        if attr:
            nuevo = not getattr(progreso, attr)
            setattr(progreso, attr, nuevo)
            progreso.servicios_completado = True
            progreso.save()
            nombre = next(c[3] for c in CATALOGO if c[0] == tipo)
            messages.success(request, f'{nombre} {"activado" if nuevo else "desactivado"}.')
        return redirect('host_registration:configuracion_servicios')

    servicios = []
    for tipo, attr, Modelo, nombre, url, icono, desc in CATALOGO:
        activo = getattr(progreso, attr)
        servicios.append({
            'tipo': tipo,
            'nombre': nombre,
            'url': url,
            'icono': icono,
            'descripcion': desc,
            'activo': activo,
            'completado': activo and Modelo.objects.filter(user=request.user).exists(),
        })

    activos = [s for s in servicios if s['activo']]
    todos_completados = bool(activos) and all(s['completado'] for s in activos)

    if todos_completados and not progreso.configuracion_completado:
        progreso.configuracion_completado = True
        progreso.save()

    context = {
        'progreso': progreso,
        'servicios': servicios,
        'servicios_activos': len(activos),
        'todos_completados': todos_completados,
    }
    return render(request, 'host_registration/configuracion_servicios.html', context)


@login_required
def config_hospedaje_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicio_hospedaje:
        messages.error(request, 'No has seleccionado el servicio de hospedaje')
        return redirect('host_registration:centro_progreso')
    
    config, created = ConfiguracionHospedaje.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        config.tarifa_base_noche = request.POST.get('tarifa_base_noche', 28000)
        config.tarifa_mascota_adicional = request.POST.get('tarifa_mascota_adicional', 5000)
        config.max_mascotas = request.POST.get('max_mascotas', 2)
        config.tamano_aceptado_pequeno = request.POST.get('pequeno') == 'on'
        config.tamano_aceptado_mediano = request.POST.get('mediano') == 'on'
        config.tamano_aceptado_grande = request.POST.get('grande') == 'on'
        config.tamano_aceptado_gigante = request.POST.get('gigante') == 'on'
        config.acepta_cachorros = request.POST.get('cachorros') == 'on'
        config.acepta_gatos = request.POST.get('gatos') == 'on'
        config.tipo_vivienda = request.POST.get('tipo_vivienda', '')
        config.tiene_jardin_patio = request.POST.get('jardin_patio') == 'on'
        config.jardin_cercado = request.POST.get('jardin_cercado') == 'on'
        config.instrucciones_especiales = request.POST.get('instrucciones', '')
        config.save()
        
        messages.success(request, 'Configuración de hospedaje guardada')
        return redirect('host_registration:configuracion_servicios')
    
    context = {
        'progreso': progreso,
        'config': config
    }
    return render(request, 'host_registration/config_hospedaje.html', context)


@login_required
def config_cuidado_casa_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicio_cuidado_casa:
        messages.error(request, 'No has seleccionado el servicio de cuidado en casa')
        return redirect('host_registration:centro_progreso')
    
    config, created = ConfiguracionCuidadoCasa.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        config.tarifa_base_noche = request.POST.get('tarifa_base_noche', 25000)
        config.max_mascotas = request.POST.get('max_mascotas', 3)
        config.tamano_aceptado_pequeno = request.POST.get('pequeno') == 'on'
        config.tamano_aceptado_mediano = request.POST.get('mediano') == 'on'
        config.tamano_aceptado_grande = request.POST.get('grande') == 'on'
        config.tamano_aceptado_gigante = request.POST.get('gigante') == 'on'
        config.acepta_cachorros = request.POST.get('cachorros') == 'on'
        config.acepta_gatos = request.POST.get('gatos') == 'on'
        config.experiencia_descripcion = request.POST.get('experiencia', '')
        config.save()
        
        messages.success(request, 'Configuración de cuidado en casa guardada')
        return redirect('host_registration:configuracion_servicios')
    
    context = {
        'progreso': progreso,
        'config': config
    }
    return render(request, 'host_registration/config_cuidado_casa.html', context)


@login_required
def config_visitas_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicio_visitas:
        messages.error(request, 'No has seleccionado el servicio de visitas')
        return redirect('host_registration:centro_progreso')
    
    config, created = ConfiguracionVisitas.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        config.tarifa_por_visita = request.POST.get('tarifa_visita', 15000)
        config.duracion_visita = request.POST.get('duracion_visita', 30)
        config.max_visitas_dia = request.POST.get('max_visitas_dia', 3)
        config.servicios_visita = request.POST.get('servicios_visita', '')
        config.zonas_cobertura = request.POST.get('zonas_cobertura', '')
        config.save()
        
        messages.success(request, 'Configuración de visitas guardada')
        return redirect('host_registration:configuracion_servicios')
    
    context = {
        'progreso': progreso,
        'config': config
    }
    return render(request, 'host_registration/config_visitas.html', context)


@login_required
def config_guarderia_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicio_guarderia:
        messages.error(request, 'No has seleccionado el servicio de guardería')
        return redirect('host_registration:centro_progreso')
    
    config, created = ConfiguracionGuarderia.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        config.tarifa_base_dia = request.POST.get('tarifa_base_dia', 25000)
        config.horario_inicio = request.POST.get('horario_inicio', '08:00')
        config.horario_fin = request.POST.get('horario_fin', '18:00')
        config.max_mascotas = request.POST.get('max_mascotas', 4)
        config.tamano_aceptado_pequeno = request.POST.get('pequeno') == 'on'
        config.tamano_aceptado_mediano = request.POST.get('mediano') == 'on'
        config.tamano_aceptado_grande = request.POST.get('grande') == 'on'
        config.acepta_cachorros = request.POST.get('cachorros') == 'on'
        config.actividades_descripcion = request.POST.get('actividades', '')
        config.save()
        
        messages.success(request, 'Configuración de guardería guardada')
        return redirect('host_registration:configuracion_servicios')
    
    context = {
        'progreso': progreso,
        'config': config
    }
    return render(request, 'host_registration/config_guarderia.html', context)


@login_required
def config_paseos_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicio_paseos:
        messages.error(request, 'No has seleccionado el servicio de paseos')
        return redirect('host_registration:centro_progreso')
    
    config, created = ConfiguracionPaseos.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        config.tarifa_base_paseo = request.POST.get('tarifa_base_paseo', 10000)
        config.duracion_paseo = request.POST.get('duracion_paseo', 30)
        config.max_perros_paseo = request.POST.get('max_perros_paseo', 2)
        config.tamano_aceptado_pequeno = request.POST.get('pequeno') == 'on'
        config.tamano_aceptado_mediano = request.POST.get('mediano') == 'on'
        config.tamano_aceptado_grande = request.POST.get('grande') == 'on'
        config.zonas_cobertura = request.POST.get('zonas_cobertura', '')
        config.horarios_disponibles = request.POST.get('horarios_disponibles', '')
        config.save()
        
        messages.success(request, 'Configuración de paseos guardada')
        return redirect('host_registration:configuracion_servicios')
    
    context = {
        'progreso': progreso,
        'config': config
    }
    return render(request, 'host_registration/config_paseos.html', context)


@login_required
def config_entrenamiento_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if not progreso.servicio_entrenamiento:
        messages.error(request, 'No has seleccionado el servicio de entrenamiento')
        return redirect('host_registration:centro_progreso')
    
    config, created = ConfiguracionEntrenamiento.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        config.tarifa_base_sesion = request.POST.get('tarifa_base_sesion', 35000)
        config.duracion_sesion = request.POST.get('duracion_sesion', 60)
        config.tipo_entrenamiento = request.POST.get('tipo_entrenamiento', '')
        config.certificaciones = request.POST.get('certificaciones', '')
        config.anos_experiencia = request.POST.get('anos_experiencia', 0)
        config.save()
        
        messages.success(request, 'Configuración de entrenamiento guardada')
        return redirect('host_registration:configuracion_servicios')
    
    context = {
        'progreso': progreso,
        'config': config
    }
    return render(request, 'host_registration/config_entrenamiento.html', context)
