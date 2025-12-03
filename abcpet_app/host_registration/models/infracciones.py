"""
Modelos para el sistema de detección de infracciones
Detecta intentos de compartir información de contacto fuera de la plataforma
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class InfraccionMensaje(models.Model):
    """
    Registra intentos de enviar información de contacto prohibida
    antes de aceptar una solicitud
    """
    TIPO_INFRACCION_CHOICES = [
        ('telefono', 'Teléfono'),
        ('email', 'Email'),
        ('redes_sociales', 'Redes Sociales'),
        ('direccion', 'Dirección'),
        ('multiple', 'Múltiple'),
    ]
    
    GRAVEDAD_CHOICES = [
        ('leve', 'Leve'),
        ('moderada', 'Moderada'),
        ('grave', 'Grave'),
    ]
    
    # Información de la infracción
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='infracciones')
    solicitud = models.ForeignKey(
        'SolicitudReserva', 
        on_delete=models.CASCADE, 
        related_name='infracciones',
        null=True,
        blank=True
    )
    
    # Detalles del mensaje bloqueado
    mensaje_original = models.TextField(help_text="Mensaje completo que intentó enviar")
    mensaje_censurado = models.TextField(help_text="Mensaje con información censurada")
    tipo_infraccion = models.CharField(max_length=20, choices=TIPO_INFRACCION_CHOICES)
    patrones_detectados = models.JSONField(
        default=list,
        help_text="Lista de patrones detectados (teléfonos, emails, etc.)"
    )
    
    # Metadata
    fecha_infraccion = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    gravedad = models.CharField(max_length=10, choices=GRAVEDAD_CHOICES, default='leve')
    
    # Estado
    revisado = models.BooleanField(default=False)
    revisado_por = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='infracciones_revisadas'
    )
    fecha_revision = models.DateTimeField(null=True, blank=True)
    accion_tomada = models.TextField(blank=True, help_text="Acción administrativa tomada")
    
    class Meta:
        verbose_name = "Infracción de Mensaje"
        verbose_name_plural = "Infracciones de Mensajes"
        ordering = ['-fecha_infraccion']
    
    def __str__(self):
        return f"Infracción de {self.usuario.email} - {self.tipo_infraccion} - {self.fecha_infraccion.strftime('%d/%m/%Y %H:%M')}"
    
    def marcar_como_revisado(self, admin_user, accion=""):
        """Marca la infracción como revisada por un administrador"""
        self.revisado = True
        self.revisado_por = admin_user
        self.fecha_revision = timezone.now()
        self.accion_tomada = accion
        self.save()
    
    def contar_infracciones_usuario(self):
        """Cuenta el total de infracciones del usuario"""
        return InfraccionMensaje.objects.filter(usuario=self.usuario).count()


class ConfiguracionFiltro(models.Model):
    """
    Configuración del sistema de filtrado
    Permite activar/desactivar el filtro y personalizar patrones
    """
    activo = models.BooleanField(default=True, help_text="Activar/desactivar el filtro")
    bloquear_antes_aceptacion = models.BooleanField(
        default=True,
        help_text="Bloquear contacto antes de que se acepte la solicitud"
    )
    permitir_despues_aceptacion = models.BooleanField(
        default=True,
        help_text="Permitir compartir contacto después de aceptar"
    )
    
    # Patrones personalizados (además de los predeterminados)
    patrones_telefono_extra = models.TextField(
        blank=True,
        help_text="Patrones regex adicionales para teléfonos (uno por línea)"
    )
    patrones_email_extra = models.TextField(
        blank=True,
        help_text="Patrones regex adicionales para emails (uno por línea)"
    )
    palabras_prohibidas = models.TextField(
        blank=True,
        help_text="Palabras prohibidas adicionales (una por línea)"
    )
    
    # Acciones automáticas
    umbral_bloqueo_usuario = models.IntegerField(
        default=5,
        help_text="Número de infracciones para bloquear usuario automáticamente"
    )
    enviar_advertencia_email = models.BooleanField(
        default=True,
        help_text="Enviar email de advertencia al usuario"
    )
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuración de Filtro"
        verbose_name_plural = "Configuraciones de Filtro"
    
    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        return f"Configuración de Filtro - {estado}"
    
    @classmethod
    def get_config(cls):
        """Obtiene o crea la configuración"""
        config, created = cls.objects.get_or_create(pk=1)
        return config
