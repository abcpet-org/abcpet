"""
Aprobación automática de SuperAmigos (opcional y APAGADA por defecto).

Primer nivel ("Aprobado"): cumple el MÍNIMO de documentos que ABCPet solicita hoy:
registro completo en todos los pasos y documento de identidad subido.
Segundo nivel ("Hogar certificado por veterinaria"): NO es automático; se marca a mano
en VerificacionHost.hogar_certificado_veterinaria cuando una veterinaria certifica el lugar.

Se enciende con la variable de entorno AUTO_APROBAR_SUPERAMIGOS=1 (en Kilby).
Solo APRUEBA; nunca rechaza. Lo dudoso queda en 'pendiente_revision' para revisión manual,
con una nota en VerificacionHost.notas_admin.
"""
import logging
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)



def _habilitada():
    return bool(getattr(settings, 'AUTO_APROBAR_SUPERAMIGOS', False))


def evaluar(user, progreso, verificacion):
    """Devuelve (aprobar: bool, motivos: list[str]). Los motivos explican por qué NO."""
    motivos = []

    pasos = ('servicios_completado', 'configuracion_completado', 'perfil_basico_completado',
             'fotos_completado', 'mascotas_completado', 'testimonios_completado', 'verificacion_completado')
    faltan = [p for p in pasos if not getattr(progreso, p, False)]
    if faltan:
        motivos.append('registro incompleto: ' + ', '.join(faltan))

    if not verificacion.documento_identidad_archivo:
        motivos.append('sin documento de identidad')

    if verificacion.calificacion_riesgo == 'alto':
        motivos.append('calificación de riesgo alta')

    return (not motivos), motivos


def intentar_auto_aprobar(user, progreso, verificacion):
    """Si está habilitada y todo cumple, aprueba. Devuelve True si aprobó. Nunca lanza excepción."""
    try:
        if not _habilitada():
            return False
        aprobar, motivos = evaluar(user, progreso, verificacion)
        ahora = timezone.now()
        if not aprobar:
            nota = f"[{ahora:%Y-%m-%d %H:%M}] Revisión manual necesaria: " + '; '.join(motivos)
            verificacion.notas_admin = (verificacion.notas_admin + '\n' if verificacion.notas_admin else '') + nota
            verificacion.save(update_fields=['notas_admin'])
            return False
        progreso.estado_actual = 'aprobado'
        progreso.fecha_aprobacion = ahora
        progreso.save(update_fields=['estado_actual', 'fecha_aprobacion', 'fecha_actualizacion'])
        verificacion.fecha_aprobacion_final = ahora
        verificacion.notas_admin = (verificacion.notas_admin + '\n' if verificacion.notas_admin else '') + \
            f"[{ahora:%Y-%m-%d %H:%M}] Aprobado automáticamente (registro completo y documento de identidad subido)."
        verificacion.save(update_fields=['fecha_aprobacion_final', 'notas_admin'])
        logger.info('SuperAmigo %s aprobado automáticamente', user.pk)
        return True
    except Exception:
        logger.exception('Auto-aprobación falló para el usuario %s; queda en revisión manual', getattr(user, 'pk', '?'))
        return False
