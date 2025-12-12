from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import (
    ProgresoRegistroHost,
    InformacionBasicaHost,
    FotoGaleriaHost,
    MascotaHost,
    TestimonioHost
)


@login_required
def perfil_basico_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    info_basica, created = InformacionBasicaHost.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        info_basica.titulo_perfil = request.POST.get('titulo_perfil', '')
        info_basica.descripcion = request.POST.get('descripcion', '')
        info_basica.direccion = request.POST.get('direccion', '')
        info_basica.comuna = request.POST.get('comuna', '')
        info_basica.region = request.POST.get('region', '')
        info_basica.telefono = request.POST.get('telefono', '')
        info_basica.telefono_emergencia = request.POST.get('telefono_emergencia', '')
        info_basica.contacto_emergencia_nombre = request.POST.get('contacto_emergencia_nombre', '')
        info_basica.anos_experiencia = request.POST.get('anos_experiencia', 0)
        info_basica.disponible_fines_semana = request.POST.get('disponible_fines_semana') == 'on'
        info_basica.disponible_festivos = request.POST.get('disponible_festivos') == 'on'
        
        # Guardar coordenadas de Google Maps
        latitude = request.POST.get('latitude', '')
        longitude = request.POST.get('longitude', '')
        if latitude and longitude:
            info_basica.latitude = latitude
            info_basica.longitude = longitude
        
        info_basica.save()
        
        progreso.perfil_basico_completado = True
        progreso.save()
        
        messages.success(request, 'Perfil básico guardado exitosamente')
        return redirect('host_registration:centro_progreso')
    
    context = {
        'progreso': progreso,
        'info_basica': info_basica
    }
    return render(request, 'host_registration/perfil_basico.html', context)


@login_required
def galeria_fotos_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    fotos = FotoGaleriaHost.objects.filter(user=request.user)
    
    if request.method == 'POST':
        if 'agregar_foto' in request.POST:
            imagen = request.FILES.get('imagen')
            if imagen:
                titulo = request.POST.get('titulo', '')
                descripcion = request.POST.get('descripcion', '')
                es_principal = request.POST.get('es_principal') == 'on'
                
                if es_principal:
                    FotoGaleriaHost.objects.filter(user=request.user, es_foto_principal=True).update(es_foto_principal=False)
                
                FotoGaleriaHost.objects.create(
                    user=request.user,
                    imagen=imagen,
                    titulo=titulo,
                    descripcion=descripcion,
                    es_foto_principal=es_principal
                )
                messages.success(request, 'Foto agregada exitosamente')
            else:
                messages.error(request, 'Debes seleccionar una imagen')
        
        elif 'eliminar_foto' in request.POST:
            foto_id = request.POST.get('foto_id')
            FotoGaleriaHost.objects.filter(id=foto_id, user=request.user).delete()
            messages.success(request, 'Foto eliminada')
        
        elif 'marcar_principal' in request.POST:
            foto_id = request.POST.get('foto_id')
            FotoGaleriaHost.objects.filter(user=request.user, es_foto_principal=True).update(es_foto_principal=False)
            FotoGaleriaHost.objects.filter(id=foto_id, user=request.user).update(es_foto_principal=True)
            messages.success(request, 'Foto principal actualizada')
        
        elif 'completar_galeria' in request.POST:
            if fotos.count() >= 3:
                progreso.fotos_completado = True
                progreso.save()
                messages.success(request, 'Galería completada')
                return redirect('host_registration:centro_progreso')
            else:
                messages.error(request, 'Necesitas al menos 3 fotos para continuar')
        
        return redirect('host_registration:galeria_fotos')
    
    context = {
        'progreso': progreso,
        'fotos': fotos,
        'tiene_minimo': fotos.count() >= 3
    }
    return render(request, 'host_registration/galeria_fotos.html', context)


@login_required
def mis_mascotas_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    mascotas = MascotaHost.objects.filter(user=request.user)
    
    if request.method == 'POST':
        if 'agregar_mascota' in request.POST:
            nombre = request.POST.get('nombre', '')
            tipo = request.POST.get('tipo', 'perro')
            raza = request.POST.get('raza', '')
            edad = request.POST.get('edad', 0)
            tamano = request.POST.get('tamano', 'mediano')
            peso = request.POST.get('peso', 0)
            descripcion = request.POST.get('descripcion', '')
            foto = request.FILES.get('foto')
            
            MascotaHost.objects.create(
                user=request.user,
                nombre=nombre,
                tipo=tipo,
                raza=raza,
                edad=edad,
                tamano=tamano,
                peso=peso,
                descripcion=descripcion,
                foto=foto,
                es_sociable_perros=request.POST.get('sociable_perros') == 'on',
                es_sociable_gatos=request.POST.get('sociable_gatos') == 'on',
                es_sociable_ninos=request.POST.get('sociable_ninos') == 'on'
            )
            messages.success(request, f'Mascota {nombre} agregada exitosamente')
        
        elif 'eliminar_mascota' in request.POST:
            mascota_id = request.POST.get('mascota_id')
            MascotaHost.objects.filter(id=mascota_id, user=request.user).delete()
            messages.success(request, 'Mascota eliminada')
        
        elif 'completar_mascotas' in request.POST:
            progreso.mascotas_completado = True
            progreso.save()
            messages.success(request, 'Sección de mascotas completada')
            return redirect('host_registration:centro_progreso')
        
        return redirect('host_registration:mis_mascotas')
    
    context = {
        'progreso': progreso,
        'mascotas': mascotas
    }
    return render(request, 'host_registration/mis_mascotas.html', context)


@login_required
def testimonios_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    testimonios = TestimonioHost.objects.filter(user=request.user)
    
    if request.method == 'POST':
        if 'agregar_testimonio' in request.POST:
            nombre = request.POST.get('nombre_referencia', '')
            telefono = request.POST.get('telefono_referencia', '')
            email = request.POST.get('email_referencia', '')
            relacion = request.POST.get('relacion', '')
            testimonio = request.POST.get('testimonio', '')
            
            TestimonioHost.objects.create(
                user=request.user,
                nombre_referencia=nombre,
                telefono_referencia=telefono,
                email_referencia=email,
                relacion=relacion,
                testimonio=testimonio
            )
            messages.success(request, 'Testimonio agregado exitosamente')
        
        elif 'eliminar_testimonio' in request.POST:
            testimonio_id = request.POST.get('testimonio_id')
            TestimonioHost.objects.filter(id=testimonio_id, user=request.user).delete()
            messages.success(request, 'Testimonio eliminado')
        
        elif 'completar_testimonios' in request.POST:
            if testimonios.count() >= 2:
                progreso.testimonios_completado = True
                progreso.save()
                messages.success(request, 'Testimonios completados')
                return redirect('host_registration:centro_progreso')
            else:
                messages.error(request, 'Necesitas al menos 2 testimonios para continuar')
        
        return redirect('host_registration:testimonios')
    
    context = {
        'progreso': progreso,
        'testimonios': testimonios,
        'tiene_minimo': testimonios.count() >= 2
    }
    return render(request, 'host_registration/testimonios.html', context)
