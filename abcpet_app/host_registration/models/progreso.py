from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class EstadoRegistroHost(models.TextChoices):
    INICIO = 'inicio', 'Selección de servicios'
    CONFIGURACION = 'configuracion', 'Configuración de servicios'
    PERFIL_BASICO = 'perfil_basico', 'Información básica'
    FOTOS = 'fotos', 'Fotos del perfil'
    MASCOTAS = 'mascotas', 'Información de mascotas'
    TESTIMONIOS = 'testimonios', 'Testimonios'
    VERIFICACION = 'verificacion', 'Verificación y pago'
    PENDIENTE_REVISION = 'pendiente_revision', 'Pendiente de revisión'
    APROBADO = 'aprobado', 'Aprobado'
    RECHAZADO = 'rechazado', 'Rechazado'


class ProgresoRegistroHost(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='progreso_host')
    estado_actual = models.CharField(
        max_length=30,
        choices=EstadoRegistroHost.choices,
        default=EstadoRegistroHost.INICIO,
        verbose_name='Estado actual'
    )
    
    servicio_hospedaje = models.BooleanField(default=False, verbose_name='Hospedaje')
    servicio_cuidado_casa = models.BooleanField(default=False, verbose_name='Cuidado en casa cliente')
    servicio_visitas = models.BooleanField(default=False, verbose_name='Visitas')
    servicio_guarderia = models.BooleanField(default=False, verbose_name='Guardería diurna')
    servicio_paseos = models.BooleanField(default=False, verbose_name='Paseos')
    servicio_entrenamiento = models.BooleanField(default=False, verbose_name='Entrenamiento')
    
    servicios_completado = models.BooleanField(default=False)
    configuracion_completado = models.BooleanField(default=False)
    perfil_basico_completado = models.BooleanField(default=False)
    fotos_completado = models.BooleanField(default=False)
    mascotas_completado = models.BooleanField(default=False)
    testimonios_completado = models.BooleanField(default=False)
    verificacion_completado = models.BooleanField(default=False)
    
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    fecha_envio = models.DateTimeField(null=True, blank=True)
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Progreso de Registro'
        verbose_name_plural = 'Progresos de Registro'
        db_table = 'host_progreso_registro'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_estado_actual_display()}"
    
    @property
    def porcentaje_completado(self):
        total = 7
        completados = sum([
            self.servicios_completado,
            self.configuracion_completado,
            self.perfil_basico_completado,
            self.fotos_completado,
            self.mascotas_completado,
            self.testimonios_completado,
            self.verificacion_completado
        ])
        return int((completados / total) * 100)
