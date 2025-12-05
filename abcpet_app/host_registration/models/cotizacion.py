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
        ('pagada', 'Pagada'),
    ]
    
    ESTADO_PAGO_CHOICES = [
        ('pendiente', 'Pendiente de Pago'),
        ('procesando', 'Procesando'),
        ('pagado', 'Pagado por Transferencia'),
        ('anulado', 'Anulado'),
        ('reembolsado', 'Reembolsado'),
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
    
    # Horas adicionales
    horas_adicionales = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        default=0,
        verbose_name='Horas Adicionales',
        help_text='Horas adicionales fuera del horario estándar'
    )
    precio_horas_adicionales = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=0,
        verbose_name='Precio Horas Adicionales',
        help_text='Costo de las horas adicionales'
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
    
    # Campos de Gestión de Pagos a SuperAmigos
    estado_pago_superamigo = models.CharField(
        max_length=20,
        choices=ESTADO_PAGO_CHOICES,
        default='pendiente',
        verbose_name='Estado de Pago al SuperAmigo',
        help_text='Estado del pago de la comisión al SuperAmigo'
    )
    fecha_pago_superamigo = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Pago al SuperAmigo',
        help_text='Fecha en que se realizó el pago al SuperAmigo'
    )
    monto_pago_superamigo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Monto Pagado al SuperAmigo',
        help_text='Monto neto pagado al SuperAmigo (después de comisión)'
    )
    comprobante_pago = models.FileField(
        upload_to='comprobantes_pago/%Y/%m/',
        null=True,
        blank=True,
        verbose_name='Comprobante de Pago',
        help_text='Comprobante de transferencia al SuperAmigo'
    )
    notas_pago = models.TextField(
        blank=True,
        verbose_name='Notas de Pago',
        help_text='Notas internas sobre el pago'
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
    # Código público único (ej: 20250412-123)
    codigo = models.CharField(
        max_length=40,
        blank=True,
        null=True,
        verbose_name='Código público',
        help_text='Código único visible para el usuario (ej: AÑODDMM-ID)'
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
        # Subtotal: precio por noche * noches + horas adicionales + servicios adicionales
        subtotal = Decimal(self.precio_por_noche) * Decimal(self.numero_noches)
        
        # Agregar horas adicionales
        if self.precio_horas_adicionales:
            subtotal += Decimal(self.precio_horas_adicionales)
        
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
        
        # Calcular tarifa de servicio (25% - solo para cálculo interno del host)
        # Esta comisión NO se le cobra al cliente, se descuenta del pago al host
        self.total_tarifa_servicio = (subtotal_con_descuento * Decimal(self.tarifa_servicio_porcentaje) / Decimal(100))
        
        # Total final = subtotal con descuento + tarifa admin ($4,990)
        # El cliente SOLO paga: precio del servicio + tarifa administrativa
        # La comisión del 25% es INTERNA y se descuenta del monto que recibe el host
        self.total_final = subtotal_con_descuento + Decimal(self.tarifa_administracion)
        
        return {
            'subtotal': self.subtotal,
            'total_descuentos': self.total_descuentos,
            'total_tarifa_servicio': self.total_tarifa_servicio,
            'tarifa_administracion': self.tarifa_administracion,
            'total_final': self.total_final
        }
    
    def calcular_monto_superamigo(self):
        """
        Calcula el monto neto a pagar al SuperAmigo (75% del subtotal)
        Fórmula: subtotal_con_descuento × 75%
        
        El SuperAmigo recibe:
        - 75% del subtotal con descuento (después de aplicar descuentos)
        - La tarifa administrativa la paga el CLIENTE, no se descuenta aquí
        """
        # Subtotal con descuento es la base para el cálculo
        subtotal_con_descuento = self.subtotal - self.total_descuentos
        
        # El SuperAmigo recibe 75% del subtotal con descuento
        monto_neto = subtotal_con_descuento * Decimal('0.75')
        
        return monto_neto
    
    def calcular_comision_abcpet(self):
        """
        Calcula la comisión TOTAL de ABCPet (25% del servicio + tarifa admin)
        Este es el monto total que ABCPet recibe
        """
        subtotal_con_descuento = self.subtotal - self.total_descuentos
        comision_25 = subtotal_con_descuento * Decimal('0.25')
        
        return comision_25 + Decimal(self.tarifa_administracion)
    
    def calcular_comision_25_porciento(self):
        """
        Calcula SOLO el 25% de comisión (sin incluir tarifa administrativa)
        Usado para mostrar en el desglose de forma separada
        """
        subtotal_con_descuento = self.subtotal - self.total_descuentos
        return subtotal_con_descuento * Decimal('0.25')
    
    def save(self, *args, **kwargs):
        # Calcular totales antes de guardar
        self.calcular_totales()
        
        # Calcular y actualizar monto a pagar al SuperAmigo
        if self.estado in ['aprobada', 'pagada'] and not self.monto_pago_superamigo:
            self.monto_pago_superamigo = self.calcular_monto_superamigo()
        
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
