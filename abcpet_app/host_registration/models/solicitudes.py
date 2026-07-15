from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import random

User = get_user_model()


class SolicitudReserva(models.Model):
    """
    Modelo para las solicitudes de reserva entre usuarios y SuperAmigos
    """
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('confirmada_host', 'Confirmada por Host'),
        ('confirmada_cliente', 'Confirmada por Cliente'),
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
    
    # Número único de reserva (10 dígitos)
    numero_reserva = models.CharField(
        max_length=10,
        unique=True,
        null=True,
        blank=True,
        verbose_name='Número de Reserva',
        help_text='Número correlativo único de 10 dígitos'
    )
    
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

    # Indicador "escribiendo..." (chat en tiempo real)
    cliente_escribiendo_at = models.DateTimeField(null=True, blank=True, verbose_name='Cliente escribiendo')
    superamigo_escribiendo_at = models.DateTimeField(null=True, blank=True, verbose_name='SuperAmigo escribiendo')
    
    # Confirmación de reserva
    confirmada_por_host = models.BooleanField(default=False, verbose_name='Confirmada por Host')
    fecha_confirmacion_host = models.DateTimeField(null=True, blank=True, verbose_name='Fecha confirmación host')
    confirmada_por_cliente = models.BooleanField(default=False, verbose_name='Confirmada por Cliente')
    fecha_confirmacion_cliente = models.DateTimeField(null=True, blank=True, verbose_name='Fecha confirmación cliente')
    
    # Pago con Transbank
    transbank_transaction_id = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name='ID Transacción Transbank',
        help_text='ID de la transacción de pago en el sistema de wallet'
    )
    
    # Código Promocional
    codigo_promocional = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name='Código Promocional',
        help_text='Código promocional aplicado a esta reserva'
    )
    descuento_aplicado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=0,
        verbose_name='Descuento Aplicado',
        help_text='Monto del descuento en pesos'
    )
    precio_con_descuento = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Precio con Descuento',
        help_text='Precio final después del descuento'
    )
    
    class Meta:
        verbose_name = 'Solicitud de Reserva'
        verbose_name_plural = 'Solicitudes de Reserva'
        db_table = 'host_solicitudes_reserva'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        numero = f" #{self.numero_reserva}" if self.numero_reserva else f" (ID: {self.id})"
        return f"Solicitud{numero} - {self.cliente.get_full_name()} → {self.superamigo.get_full_name()}"
    
    def save(self, *args, **kwargs):
        """Genera automáticamente el número de reserva si no existe"""
        if not self.numero_reserva:
            self.numero_reserva = self._generar_numero_reserva()
        super().save(*args, **kwargs)
    
    @staticmethod
    def _generar_numero_reserva():
        """Genera un número único de 10 dígitos para la reserva"""
        while True:
            # Generar número aleatorio de 10 dígitos (empezando con 1 para que siempre tenga 10 dígitos)
            numero = str(random.randint(1000000000, 9999999999))
            # Verificar que no exista
            if not SolicitudReserva.objects.filter(numero_reserva=numero).exists():
                return numero
    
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
        """
        Calcula la ganancia neta del host (75% del subtotal)
        La tarifa administrativa la paga el cliente, NO se descuenta del host
        """
        subtotal = self.calcular_subtotal_noches()
        if self.precio_horas_adicionales:
            subtotal += float(self.precio_horas_adicionales)
        
        # SuperAmigo recibe 75% del subtotal (25% es comisión ABCPet)
        ganancia = subtotal * 0.75
        return max(0, ganancia)  # No puede ser negativo
    
    def marcar_como_leida(self):
        """Marca la solicitud como leída por el SuperAmigo"""
        self.leida_por_superamigo = True
        self.save(update_fields=['leida_por_superamigo'])
    
    def aceptar(self, mensaje_respuesta=''):
        """Acepta la solicitud - El host confirma que puede atender la reserva"""
        self.estado = 'confirmada_host'
        self.mensaje_respuesta = mensaje_respuesta
        self.fecha_respuesta = timezone.now()
        self.save()
    
    def rechazar(self, mensaje_respuesta=''):
        """Rechaza la solicitud"""
        self.estado = 'rechazada'
        self.mensaje_respuesta = mensaje_respuesta
        self.fecha_respuesta = timezone.now()
        self.save()
    
    def confirmar_host(self):
        """Host confirma la reservación"""
        self.confirmada_por_host = True
        self.fecha_confirmacion_host = timezone.now()
        self.estado = 'confirmada_host'
        self.save()
        return True
    
    def confirmar_cliente(self):
        """Cliente confirma y paga la reservación con sus créditos"""
        self.confirmada_por_cliente = True
        self.fecha_confirmacion_cliente = timezone.now()
        self.estado = 'confirmada_cliente'
        # Si ambas partes confirmaron, marcar como aceptada
        if self.confirmada_por_host:
            self.estado = 'aceptada'
        self.save()
        return True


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
