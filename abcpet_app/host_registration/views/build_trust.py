from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from ..models import (
    ProgresoRegistroHost,
    InformacionBasicaHost,
    FotoGaleriaHost,
    MascotaHost,
    TestimonioHost
)
from abcpet_app.models import Mascota, MascotaFoto
from datetime import datetime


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
        if latitude and longitude and latitude != 'None' and longitude != 'None':
            try:
                info_basica.latitude = float(latitude)
                info_basica.longitude = float(longitude)
            except (ValueError, TypeError):
                info_basica.latitude = None
                info_basica.longitude = None
        else:
            info_basica.latitude = None
            info_basica.longitude = None
        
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
        if 'agregar_fotos' in request.POST:
            imagenes = request.FILES.getlist('imagenes')
            if len(imagenes) == 3:
                # Verificar si hay foto principal marcada
                es_principal_index = request.POST.get('es_principal', '0')
                
                # Si se marca la primera foto como principal, quitar principal de otras
                if es_principal_index == '0':
                    FotoGaleriaHost.objects.filter(user=request.user, es_foto_principal=True).update(es_foto_principal=False)
                
                # Crear las 3 fotos
                for index, imagen in enumerate(imagenes):
                    titulo = request.POST.get(f'titulo_{index}', '')
                    descripcion = request.POST.get(f'descripcion_{index}', '')
                    es_principal = (str(index) == es_principal_index)
                    
                    FotoGaleriaHost.objects.create(
                        user=request.user,
                        imagen=imagen,
                        titulo=titulo,
                        descripcion=descripcion,
                        es_foto_principal=es_principal
                    )
                
                messages.success(request, '3 fotos agregadas exitosamente')
            else:
                messages.error(request, 'Debes seleccionar exactamente 3 imágenes')
        
        elif 'agregar_foto' in request.POST:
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
    
    # Traer mascotas del perfil del usuario (modelo Mascota)
    mascotas_perfil = Mascota.objects.filter(user=request.user)
    
    # Traer mascotas específicas de host (modelo MascotaHost)
    mascotas_host = MascotaHost.objects.filter(user=request.user)
    
    if request.method == 'POST':
        # Handler para AJAX - Crear mascota completa
        if request.POST.get('action') == 'crear_mascota_completa':
            try:
                # Paso 1: Información básica
                tipo_mascota = request.POST.get('tipo_mascota', '')
                nombre_mascota = request.POST.get('nombre_mascota', '')
                raza = request.POST.get('raza', '')
                sexo = request.POST.get('sexo', '')
                peso = float(request.POST.get('peso', 0))
                fecha_nacimiento = request.POST.get('fecha_adopcion_nacimiento', '')
                edad = int(request.POST.get('edad', 0))
                
                # Paso 2: Personalidad
                nivel_energia = request.POST.get('nivel_energia', '')
                puede_dejar_solo = request.POST.get('puede_dejar_solo', '')
                horario_alimentacion = request.POST.getlist('horario_alimentacion')
                horario_alimentacion_str = ','.join(horario_alimentacion) if horario_alimentacion else ''
                amigable_con_perros = request.POST.get('amigable_con_perros', '') == 'true'
                amigable_con_ninos = request.POST.get('amigable_con_ninos', '') == 'true'
                sobre_tu_mascota = request.POST.get('sobre_tu_mascota', '')
                
                # Paso 3: Salud
                con_microchip = request.POST.get('con_microchip', '') == 'true'
                esterilizado_castrado = request.POST.get('esterilizado_castrado', '') == 'true'
                consume_medicacion = request.POST.get('consume_medicacion', '') == 'true'
                medicamentos = request.POST.get('medicamentos', 'No aplica')
                detalles_medicacion = request.POST.get('detalles_medicacion', 'No aplica')
                informacion_veterinaria = request.POST.get('informacion_veterinaria', '')
                proveedor_seguro_mascotas = request.POST.get('proveedor_seguro_mascotas', '')
                algo_mas_ninera_deba_saber = request.POST.get('algo_mas_ninera_deba_saber', '')
                
                # Crear la mascota
                mascota = Mascota.objects.create(
                    user=request.user,
                    tipo_mascota=tipo_mascota,
                    nombre_mascota=nombre_mascota,
                    raza=raza,
                    sexo=sexo,
                    peso=peso,
                    fecha_adopcion_nacimiento=fecha_nacimiento if fecha_nacimiento else None,
                    edad=edad,
                    nivel_energia=nivel_energia,
                    puede_dejar_solo=puede_dejar_solo,
                    horario_alimentacion=horario_alimentacion_str,
                    amigable_con_perros=amigable_con_perros,
                    amigable_con_ninos=amigable_con_ninos,
                    sobre_tu_mascota=sobre_tu_mascota,
                    con_microchip=con_microchip,
                    esterilizado_castrado=esterilizado_castrado,
                    consume_medicacion=consume_medicacion,
                    medicamentos=medicamentos,
                    detalles_medicacion=detalles_medicacion,
                    informacion_veterinaria=informacion_veterinaria,
                    proveedor_seguro_mascotas=proveedor_seguro_mascotas,
                    algo_mas_ninera_deba_saber=algo_mas_ninera_deba_saber
                )
                
                # Paso 4: Procesar fotos
                fotos = request.FILES.getlist('galeria_fotos')
                for foto in fotos:
                    MascotaFoto.objects.create(
                        mascota=mascota,
                        imagen=foto
                    )
                
                return JsonResponse({
                    'success': True,
                    'message': 'Mascota creada exitosamente',
                    'mascota': {
                        'id': mascota.id,
                        'nombre': mascota.nombre_mascota,
                        'tipo': mascota.tipo_mascota,
                        'raza': mascota.raza
                    }
                })
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=400)
        
        # Handler para AJAX - Eliminar mascota
        elif request.POST.get('action') == 'eliminar_mascota':
            try:
                mascota_id = request.POST.get('mascota_id')
                MascotaHost.objects.filter(id=mascota_id, user=request.user).delete()
                return JsonResponse({
                    'success': True,
                    'message': 'Mascota eliminada exitosamente'
                })
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=400)
        
        # Handler antiguo para agregar mascota simple
        elif 'agregar_mascota' in request.POST:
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
        'mascotas_perfil': mascotas_perfil,
        'mascotas_host': mascotas_host,
        'total_mascotas': mascotas_perfil.count() + mascotas_host.count()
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
        if 'agregar_testimonios_multiples' in request.POST:
            # Agregar Referencia 1
            nombre_1 = request.POST.get('nombre_referencia_1', '')
            telefono_1 = request.POST.get('telefono_referencia_1', '')
            email_1 = request.POST.get('email_referencia_1', '')
            relacion_1 = request.POST.get('relacion_1', '')
            testimonio_1 = request.POST.get('testimonio_1', '')
            
            if nombre_1 and telefono_1 and email_1 and relacion_1 and testimonio_1:
                TestimonioHost.objects.create(
                    user=request.user,
                    nombre_referencia=nombre_1,
                    telefono_referencia=telefono_1,
                    email_referencia=email_1,
                    relacion=relacion_1,
                    testimonio=testimonio_1
                )
            
            # Agregar Referencia 2
            nombre_2 = request.POST.get('nombre_referencia_2', '')
            telefono_2 = request.POST.get('telefono_referencia_2', '')
            email_2 = request.POST.get('email_referencia_2', '')
            relacion_2 = request.POST.get('relacion_2', '')
            testimonio_2 = request.POST.get('testimonio_2', '')
            
            if nombre_2 and telefono_2 and email_2 and relacion_2 and testimonio_2:
                TestimonioHost.objects.create(
                    user=request.user,
                    nombre_referencia=nombre_2,
                    telefono_referencia=telefono_2,
                    email_referencia=email_2,
                    relacion=relacion_2,
                    testimonio=testimonio_2
                )
            
            messages.success(request, '2 referencias agregadas exitosamente')
            
            # Auto-completar si tiene el mínimo
            if TestimonioHost.objects.filter(user=request.user).count() >= 2:
                progreso.testimonios_completado = True
                progreso.save()
                return redirect('host_registration:centro_progreso')
        
        elif 'agregar_testimonio' in request.POST:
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
