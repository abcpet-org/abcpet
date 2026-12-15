from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from ..models import ProgresoRegistroHost, VerificacionHost, EstadoRegistroHost


@login_required
def verificacion_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    verificacion, created = VerificacionHost.objects.get_or_create(user=request.user)

    if verificacion.verificacion_antecedentes_estado != 'no_requerido' or not verificacion.verificacion_antecedentes_completada:
        verificacion.verificacion_antecedentes_estado = 'no_requerido'
        verificacion.verificacion_antecedentes_completada = True
        verificacion.save(update_fields=['verificacion_antecedentes_estado', 'verificacion_antecedentes_completada'])
    
    if verificacion.fee_promocion_activa and not verificacion.fee_pagado:
        verificacion.fee_pagado = True
        verificacion.fee_fecha_pago = timezone.now()
        if not verificacion.fee_transaccion_id:
            verificacion.fee_transaccion_id = 'PROMO-ABCPET'
        verificacion.save(update_fields=['fee_pagado', 'fee_fecha_pago', 'fee_transaccion_id'])
    
    try:
        from abcpet_app.models import CedulaChilena
        cedula = CedulaChilena.objects.filter(user=request.user, estado='aprobado').first()
        if cedula:
            verificacion.verificacion_identidad_completada = True
            verificacion.verificacion_identidad_estado = 'aprobado'
            verificacion.save()
    except:
        pass
    
    if request.method == 'POST':
        if 'subir_documento' in request.POST:
            archivo = request.FILES.get('documento_identidad')
            tipo_documento = request.POST.get('documento_identidad_tipo', 'cedula')
            if not archivo:
                messages.error(request, 'Debe adjuntar el documento antes de enviarlo')
            else:
                verificacion.documento_identidad_tipo = tipo_documento
                verificacion.documento_identidad_archivo = archivo
                verificacion.documento_identidad_fecha = timezone.now()
                verificacion.verificacion_identidad_completada = True
                if verificacion.verificacion_identidad_estado == 'pendiente':
                    verificacion.verificacion_identidad_estado = 'en_proceso'
                verificacion.solicitud_enviada = False
                verificacion.solicitud_fecha_envio = None
                verificacion.save()
                messages.success(request, 'Documento recibido. Nuestro equipo lo revisará en breve.')
            return redirect('host_registration:verificacion')
        
        elif 'enviar_revision' in request.POST:
            if not verificacion.documento_identidad_archivo:
                messages.error(request, 'Debes subir tu documento de identidad antes de enviar la solicitud')
                return redirect('host_registration:verificacion')
            
            progreso.verificacion_completado = True
            progreso.estado_actual = EstadoRegistroHost.PENDIENTE_REVISION
            progreso.fecha_envio = timezone.now()
            progreso.save()
            
            verificacion.solicitud_enviada = True
            verificacion.solicitud_fecha_envio = timezone.now()
            if verificacion.verificacion_identidad_estado == 'pendiente':
                verificacion.verificacion_identidad_estado = 'en_proceso'
            verificacion.save()
            
            from ..utils.auto_aprobacion import intentar_auto_aprobar
            if intentar_auto_aprobar(request.user, progreso, verificacion):
                messages.success(request, '¡Tu solicitud fue aprobada! Ya eres SuperAmigo de ABCPet')
            else:
                messages.success(request, 'Tu solicitud fue enviada y está pendiente de aprobación del equipo ABCPet')
            return redirect('host_registration:centro_progreso')
    
    context = {
        'progreso': progreso,
        'verificacion': verificacion,
        'puede_enviar_revision': bool(verificacion.documento_identidad_archivo)
    }
    return render(request, 'host_registration/verificacion.html', context)


@login_required
def pago_fee_view(request):
    messages.info(request, 'Actualmente no es necesario pagar ninguna tarifa de verificación. Tu solicitud se procesa sin costo.')
    return redirect('host_registration:verificacion')


@login_required
def confirmacion_view(request):
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        return redirect('host_registration:seleccion_servicios')
    
    if progreso.estado_actual not in [EstadoRegistroHost.PENDIENTE_REVISION, EstadoRegistroHost.APROBADO]:
        return redirect('host_registration:centro_progreso')
    
    context = {
        'progreso': progreso
    }
    return render(request, 'host_registration/confirmacion.html', context)
