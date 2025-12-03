from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class SolicitudReserva(models.Model):
    """
    Modelo para las solicitudes de reserva entre usuarios y SuperAmigos
    """
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aceptada', 'Aceptada'),
        ('rechazada', 'Rechazada'),
        ('cancelada', 'Cancelada'),
        ('completada', 'Completada'),
    ]
    
    SERVICIO_CHOICES = [
        ('hospedaje', 'Hospedaje'),
        ('cuidado_casa', 'Cuidado en Casa'),
        ('guarderia', 'Guardería Diurna'),
        ('paseos', 'Paseos'),
        ('visitas', 'Visitas'),
        ('entrenamiento', 'Entrenamiento'),
    ]
    
    # Relaciones
    cliente = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='solicitudes_enviadas',
        verbose_name='Cliente'
    )
    superamigo = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='solicitudes_recibidas',
        verbose_name='SuperAmigo'
    )
    
    # Información del servicio
    servicio_tipo = models.CharField(
        max_length=20, 
        choices=SERVICIO_CHOICES,
        verbose_name='Tipo de servicio'
    )
    
    # Fechas
    fecha_inicio = models.DateField(verbose_name='Fecha de inicio')
    hora_inicio = models.TimeField(null=True, blank=True, verbose_name='Hora de inicio')
    fecha_fin = models.DateField(verbose_name='Fecha de fin')
    hora_fin = models.TimeField(null=True, blank=True, verbose_name='Hora de fin')
    
    # Mascotas
    mascotas = models.ManyToManyField(
        'abcpet_app.Mascota',
        blank=True,
        related_name='solicitudes_reserva',
        verbose_name='Mascotas'
    )
    numero_mascotas = models.PositiveIntegerField(default=1, verbose_name='Número de mascotas')
    detalles_mascotas = models.TextField(
        blank=True,
        verbose_name='Detalles de las mascotas',
        help_text='Nombres, razas, edades, etc.'
    )
    
    # Extras/Upgrades
    upgrades_seleccionados = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Upgrades seleccionados',
        help_text='Lista de servicios adicionales'
    )
    
    # Contacto
    telefono_cliente = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Teléfono del cliente'
    )
    
    # Mensaje
    mensaje_cliente = models.TextField(
        verbose_name='Mensaje del cliente',
        help_text='Por qué este SuperAmigo sería ideal'
    )
    
    # Precios
    precio_base = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Precio base'
    )
    precio_upgrades = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Precio upgrades'
    )
    precio_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Precio total'
    )
    
    # Pre-cotización (datos calculados por el cliente)
    noches = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Número de noches',
        help_text='Calculado automáticamente: días - 1'
    )
    horas_adicionales = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Horas adicionales',
        help_text='Diferencia entre hora_inicio y hora_fin'
    )
    precio_por_noche = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Precio por noche sugerido',
        help_text='Precio base sugerido por noche del host'
    )
    precio_horas_adicionales = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=0,
        verbose_name='Precio horas adicionales',
        help_text='Costo adicional por horas extras'
    )
    tarifa_servicio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=4990,
        verbose_name='Tarifa de servicio ABCPet',
        help_text='Tarifa fija de $4,990'
    )
    detalles_calculo = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Detalles del cálculo',
        help_text='Desglose completo del cálculo de precios'
    )
    
    # Estado
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
        verbose_name='Estado'
    )
    
    # Respuesta del SuperAmigo
    mensaje_respuesta = models.TextField(
        blank=True,
        verbose_name='Mensaje de respuesta'
    )
    fecha_respuesta = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de respuesta'
    )
    
    # Timestamps
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Última actualización')
    
    # Control
    leida_por_superamigo = models.BooleanField(default=False, verbose_name='Leída por SuperAmigo')
    
    class Meta:
        verbose_name = 'Solicitud de Reserva'
        verbose_name_plural = 'Solicitudes de Reserva'
        db_table = 'host_solicitudes_reserva'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Solicitud #{self.id} - {self.cliente.get_full_name()} → {self.superamigo.get_full_name()}"
    
    def calcular_dias(self):
        """Calcula el número de días entre fecha_inicio y fecha_fin"""
        if self.fecha_inicio and self.fecha_fin:
            return (self.fecha_fin - self.fecha_inicio).days + 1
        return 0
    
    def calcular_subtotal_noches(self):
        """Calcula el subtotal de noches × precio"""
        if self.noches and self.precio_por_noche:
            return float(self.noches) * float(self.precio_por_noche)
        return 0
    
    def calcular_ganancia_host(self):
        """Calcula la ganancia neta del host (subtotal - 25% - $4,990)"""
        subtotal = self.calcular_subtotal_noches()
        if self.precio_horas_adicionales:
            subtotal += float(self.precio_horas_adicionales)
        
        comision_25 = subtotal * 0.25
        ganancia = subtotal - comision_25 - 4990
        return max(0, ganancia)  # No puede ser negativo
    
    def marcar_como_leida(self):
        """Marca la solicitud como leída por el SuperAmigo"""
        self.leida_por_superamigo = True
        self.save(update_fields=['leida_por_superamigo'])
    
    def aceptar(self, mensaje_respuesta=''):
        """Acepta la solicitud"""
        self.estado = 'aceptada'
        self.mensaje_respuesta = mensaje_respuesta
        self.fecha_respuesta = timezone.now()
        self.save()
    
    def rechazar(self, mensaje_respuesta=''):
        """Rechaza la solicitud"""
        self.estado = 'rechazada'
        self.mensaje_respuesta = mensaje_respuesta
        self.fecha_respuesta = timezone.now()
        self.save()


class MensajeSolicitud(models.Model):
    """
    Modelo para los mensajes entre cliente y SuperAmigo sobre una solicitud
    """
    solicitud = models.ForeignKey(
        SolicitudReserva,
        on_delete=models.CASCADE,
        related_name='mensajes',
        verbose_name='Solicitud'
    )
    remitente = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='mensajes_enviados_solicitud',
        verbose_name='Remitente'
    )
    contenido = models.TextField(verbose_name='Contenido del mensaje')
    
    fecha_envio = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de envío')
    leido = models.BooleanField(default=False, verbose_name='Leído')
    
    class Meta:
        verbose_name = 'Mensaje de Solicitud'
        verbose_name_plural = 'Mensajes de Solicitud'
        db_table = 'host_mensajes_solicitud'
        ordering = ['fecha_envio']
    
    def __str__(self):
        return f"Mensaje de {self.remitente.get_full_name()} - {self.fecha_envio.strftime('%d/%m/%Y %H:%M')}"
