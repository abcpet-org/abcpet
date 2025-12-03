from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal

User = get_user_model()


class CotizacionServicio(models.Model):
    """
    Modelo para las cotizaciones de servicio enviadas por el SuperAmigo
    """
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente de Aprobación'),
        ('aprobada', 'Aprobada'),
        ('rechazada', 'Rechazada'),
        ('expirada', 'Expirada'),
    ]
    
    # Relaciones
    solicitud = models.ForeignKey(
        'SolicitudReserva',
        on_delete=models.CASCADE,
        related_name='cotizaciones',
        verbose_name='Solicitud de Reserva'
    )
    
    # Precios base
    precio_por_noche = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Precio por Noche'
    )
    numero_noches = models.IntegerField(
        verbose_name='Número de Noches'
    )
    
    # Servicios adicionales
    servicios_adicionales = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Servicios Adicionales',
        help_text='Lista de servicios: [{"nombre": "Baño", "precio": 15000}, ...]'
    )
    
    # Descuentos
    descuento_porcentaje = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name='Descuento (%)',
        help_text='Descuento en porcentaje (ej: 10.00 para 10%)'
    )
    descuento_monto = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Descuento en Monto Fijo'
    )
    
    # Tarifas del sistema (configurables)
    tarifa_servicio_porcentaje = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=25.00,
        verbose_name='Tarifa de Servicio (%)',
        help_text='Porcentaje de tarifa de servicio (default 25%)'
    )
    tarifa_administracion = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=4990,
        verbose_name='Tarifa de Administración',
        help_text='Costo fijo de administración de reserva'
    )
    
    # Cálculos
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Subtotal',
        help_text='Precio noches + servicios adicionales'
    )
    total_descuentos = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Total Descuentos'
    )
    total_tarifa_servicio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Total Tarifa de Servicio'
    )
    total_final = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Total Final',
        help_text='Total que debe pagar el cliente (incluye tarifa admin)'
    )
    
    # Estado y metadata
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
        verbose_name='Estado'
    )
    mensaje_superamigo = models.TextField(
        blank=True,
        verbose_name='Mensaje del SuperAmigo',
        help_text='Mensaje opcional al enviar la cotización'
    )
    
    # Fechas
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )
    fecha_expiracion = models.DateTimeField(
        verbose_name='Fecha de Expiración',
        help_text='La cotización expira después de 48 horas'
    )
    fecha_respuesta = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Respuesta'
    )
    
    # Respuesta del cliente
    mensaje_respuesta = models.TextField(
        blank=True,
        verbose_name='Mensaje de Respuesta del Cliente'
    )
    
    class Meta:
        verbose_name = 'Cotización de Servicio'
        verbose_name_plural = 'Cotizaciones de Servicio'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Cotización #{self.id} - Solicitud #{self.solicitud.id} - ${self.total_final}"
    
    def calcular_totales(self):
        """
        Calcula todos los totales de la cotización
        """
        # Subtotal: precio por noche * noches + servicios adicionales
        subtotal = Decimal(self.precio_por_noche) * Decimal(self.numero_noches)
        
        # Agregar servicios adicionales
        for servicio in self.servicios_adicionales:
            subtotal += Decimal(servicio.get('precio', 0))
        
        self.subtotal = subtotal
        
        # Calcular descuentos
        descuento_total = Decimal(0)
        
        # Descuento porcentual
        if self.descuento_porcentaje > 0:
            descuento_total += (subtotal * Decimal(self.descuento_porcentaje) / Decimal(100))
        
        # Descuento en monto fijo
        if self.descuento_monto > 0:
            descuento_total += Decimal(self.descuento_monto)
        
        self.total_descuentos = descuento_total
        
        # Subtotal después de descuentos
        subtotal_con_descuento = subtotal - descuento_total
        
        # Calcular tarifa de servicio (sobre el subtotal con descuento)
        self.total_tarifa_servicio = (subtotal_con_descuento * Decimal(self.tarifa_servicio_porcentaje) / Decimal(100))
        
        # Total final = subtotal con descuento + tarifa servicio + tarifa admin
        self.total_final = subtotal_con_descuento + self.total_tarifa_servicio + Decimal(self.tarifa_administracion)
        
        return {
            'subtotal': self.subtotal,
            'total_descuentos': self.total_descuentos,
            'total_tarifa_servicio': self.total_tarifa_servicio,
            'tarifa_administracion': self.tarifa_administracion,
            'total_final': self.total_final
        }
    
    def save(self, *args, **kwargs):
        # Calcular totales antes de guardar
        self.calcular_totales()
        
        # Establecer fecha de expiración si no existe (48 horas)
        if not self.fecha_expiracion:
            from datetime import timedelta
            self.fecha_expiracion = timezone.now() + timedelta(hours=48)
        
        super().save(*args, **kwargs)
    
    def aprobar(self, mensaje_cliente='', pagada=False):
        """
        Aprueba la cotización y actualiza la solicitud
        Si pagada=True, marca como pagada en lugar de aprobada
        """
        self.estado = 'pagada' if pagada else 'aprobada'
        self.fecha_respuesta = timezone.now()
        self.mensaje_respuesta = mensaje_cliente
        self.save()
        
        # Actualizar precio total de la solicitud
        self.solicitud.precio_total = self.total_final
        self.solicitud.save()
    
    def rechazar(self, mensaje_cliente=''):
        """
        Rechaza la cotización
        """
        self.estado = 'rechazada'
        self.fecha_respuesta = timezone.now()
        self.mensaje_respuesta = mensaje_cliente
        self.save()
    
    def esta_expirada(self):
        """
        Verifica si la cotización ha expirado
        """
        if self.estado != 'pendiente':
            return False
        return timezone.now() > self.fecha_expiracion
    
    def marcar_como_expirada(self):
        """
        Marca la cotización como expirada
        """
        if self.esta_expirada():
            self.estado = 'expirada'
            self.save()
            return True
        return False
