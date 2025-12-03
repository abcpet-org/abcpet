"""
Mejoras para el manejo de URLs de mascota dashboard
"""

# En views.py, vamos a agregar logging para debugging

import logging
logger = logging.getLogger(__name__)

@login_required
def mascota_dashboard(request, mascota_id, nombre_mascota):
    logger.info(f"Accediendo a mascota_dashboard: ID={mascota_id}, nombre={nombre_mascota}, usuario={request.user.username}")
    
    # Buscar primero solo por ID, luego validar el nombre
    try:
        mascota = Mascota.objects.get(pk=mascota_id)
        logger.info(f"Mascota encontrada: ID={mascota.id}, nombre='{mascota.nombre_mascota}', usuario={mascota.user.username}")
        
        # Verificar que el usuario tiene acceso a esta mascota
        if mascota.user != request.user:
            logger.warning(f"Usuario {request.user.username} intentó acceder a mascota de {mascota.user.username}")
            raise Http404("No tienes permiso para ver esta mascota")
        
        # Si el nombre no coincide exactamente, redirigir con el nombre correcto
        if mascota.nombre_mascota.lower() != nombre_mascota.lower():
            logger.info(f"Redirigiendo: nombre esperado='{nombre_mascota}', nombre real='{mascota.nombre_mascota}'")
            from django.shortcuts import redirect
            from django.urls import reverse
            correct_url = reverse('mascota_dashboard', args=[mascota_id, mascota.nombre_mascota.lower()])
            return redirect(correct_url)
            
    except Mascota.DoesNotExist:
        logger.error(f"Mascota con ID {mascota_id} no encontrada")
        raise Http404("Mascota no encontrada")
    
    fotos_mascota = MascotaFoto.objects.filter(mascota=mascota).order_by('id')
    logger.info(f"Fotos encontradas: {fotos_mascota.count()}")
    
    # Resto del código...
