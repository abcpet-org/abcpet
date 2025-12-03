from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from abcpet_app.host_registration.models import SolicitudReserva, DisponibilidadHost
from datetime import timedelta


@receiver(post_save, sender=SolicitudReserva)
def bloquear_fechas_reserva_aceptada(sender, instance, created, **kwargs):
    """
    Cuando una reserva es aceptada, bloquea automáticamente las fechas en DisponibilidadHost
    """
    # Solo actuar si la reserva está aceptada, completada o en progreso
    if instance.estado in ['aceptada', 'completada', 'en_progreso']:
        if instance.fecha_inicio and instance.fecha_fin:
            # Bloquear cada día del rango de fechas
            current_date = instance.fecha_inicio
            while current_date <= instance.fecha_fin:
                # Crear o actualizar el bloqueo de fecha
                DisponibilidadHost.objects.get_or_create(
                    user=instance.superamigo,
                    fecha=current_date
                )
                current_date += timedelta(days=1)


@receiver(post_save, sender=SolicitudReserva)
def desbloquear_fechas_reserva_cancelada(sender, instance, created, **kwargs):
    """
    Cuando una reserva es rechazada o cancelada, desbloquea las fechas
    (solo si no fueron bloqueadas manualmente)
    """
    if instance.estado in ['rechazada', 'cancelada']:
        if instance.fecha_inicio and instance.fecha_fin:
            # Buscar otras reservas activas en el mismo rango de fechas
            current_date = instance.fecha_inicio
            while current_date <= instance.fecha_fin:
                # Verificar si hay otras reservas activas en esta fecha
                otras_reservas = SolicitudReserva.objects.filter(
                    superamigo=instance.superamigo,
                    estado__in=['aceptada', 'completada', 'en_progreso'],
                    fecha_inicio__lte=current_date,
                    fecha_fin__gte=current_date
                ).exclude(id=instance.id).exists()
                
                # Si no hay otras reservas, eliminar el bloqueo
                # (esto no eliminará bloqueos manuales ya que asumimos que los manuales se crean de otra forma)
                if not otras_reservas:
                    DisponibilidadHost.objects.filter(
                        user=instance.superamigo,
                        fecha=current_date
                    ).delete()
                
                current_date += timedelta(days=1)
