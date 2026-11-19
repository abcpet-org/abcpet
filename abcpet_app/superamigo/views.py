"""
Vistas para SuperAmigo
Panel de control para hosts aprobados
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from abcpet_app.host_registration.models import (
    ProgresoRegistroHost,
    InformacionBasicaHost,
    FotoGaleriaHost,
    MascotaHost,
    DisponibilidadHost,
    ConfiguracionHospedaje,
    ConfiguracionCuidadoCasa,
    ConfiguracionVisitas,
    ConfiguracionGuarderia,
    ConfiguracionPaseos,
    ConfiguracionEntrenamiento,
    TestimonioHost,
    VerificacionHost
)


def verificar_superamigo(user):
    """Verifica si el usuario es un SuperAmigo aprobado"""
    try:
        progreso = ProgresoRegistroHost.objects.get(user=user)
        return progreso.estado_actual == 'aprobado'
    except ProgresoRegistroHost.DoesNotExist:
        return False


# Íconos Lucide (templatetag {% ic %}) por tipo de servicio — solo presentación
ICONOS_SERVICIOS = {
    'hospedaje': 'house-heart',
    'cuidado_casa': 'sofa',
    'guarderia': 'sun',
    'paseos': 'footprints',
    'visitas': 'door-open',
    'entrenamiento': 'graduation-cap',
}

# Catálogo fijo de los 6 servicios de la plataforma
CATALOGO_SERVICIOS = [
    ('hospedaje',     'Hospedaje',       'fa-house-chimney',  'host_registration:config_hospedaje',     'servicio_hospedaje',     ConfiguracionHospedaje,     'En tu hogar · por noche'),
    ('cuidado_casa',  'Cuidado en Casa', 'fa-house-user',     'host_registration:config_cuidado_casa',  'servicio_cuidado_casa',  ConfiguracionCuidadoCasa,   'En casa del cliente'),
    ('guarderia',     'Guardería',       'fa-sun',            'host_registration:config_guarderia',     'servicio_guarderia',     ConfiguracionGuarderia,     'Guardería de día'),
    ('paseos',        'Paseos',          'fa-person-walking', 'host_registration:config_paseos',        'servicio_paseos',        ConfiguracionPaseos,        'Paseos por el vecindario'),
    ('visitas',       'Visitas',         'fa-door-open',      'host_registration:config_visitas',       'servicio_visitas',       ConfiguracionVisitas,       'Visitas a domicilio'),
    ('entrenamiento', 'Entrenamiento',   'fa-graduation-cap', 'host_registration:config_entrenamiento', 'servicio_entrenamiento', ConfiguracionEntrenamiento, 'Sesiones de adiestramiento'),
]


@login_required
def servicios_view(request):
    """Página dedicada para gestionar (activar/desactivar/configurar) los servicios del cuidador."""
    if not verificar_superamigo(request.user):
        messages.warning(request, 'Debes ser un SuperAmigo aprobado para acceder a esta sección.')
        return redirect('host_registration:centro_progreso')

    progreso, _ = ProgresoRegistroHost.objects.get_or_create(user=request.user)

    if request.method == 'POST' and request.POST.get('toggle_servicio'):
        tipo = request.POST.get('toggle_servicio')
        row = next((c for c in CATALOGO_SERVICIOS if c[0] == tipo), None)
        if row:
            attr = row[4]
            nuevo = not getattr(progreso, attr)
            setattr(progreso, attr, nuevo)
            progreso.servicios_completado = True
            progreso.save()
            messages.success(request, f'{row[1]} {"activado" if nuevo else "desactivado"}.')
        return redirect('superamigo:servicios')

    servicios = []
    for tipo, nombre, icono, url, attr, Modelo, desc in CATALOGO_SERVICIOS:
        activo = getattr(progreso, attr)
        servicios.append({
            'tipo': tipo, 'nombre': nombre, 'icono': icono, 'url': url, 'descripcion': desc,
            'ic': ICONOS_SERVICIOS.get(tipo, 'paw-print'),
            'activo': activo, 'completado': activo and Modelo.objects.filter(user=request.user).exists(),
        })

    context = {
        'servicios': servicios,
        'servicios_activos': sum(1 for s in servicios if s['activo']),
        'servicios_configurados': sum(1 for s in servicios if s['completado']),
    }
    return render(request, 'superamigo/servicios.html', context)


@login_required
def dashboard_view(request):
    """Dashboard principal SuperAmigo"""
    if not verificar_superamigo(request.user):
        messages.warning(request, 'Debes ser un SuperAmigo aprobado para acceder a esta sección.')
        return redirect('host_registration:centro_progreso')
    
    # Importar modelos de solicitudes
    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
    
    # Contar solicitudes pendientes y no leídas
    solicitudes_pendientes = SolicitudReserva.objects.filter(
        superamigo=request.user,
        estado='pendiente'
    ).count()
    
    solicitudes_no_leidas = SolicitudReserva.objects.filter(
        superamigo=request.user,
        leida_por_superamigo=False
    ).count()
    
    # Contar mensajes no leídos
    mensajes_no_leidos = MensajeSolicitud.objects.filter(
        solicitud__superamigo=request.user,
        leido=False
    ).exclude(remitente=request.user).count()
    
    # Contar reservas aceptadas
    reservas_activas = SolicitudReserva.objects.filter(
        superamigo=request.user,
        estado='aceptada'
    ).count()
    
    context = {
        'titulo': 'Dashboard SuperAmigo',
        'solicitudes_pendientes': solicitudes_pendientes,
        'solicitudes_no_leidas': solicitudes_no_leidas,
        'mensajes_no_leidos': mensajes_no_leidos,
        'reservas_activas': reservas_activas,
    }
    return render(request, 'superamigo/dashboard.html', context)


@login_required
def reservas_view(request):
    """Gestión de reservas del SuperAmigo"""
    if not verificar_superamigo(request.user):
        messages.warning(request, 'Debes ser un SuperAmigo aprobado para acceder a esta sección.')
        return redirect('host_registration:centro_progreso')
    
    context = {
        'titulo': 'Mis Reservas',
    }
    return render(request, 'superamigo/reservas.html', context)


@login_required
def mensajes_view(request):
    """Centro de mensajes del SuperAmigo"""
    if not verificar_superamigo(request.user):
        messages.warning(request, 'Debes ser un SuperAmigo aprobado para acceder a esta sección.')
        return redirect('host_registration:centro_progreso')

    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud

    conversaciones = []
    solicitudes = SolicitudReserva.objects.filter(superamigo=request.user).select_related('cliente')
    for s in solicitudes:
        msgs = MensajeSolicitud.objects.filter(solicitud=s).order_by('-fecha_envio')
        ultimo = msgs.first()
        if not ultimo:
            continue
        no_leidos = msgs.filter(leido=False).exclude(remitente=request.user).count()
        conversaciones.append({
            'solicitud': s,
            'cliente_nombre': s.cliente.get_full_name() or s.cliente.username,
            'ultimo': ultimo.contenido,
            'ultimo_mio': ultimo.remitente_id == request.user.id,
            'fecha': ultimo.fecha_envio,
            'no_leidos': no_leidos,
        })
    conversaciones.sort(key=lambda x: x['fecha'], reverse=True)

    context = {
        'titulo': 'Mensajes',
        'conversaciones': conversaciones,
        'total_no_leidos': sum(c['no_leidos'] for c in conversaciones),
    }
    return render(request, 'superamigo/mensajes.html', context)


@login_required
def finanzas_view(request):
    """Panel de finanzas del SuperAmigo - Redirige a la vista completa"""
    # Importar la vista completa de finanzas desde views principal
    from abcpet_app.views import finanzas_superamigo
    return finanzas_superamigo(request)


@login_required
def configuracion_view(request):
    """Configuración completa del perfil SuperAmigo con edición"""
    if not verificar_superamigo(request.user):
        messages.warning(request, 'Debes ser un SuperAmigo aprobado para acceder a esta sección.')
        return redirect('host_registration:centro_progreso')
    
    from abcpet_app.models import UserProfile
    from django.contrib.auth.hashers import check_password
    
    # Procesar formularios POST
    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        
        # Formulario de avatar (foto de perfil global)
        if form_type == 'avatar' and 'profile_picture' in request.FILES:
            try:
                user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
                user_profile.profile_picture = request.FILES['profile_picture']
                user_profile.save()
                messages.success(request, '¡Foto de perfil actualizada correctamente!')
            except Exception as e:
                messages.error(request, f'Error al actualizar la foto: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de foto de perfil
        elif form_type == 'photo' and 'foto_perfil' in request.FILES:
            try:
                info_basica, _ = InformacionBasicaHost.objects.get_or_create(user=request.user)
                info_basica.foto_perfil = request.FILES['foto_perfil']
                info_basica.save()
                messages.success(request, '¡Foto de perfil actualizada correctamente!')
            except Exception as e:
                messages.error(request, f'Error al actualizar la foto: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de información personal
        elif form_type == 'personal_info':
            try:
                user = request.user
                user.first_name = request.POST.get('first_name', '')
                user.last_name = request.POST.get('last_name', '')
                user.email = request.POST.get('email', '')
                user.save()
                
                info_basica, _ = InformacionBasicaHost.objects.get_or_create(user=request.user)
                info_basica.telefono = request.POST.get('telefono', '')
                info_basica.save()
                
                user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
                user_profile.rut = request.POST.get('rut', '')
                user_profile.save()
                
                messages.success(request, '¡Información personal actualizada correctamente!')
            except Exception as e:
                messages.error(request, f'Error al actualizar la información: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de información profesional
        elif form_type == 'professional_info':
            try:
                info_basica, _ = InformacionBasicaHost.objects.get_or_create(user=request.user)
                info_basica.titulo_perfil = request.POST.get('titulo_perfil', '')
                info_basica.anos_experiencia = request.POST.get('experiencia_anos', 0)
                info_basica.descripcion = request.POST.get('descripcion', '')
                info_basica.save()
                
                messages.success(request, '¡Información profesional actualizada correctamente!')
            except Exception as e:
                messages.error(request, f'Error al actualizar la información: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de ubicación y disponibilidad
        elif form_type == 'location_info':
            try:
                # Debug: imprimir datos recibidos
                print("=" * 50)
                print("📍 DATOS RECIBIDOS EN EL FORMULARIO:")
                print(f"direccion: {request.POST.get('direccion', '')}")
                print(f"region: {request.POST.get('region', '')}")
                print(f"comuna: {request.POST.get('comuna', '')}")
                print(f"latitude: {request.POST.get('latitude', '')}")
                print(f"longitude: {request.POST.get('longitude', '')}")
                print(f"disponible_fines_semana: {request.POST.get('disponible_fines_semana')}")
                print(f"disponible_festivos: {request.POST.get('disponible_festivos')}")
                print("=" * 50)
                
                info_basica, _ = InformacionBasicaHost.objects.get_or_create(user=request.user)
                
                # Guardar valores
                info_basica.direccion = request.POST.get('direccion', '')
                info_basica.region = request.POST.get('region', '')
                info_basica.comuna = request.POST.get('comuna', '')
                
                # Guardar coordenadas de Google Maps
                latitude = request.POST.get('latitude', '')
                longitude = request.POST.get('longitude', '')
                if latitude and longitude:
                    info_basica.latitude = latitude
                    info_basica.longitude = longitude
                    print(f"✅ Coordenadas guardadas: lat={latitude}, lng={longitude}")
                
                info_basica.disponible_fines_semana = request.POST.get('disponible_fines_semana') == 'on'
                info_basica.disponible_festivos = request.POST.get('disponible_festivos') == 'on'
                info_basica.save()
                
                # Debug: verificar que se guardó
                print("=" * 50)
                print("💾 VALORES GUARDADOS EN LA BASE DE DATOS:")
                print(f"direccion: {info_basica.direccion}")
                print(f"region: {info_basica.region}")
                print(f"comuna: {info_basica.comuna}")
                print(f"latitude: {info_basica.latitude}")
                print(f"longitude: {info_basica.longitude}")
                print("=" * 50)
                
                messages.success(request, '¡Ubicación y disponibilidad actualizadas correctamente!')
            except Exception as e:
                print(f"❌ ERROR: {str(e)}")
                import traceback
                traceback.print_exc()
                messages.error(request, f'Error al actualizar la información: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de contacto de emergencia
        elif form_type == 'emergency_info':
            try:
                info_basica, _ = InformacionBasicaHost.objects.get_or_create(user=request.user)
                info_basica.contacto_emergencia_nombre = request.POST.get('contacto_emergencia_nombre', '')
                info_basica.telefono_emergencia = request.POST.get('telefono_emergencia', '')
                info_basica.save()
                
                messages.success(request, '¡Contacto de emergencia actualizado correctamente!')
            except Exception as e:
                messages.error(request, f'Error al actualizar la información: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de información bancaria
        elif form_type == 'bank_info':
            try:
                info_basica, _ = InformacionBasicaHost.objects.get_or_create(user=request.user)
                info_basica.banco = request.POST.get('banco', '')
                info_basica.tipo_cuenta = request.POST.get('tipo_cuenta', '')
                info_basica.numero_cuenta = request.POST.get('numero_cuenta', '')
                info_basica.save()
                
                messages.success(request, '¡Información bancaria actualizada correctamente!')
            except Exception as e:
                messages.error(request, f'Error al actualizar la información: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de galería
        elif form_type == 'gallery' and 'gallery_images' in request.FILES:
            try:
                files = request.FILES.getlist('gallery_images')
                for file in files:
                    FotoGaleriaHost.objects.create(
                        user=request.user,
                        imagen=file,
                        titulo=f'Foto de galería'
                    )
                messages.success(request, f'¡{len(files)} foto(s) subida(s) correctamente!')
            except Exception as e:
                messages.error(request, f'Error al subir las fotos: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Formulario de eliminar foto de galería
        elif form_type == 'delete_photo':
            try:
                foto_id = request.POST.get('foto_id')
                FotoGaleriaHost.objects.filter(id=foto_id, user=request.user).delete()
                messages.success(request, '¡Foto eliminada correctamente!')
            except Exception as e:
                messages.error(request, f'Error al eliminar la foto: {str(e)}')
            return redirect('superamigo:configuracion')
        
        # Toggle disponibilidad (bloquear/desbloquear fecha)
        elif form_type == 'toggle_disponibilidad':
            from django.http import JsonResponse
            from datetime import datetime
            try:
                fecha_str = request.POST.get('fecha')
                fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
                
                # Verificar si la fecha ya está bloqueada
                disponibilidad = DisponibilidadHost.objects.filter(user=request.user, fecha=fecha).first()
                
                if disponibilidad:
                    # Si existe, la desbloqueamos (eliminamos)
                    disponibilidad.delete()
                    return JsonResponse({'status': 'available', 'message': 'Fecha desbloqueada'})
                else:
                    # Si no existe, la bloqueamos (creamos)
                    DisponibilidadHost.objects.create(user=request.user, fecha=fecha)
                    return JsonResponse({'status': 'blocked', 'message': 'Fecha bloqueada'})
            except Exception as e:
                return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
        
        # Formulario de cambio de contraseña
        elif form_type == 'password':
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            if not check_password(current_password, request.user.password):
                messages.error(request, 'La contraseña actual es incorrecta')
            elif new_password != confirm_password:
                messages.error(request, 'Las contraseñas nuevas no coinciden')
            elif len(new_password) < 8:
                messages.error(request, 'La contraseña debe tener al menos 8 caracteres')
            else:
                try:
                    request.user.set_password(new_password)
                    request.user.save()
                    messages.success(request, '¡Contraseña actualizada correctamente! Por favor, inicia sesión nuevamente.')
                    from django.contrib.auth import logout
                    logout(request)
                    return redirect('login')
                except Exception as e:
                    messages.error(request, f'Error al cambiar la contraseña: {str(e)}')
            return redirect('superamigo:configuracion')

        elif form_type == 'toggle_servicio':
            tipo = request.POST.get('servicio_tipo')
            attr_map = {'hospedaje':'servicio_hospedaje','cuidado_casa':'servicio_cuidado_casa','guarderia':'servicio_guarderia','paseos':'servicio_paseos','visitas':'servicio_visitas','entrenamiento':'servicio_entrenamiento'}
            nombres = {'hospedaje':'Hospedaje','cuidado_casa':'Cuidado en Casa','guarderia':'Guardería','paseos':'Paseos','visitas':'Visitas','entrenamiento':'Entrenamiento'}
            _prog = ProgresoRegistroHost.objects.get(user=request.user)
            attr = attr_map.get(tipo)
            if attr:
                nuevo = not getattr(_prog, attr)
                setattr(_prog, attr, nuevo)
                _prog.servicios_completado = True
                _prog.save()
                messages.success(request, f'{nombres[tipo]} {"activado" if nuevo else "desactivado"}.')
            return redirect('superamigo:configuracion')

    # Obtener progreso
    progreso = ProgresoRegistroHost.objects.get(user=request.user)
    
    # Obtener información básica
    info_basica = None
    try:
        info_basica = InformacionBasicaHost.objects.get(user=request.user)
    except InformacionBasicaHost.DoesNotExist:
        # Crear info básica por defecto
        info_basica = InformacionBasicaHost.objects.create(user=request.user)
    
    # Obtener perfil de usuario
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    # Obtener fotos de galería
    fotos_galeria = FotoGaleriaHost.objects.filter(user=request.user).order_by('-es_foto_principal', '-id')
    
    # Obtener mascotas
    mascotas = MascotaHost.objects.filter(user=request.user)
    
    # Obtener testimonios
    testimonios = TestimonioHost.objects.filter(user=request.user)
    
    # Obtener verificación
    verificacion = None
    try:
        verificacion = VerificacionHost.objects.get(user=request.user)
    except VerificacionHost.DoesNotExist:
        pass
    
    # Obtener configuraciones de servicios
    servicios_config = {}
    
    if progreso.servicio_hospedaje:
        try:
            servicios_config['hospedaje'] = ConfiguracionHospedaje.objects.get(user=request.user)
        except ConfiguracionHospedaje.DoesNotExist:
            servicios_config['hospedaje'] = None
    
    if progreso.servicio_cuidado_casa:
        try:
            servicios_config['cuidado_casa'] = ConfiguracionCuidadoCasa.objects.get(user=request.user)
        except ConfiguracionCuidadoCasa.DoesNotExist:
            servicios_config['cuidado_casa'] = None
    
    if progreso.servicio_visitas:
        try:
            servicios_config['visitas'] = ConfiguracionVisitas.objects.get(user=request.user)
        except ConfiguracionVisitas.DoesNotExist:
            servicios_config['visitas'] = None
    
    if progreso.servicio_guarderia:
        try:
            servicios_config['guarderia'] = ConfiguracionGuarderia.objects.get(user=request.user)
        except ConfiguracionGuarderia.DoesNotExist:
            servicios_config['guarderia'] = None
    
    if progreso.servicio_paseos:
        try:
            servicios_config['paseos'] = ConfiguracionPaseos.objects.get(user=request.user)
        except ConfiguracionPaseos.DoesNotExist:
            servicios_config['paseos'] = None
    
    if progreso.servicio_entrenamiento:
        try:
            servicios_config['entrenamiento'] = ConfiguracionEntrenamiento.objects.get(user=request.user)
        except ConfiguracionEntrenamiento.DoesNotExist:
            servicios_config['entrenamiento'] = None
    
    # Calcular estadísticas
    servicios_activos = sum([
        1 if progreso.servicio_hospedaje else 0,
        1 if progreso.servicio_cuidado_casa else 0,
        1 if progreso.servicio_visitas else 0,
        1 if progreso.servicio_guarderia else 0,
        1 if progreso.servicio_paseos else 0,
        1 if progreso.servicio_entrenamiento else 0
    ])

    # Catálogo de los 6 servicios para la pestaña "Servicios"
    _CATALOGO = [
        ('hospedaje','Hospedaje','fa-house-chimney','host_registration:config_hospedaje','servicio_hospedaje',ConfiguracionHospedaje,'En tu hogar · por noche'),
        ('cuidado_casa','Cuidado en Casa','fa-house-user','host_registration:config_cuidado_casa','servicio_cuidado_casa',ConfiguracionCuidadoCasa,'En casa del cliente'),
        ('guarderia','Guardería','fa-sun','host_registration:config_guarderia','servicio_guarderia',ConfiguracionGuarderia,'Guardería de día'),
        ('paseos','Paseos','fa-person-walking','host_registration:config_paseos','servicio_paseos',ConfiguracionPaseos,'Paseos por el vecindario'),
        ('visitas','Visitas','fa-door-open','host_registration:config_visitas','servicio_visitas',ConfiguracionVisitas,'Visitas a domicilio'),
        ('entrenamiento','Entrenamiento','fa-graduation-cap','host_registration:config_entrenamiento','servicio_entrenamiento',ConfiguracionEntrenamiento,'Sesiones de adiestramiento'),
    ]
    servicios_menu = []
    for _tipo,_nombre,_icono,_url,_attr,_Modelo,_desc in _CATALOGO:
        _activo = getattr(progreso, _attr)
        servicios_menu.append({
            'tipo':_tipo,'nombre':_nombre,'icono':_icono,'url':_url,'descripcion':_desc,
            'ic': ICONOS_SERVICIOS.get(_tipo, 'paw-print'),
            'activo':_activo,'completado':_activo and _Modelo.objects.filter(user=request.user).exists(),
        })


    # Regiones y comunas de Chile para el formulario
    from abcpet_app.models import UserProfile
    regiones = UserProfile.REGIONES_CHILE
    comunas = UserProfile.COMUNAS_SANTIAGO
    
    # Calcular estadísticas para el perfil
    from abcpet_app.host_registration.models import SolicitudReserva
    total_reservas = SolicitudReserva.objects.filter(
        superamigo=request.user,
        estado__in=['aceptada', 'completada']
    ).count()
    
    # Mascotas únicas cuidadas (calculado por número de reservas)
    mascotas_cuidadas = total_reservas
    
    # Calificación promedio (si existe sistema de calificación)
    calificacion_promedio = 'N/A'  # Por implementar con sistema de reseñas
    
    # Obtener fechas bloqueadas manualmente y por reservas
    import json
    from datetime import timedelta, datetime
    
    # Fechas bloqueadas manualmente
    fechas_bloqueadas_manual = list(DisponibilidadHost.objects.filter(
        user=request.user
    ).values_list('fecha', flat=True))
    
    # Fechas bloqueadas por reservas aceptadas
    reservas_activas = SolicitudReserva.objects.filter(
        superamigo=request.user,
        estado__in=['aceptada', 'completada', 'en_progreso']
    )
    
    fechas_bloqueadas_reservas = []
    for reserva in reservas_activas:
        if reserva.fecha_inicio and reserva.fecha_fin:
            current_date = reserva.fecha_inicio
            while current_date <= reserva.fecha_fin:
                fechas_bloqueadas_reservas.append(current_date)
                current_date += timedelta(days=1)
    
    # Combinar todas las fechas bloqueadas
    todas_fechas_bloqueadas = list(set(
        [fecha.strftime('%Y-%m-%d') for fecha in fechas_bloqueadas_manual] +
        [fecha.strftime('%Y-%m-%d') for fecha in fechas_bloqueadas_reservas]
    ))
    
    # Separar para el frontend (para poder mostrar diferente)
    fechas_manual_json = json.dumps([fecha.strftime('%Y-%m-%d') for fecha in fechas_bloqueadas_manual])
    fechas_reservas_json = json.dumps([fecha.strftime('%Y-%m-%d') for fecha in fechas_bloqueadas_reservas])
    fechas_bloqueadas_json = json.dumps(todas_fechas_bloqueadas)
    
    context = {
        'titulo': 'Configuración',
        'superamigo': info_basica,
        'progreso': progreso,
        'info_basica': info_basica,
        'user_profile': user_profile,
        'fotos_galeria': fotos_galeria,
        'mascotas': mascotas,
        'testimonios': testimonios,
        'verificacion': verificacion,
        'servicios_config': servicios_config,
        'servicios_activos': servicios_activos,
        'servicios_menu': servicios_menu,
        'regiones': regiones,
        'comunas': comunas,
        'total_reservas': total_reservas,
        'mascotas_cuidadas': mascotas_cuidadas,
        'calificacion_promedio': calificacion_promedio,
        'fechas_bloqueadas_json': fechas_bloqueadas_json,
        'fechas_manual_json': fechas_manual_json,
        'fechas_reservas_json': fechas_reservas_json,
    }
    return render(request, 'superamigo/configuracion.html', context)


@login_required
def eliminar_foto_galeria(request, foto_id):
    """Eliminar foto de la galería"""
    from django.http import JsonResponse
    
    if not verificar_superamigo(request.user):
        return JsonResponse({'success': False, 'error': 'No autorizado'}, status=403)
    
    if request.method == 'POST':
        try:
            foto = FotoGaleriaHost.objects.get(id=foto_id, user=request.user)
            foto.delete()
            return JsonResponse({'success': True})
        except FotoGaleriaHost.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Foto no encontrada'}, status=404)
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


