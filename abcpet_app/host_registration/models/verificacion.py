from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()


class TestimonioHost(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='testimonios_host')
    
    nombre_referencia = models.CharField(max_length=100, verbose_name='Nombre referencia')
    telefono_referencia = models.CharField(max_length=20, verbose_name='Teléfono referencia')
    email_referencia = models.EmailField(verbose_name='Email referencia')
    relacion = models.CharField(max_length=100, verbose_name='Relación')
    
    testimonio = models.TextField(verbose_name='Testimonio')
    
    verificado = models.BooleanField(default=False, verbose_name='Verificado')
    fecha_verificacion = models.DateTimeField(null=True, blank=True, verbose_name='Fecha verificación')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Testimonio'
        verbose_name_plural = 'Testimonios'
        db_table = 'host_testimonio'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"{self.nombre_referencia} - {self.user.get_full_name()}"


class VerificacionHost(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
        ('no_requerido', 'No requerido')
    ]

    DOCUMENTO_TIPO_CHOICES = [
        ('cedula', 'Cédula de identidad'),
        ('pasaporte', 'Pasaporte')
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='verificacion_host')
    
    verificacion_identidad_completada = models.BooleanField(default=False, verbose_name='Identidad completada')
    verificacion_identidad_estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
        verbose_name='Estado identidad'
    )

    documento_identidad_tipo = models.CharField(
        max_length=20,
        choices=DOCUMENTO_TIPO_CHOICES,
        default='cedula',
        verbose_name='Tipo de documento'
    )
    documento_identidad_archivo = models.FileField(
        upload_to='host_registration/verificaciones/',
        blank=True,
        null=True,
        verbose_name='Archivo documento'
    )
    documento_identidad_fecha = models.DateTimeField(null=True, blank=True, verbose_name='Fecha documento')
    
    verificacion_antecedentes_completada = models.BooleanField(default=True, verbose_name='Antecedentes completada')
    verificacion_antecedentes_estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='no_requerido',
        verbose_name='Estado antecedentes'
    )
    verificacion_antecedentes_fecha = models.DateTimeField(null=True, blank=True)
    
    fee_pagado = models.BooleanField(default=False, verbose_name='Fee pagado')
    fee_monto = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        default=49990,
        verbose_name='Monto fee'
    )
    fee_monto_promocional = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0,
        verbose_name='Monto promocional'
    )
    fee_promocion_activa = models.BooleanField(default=True, verbose_name='Promoción activa')
    fee_fecha_pago = models.DateTimeField(null=True, blank=True)
    fee_transaccion_id = models.CharField(max_length=100, blank=True, verbose_name='ID transacción')
    
    calificacion_riesgo = models.CharField(
        max_length=20,
        choices=[('bajo', 'Bajo'), ('medio', 'Medio'), ('alto', 'Alto')],
        default='medio',
        verbose_name='Calificación de riesgo'
    )
    
    notas_admin = models.TextField(blank=True, verbose_name='Notas del administrador')

    # Segundo nivel: hogar certificado por una veterinaria aliada (se marca a mano desde el admin)
    hogar_certificado_veterinaria = models.BooleanField(default=False, verbose_name='Hogar certificado por veterinaria')
    veterinaria_certificadora = models.CharField(max_length=150, blank=True, verbose_name='Veterinaria que certificó')
    fecha_certificacion_hogar = models.DateField(null=True, blank=True, verbose_name='Fecha de certificación del hogar')
    solicitud_enviada = models.BooleanField(default=False, verbose_name='Solicitud enviada')
    solicitud_fecha_envio = models.DateTimeField(null=True, blank=True, verbose_name='Fecha envío solicitud')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    fecha_aprobacion_final = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Verificación Host'
        verbose_name_plural = 'Verificaciones Host'
        db_table = 'host_verificacion'
    
    def __str__(self):
        return f"Verificación - {self.user.get_full_name()}"
    
    @property
    def verificacion_completa(self):
        return self.verificacion_identidad_completada and bool(self.documento_identidad_archivo)
