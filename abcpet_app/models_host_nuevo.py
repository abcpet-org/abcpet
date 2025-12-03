"""
Modelos mejorados para ABCPet Amigos (Hosts)
Sistema de registro simplificado y organizado
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class EstadoRegistroHost(models.TextChoices):
    """Estados del proceso de registro"""
    INICIO = 'inicio', 'Inicio - Selección de servicios'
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
    """
    Rastrea el progreso del registro de un host
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='progreso_host')
    estado_actual = models.CharField(
        max_length=30,
        choices=EstadoRegistroHost.choices,
        default=EstadoRegistroHost.INICIO,
        verbose_name='Estado actual del registro'
    )
    
    # Servicios seleccionados en Paso 1
    servicio_hospedaje = models.BooleanField(default=False, verbose_name='Hospedaje (Boarding)')
    servicio_cuidado_casa = models.BooleanField(default=False, verbose_name='Cuidado en casa cliente (House Sitting)')
    servicio_visitas = models.BooleanField(default=False, verbose_name='Visitas (Drop-In Visits)')
    servicio_guarderia = models.BooleanField(default=False, verbose_name='Guardería diurna (Doggy Day Care)')
    servicio_paseos = models.BooleanField(default=False, verbose_name='Paseos (Dog Walking)')
    servicio_entrenamiento = models.BooleanField(default=False, verbose_name='Entrenamiento (Dog Training)')
    
    # Progreso de cada sección
    servicios_completado = models.BooleanField(default=False)
    configuracion_completado = models.BooleanField(default=False)
    perfil_basico_completado = models.BooleanField(default=False)
    fotos_completado = models.BooleanField(default=False)
    mascotas_completado = models.BooleanField(default=False)
    testimonios_completado = models.BooleanField(default=False)
    verificacion_completado = models.BooleanField(default=False)
    
    # Timestamps
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    fecha_envio = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de envío para revisión')
    fecha_aprobacion = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de aprobación')
    
    class Meta:
        verbose_name = 'Progreso de Registro Host'
        verbose_name_plural = 'Progresos de Registro Hosts'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_estado_actual_display()}"
    
    @property
    def porcentaje_completado(self):
        """Calcula el porcentaje de completitud"""
        total_pasos = 7
        completados = sum([
            self.servicios_completado,
            self.configuracion_completado,
            self.perfil_basico_completado,
            self.fotos_completado,
            self.mascotas_completado,
            self.testimonios_completado,
            self.verificacion_completado
        ])
        return int((completados / total_pasos) * 100)


class ConfiguracionHospedaje(models.Model):
    """
    Configuración específica para servicio de Hospedaje (Boarding)
    Cuidado nocturno de mascotas en tu hogar
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_hospedaje')
    
    # Tarifas
    tarifa_base_noche = models.DecimalField(
        max_digits=10, 
        decimal_places=0,
        validators=[MinValueValidator(15000), MaxValueValidator(60000)],
        verbose_name='Tarifa base por noche',
        help_text='Precio por noche de hospedaje (promedio: $28.000)'
    )
    tarifa_festivos = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        null=True,
        blank=True,
        verbose_name='Tarifa en festivos',
        help_text='Precio especial para días festivos'
    )
    tarifa_mascota_adicional = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        null=True,
        blank=True,
        verbose_name='Tarifa por mascota adicional',
        help_text='Cargo extra por cada mascota adicional'
    )
    tarifa_cachorro = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        null=True,
        blank=True,
        verbose_name='Tarifa para cachorro',
        help_text='Precio especial para cachorros (menos de 1 año)'
    )
    tarifa_gato = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        null=True,
        blank=True,
        verbose_name='Tarifa para gato',
        help_text='Precio para cuidado de gatos'
    )
    
    # Disponibilidad
    disponible_tiempo_completo = models.BooleanField(
        default=False,
        verbose_name='¿Estás en casa tiempo completo?'
    )
    dias_disponibles = models.CharField(
        max_length=50,
        default='',
        verbose_name='Días disponibles',
        help_text='Formato: L,M,X,J,V,S,D'
    )
    aviso_previo_dias = models.IntegerField(
        default=1,
        validators=[MinValueValidator(0), MaxValueValidator(30)],
        verbose_name='Días de aviso previo',
        help_text='¿Con cuántos días de anticipación necesitas que te contacten?'
    )
    
    # Capacidad
    max_mascotas_simultaneas = models.IntegerField(
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name='Máximo de mascotas por día'
    )
    
    # Tipos de mascotas aceptadas
    acepta_perros_pequenos = models.BooleanField(default=True, verbose_name='Perros pequeños (0-7 kg)')
    acepta_perros_medianos = models.BooleanField(default=True, verbose_name='Perros medianos (7-18 kg)')
    acepta_perros_grandes = models.BooleanField(default=False, verbose_name='Perros grandes (18-40 kg)')
    acepta_perros_gigantes = models.BooleanField(default=False, verbose_name='Perros gigantes (+40 kg)')
    acepta_gatos = models.BooleanField(default=True, verbose_name='Gatos')
    acepta_cachorros = models.BooleanField(default=False, verbose_name='Cachorros (menos de 1 año)')
    
    # Información del hogar
    TIPO_VIVIENDA_CHOICES = [
        ('casa', 'Casa'),
        ('departamento', 'Departamento'),
        ('parcela', 'Parcela/Sitio')
    ]
    tipo_vivienda = models.CharField(max_length=20, choices=TIPO_VIVIENDA_CHOICES, default='departamento')
    
    TIPO_PATIO_CHOICES = [
        ('cercado', 'Patio cercado'),
        ('sin_cerca', 'Patio sin cerca'),
        ('sin_patio', 'Sin patio')
    ]
    tipo_patio = models.CharField(max_length=20, choices=TIPO_PATIO_CHOICES, default='sin_patio')
    
    # Servicios adicionales
    paseos_incluidos = models.BooleanField(default=False, verbose_name='Paseos incluidos')
    bano_incluido = models.BooleanField(default=False, verbose_name='Baño incluido')
    administracion_medicamentos = models.BooleanField(default=False, verbose_name='Administra medicamentos')
    
    # Política de cancelación
    POLITICA_CANCELACION_CHOICES = [
        ('flexible', 'Flexible - Reembolso completo hasta 1 día antes'),
        ('moderada', 'Moderada - Reembolso completo hasta 5 días antes'),
        ('estricta', 'Estricta - Reembolso completo hasta 7 días antes')
    ]
    politica_cancelacion = models.CharField(
        max_length=20,
        choices=POLITICA_CANCELACION_CHOICES,
        default='flexible'
    )
    
    # Descripción
    descripcion_servicio = models.TextField(
        blank=True,
        verbose_name='¿Qué pueden esperar los dueños al hospedar en tu hogar?',
        help_text='Describe el ambiente, cuidados, actividades, etc.'
    )
    
    class Meta:
        verbose_name = 'Configuración de Hospedaje'
        verbose_name_plural = 'Configuraciones de Hospedaje'
    
    def __str__(self):
        return f"Hospedaje - {self.user.get_full_name()}"


class ConfiguracionCuidadoCasa(models.Model):
    """
    Configuración para servicio de Cuidado en Casa del Cliente (House Sitting)
    Cuidado nocturno en el hogar del cliente
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_cuidado_casa')
    
    tarifa_base_noche = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        validators=[MinValueValidator(15000), MaxValueValidator(50000)],
        verbose_name='Tarifa por noche',
        help_text='Precio por noche en casa del cliente (promedio: $25.000)'
    )
    
    dias_disponibles = models.CharField(max_length=50, default='', verbose_name='Días disponibles')
    aviso_previo_dias = models.IntegerField(default=2, verbose_name='Días de aviso previo')
    
    acepta_perros = models.BooleanField(default=True)
    acepta_gatos = models.BooleanField(default=True)
    
    descripcion_servicio = models.TextField(blank=True, verbose_name='Descripción del servicio')
    
    class Meta:
        verbose_name = 'Configuración de Cuidado en Casa Cliente'
        verbose_name_plural = 'Configuraciones de Cuidado en Casa Cliente'
    
    def __str__(self):
        return f"Cuidado Casa - {self.user.get_full_name()}"


class ConfiguracionVisitas(models.Model):
    """
    Configuración para Visitas (Drop-In Visits)
    Visitas cortas para dar de comer, pasear, jugar
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_visitas')
    
    tarifa_visita_30min = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        validators=[MinValueValidator(8000), MaxValueValidator(20000)],
        verbose_name='Tarifa visita 30 minutos',
        help_text='Promedio: $15.000'
    )
    tarifa_visita_60min = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        null=True,
        blank=True,
        verbose_name='Tarifa visita 60 minutos'
    )
    
    dias_disponibles = models.CharField(max_length=50, default='')
    frecuencia_descansos = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='¿Con qué frecuencia puedes dar descansos?',
        help_text='Ej: Cada 4-6 horas, 2-3 veces al día'
    )
    
    descripcion_servicio = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Configuración de Visitas'
        verbose_name_plural = 'Configuraciones de Visitas'
    
    def __str__(self):
        return f"Visitas - {self.user.get_full_name()}"


class ConfiguracionGuarderia(models.Model):
    """
    Configuración para Guardería Diurna (Doggy Day Care)
    Cuidado diurno en tu hogar
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_guarderia')
    
    tarifa_dia_completo = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        validators=[MinValueValidator(15000), MaxValueValidator(40000)],
        verbose_name='Tarifa día completo',
        help_text='Promedio: $25.000/día'
    )
    
    dias_disponibles = models.CharField(max_length=50, default='L,M,X,J,V')  # Solo días de semana
    max_perros_dia = models.IntegerField(default=2, validators=[MinValueValidator(1)])
    
    descripcion_servicio = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Configuración de Guardería'
        verbose_name_plural = 'Configuraciones de Guardería'
    
    def __str__(self):
        return f"Guardería - {self.user.get_full_name()}"


class ConfiguracionPaseos(models.Model):
    """
    Configuración para Paseos (Dog Walking)
    Paseos de perros con horarios flexibles
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_paseos')
    
    tarifa_paseo_30min = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        validators=[MinValueValidator(5000), MaxValueValidator(15000)],
        verbose_name='Tarifa paseo 30 minutos',
        help_text='Promedio: $10.000'
    )
    tarifa_paseo_60min = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        null=True,
        blank=True,
        verbose_name='Tarifa paseo 60 minutos',
        help_text='Promedio: $15.000'
    )
    
    dias_disponibles = models.CharField(max_length=50, default='')
    horarios_disponibles = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Horarios disponibles',
        help_text='Ej: Mañanas 7-9am, Tardes 5-7pm'
    )
    
    max_perros_simultaneos = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(4)])
    
    descripcion_servicio = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Configuración de Paseos'
        verbose_name_plural = 'Configuraciones de Paseos'
    
    def __str__(self):
        return f"Paseos - {self.user.get_full_name()}"


class InformacionBasicaHost(models.Model):
    """
    Información básica del perfil del host (Build Trust)
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='info_basica_host')
    
    # Dirección
    direccion_linea1 = models.CharField(max_length=200, verbose_name='Dirección')
    direccion_linea2 = models.CharField(max_length=200, blank=True, verbose_name='Detalles adicionales')
    ciudad = models.CharField(max_length=100, default='Santiago')
    region = models.CharField(max_length=100, default='Región Metropolitana')
    codigo_postal = models.CharField(max_length=20, blank=True)
    
    # Foto de perfil - se usa la del UserProfile
    
    # Teléfonos
    telefono_verificado = models.BooleanField(default=False)
    
    # Contacto de emergencia
    emergencia_nombre = models.CharField(max_length=100, blank=True, verbose_name='Nombre contacto emergencia')
    emergencia_apellido = models.CharField(max_length=100, blank=True, verbose_name='Apellido contacto emergencia')
    emergencia_telefono = models.CharField(max_length=20, blank=True, verbose_name='Teléfono emergencia')
    
    # Edad verificada
    edad_verificada = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Información Básica Host'
        verbose_name_plural = 'Información Básica Hosts'
    
    def __str__(self):
        return f"Info Básica - {self.user.get_full_name()}"


class FotoGaleriaHost(models.Model):
    """
    Fotos del perfil del host
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fotos_galeria')
    imagen = models.ImageField(upload_to='host_gallery/', verbose_name='Foto')
    descripcion = models.CharField(max_length=200, blank=True)
    orden = models.IntegerField(default=0)
    fecha_subida = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Foto Galería Host'
        verbose_name_plural = 'Fotos Galería Hosts'
        ordering = ['orden', '-fecha_subida']
    
    def __str__(self):
        return f"Foto {self.orden} - {self.user.get_full_name()}"


class MascotaHost(models.Model):
    """
    Mascotas del propio host
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mascotas_propias')
    
    TIPO_CHOICES = [
        ('perro', 'Perro'),
        ('gato', 'Gato'),
        ('otro', 'Otro')
    ]
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default='perro')
    nombre = models.CharField(max_length=100)
    raza = models.CharField(max_length=100, blank=True)
    peso_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    edad_anos = models.IntegerField(null=True, blank=True)
    edad_meses = models.IntegerField(null=True, blank=True)
    
    SEXO_CHOICES = [('macho', 'Macho'), ('hembra', 'Hembra')]
    sexo = models.CharField(max_length=10, choices=SEXO_CHOICES, blank=True)
    
    # Características
    tiene_microchip = models.BooleanField(default=False)
    esterilizado = models.BooleanField(default=False)
    entrenado_casa = models.BooleanField(default=False)
    amigable_ninos = models.BooleanField(default=True)
    amigable_perros = models.BooleanField(default=True)
    amigable_gatos = models.BooleanField(default=True)
    
    # Salud
    nivel_energia = models.CharField(
        max_length=20,
        choices=[('bajo', 'Bajo'), ('medio', 'Medio'), ('alto', 'Alto')],
        default='medio'
    )
    necesita_medicacion = models.BooleanField(default=False)
    notas_salud = models.TextField(blank=True)
    
    # Veterinaria
    veterinaria_nombre = models.CharField(max_length=200, blank=True)
    veterinaria_telefono = models.CharField(max_length=20, blank=True)
    
    foto = models.ImageField(upload_to='host_pets/', blank=True, null=True)
    
    fecha_adopcion = models.DateField(null=True, blank=True)
    descripcion = models.TextField(blank=True, verbose_name='Sobre tu mascota')
    
    class Meta:
        verbose_name = 'Mascota del Host'
        verbose_name_plural = 'Mascotas del Host'
    
    def __str__(self):
        return f"{self.nombre} ({self.tipo}) - {self.user.get_full_name()}"


class TestimonioHost(models.Model):
    """
    Testimonios/Referencias del host
    """
    host = models.ForeignKey(User, on_delete=models.CASCADE, related_name='testimonios_host')
    email_referencia = models.EmailField(verbose_name='Email de quien da la referencia')
    nombre_referencia = models.CharField(max_length=100, blank=True)
    
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente de envío'),
        ('enviado', 'Enviado'),
        ('recibido', 'Recibido')
    ]
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    
    testimonio = models.TextField(blank=True, verbose_name='Texto del testimonio')
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_recepcion = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Testimonio Host'
        verbose_name_plural = 'Testimonios Hosts'
    
    def __str__(self):
        return f"Testimonio de {self.email_referencia} para {self.host.get_full_name()}"


class VerificacionHost(models.Model):
    """
    Verificaciones de antecedentes y pagos
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='verificacion_host')
    
    # Tarjeta guardada para fee
    tarjeta_guardada = models.BooleanField(default=False)
    ultimo_4_digitos = models.CharField(max_length=4, blank=True)
    
    # Verificación de antecedentes
    antecedentes_autorizado = models.BooleanField(default=False)
    antecedentes_completado = models.BooleanField(default=False)
    antecedentes_fecha = models.DateTimeField(null=True, blank=True)
    
    # Fee de revisión ($79 USD ≈ $75.000 CLP)
    fee_pagado = models.BooleanField(default=False)
    fee_monto = models.DecimalField(max_digits=10, decimal_places=0, default=75000)
    fee_fecha_pago = models.DateTimeField(null=True, blank=True)
    fee_transaccion_id = models.CharField(max_length=200, blank=True)
    
    class Meta:
        verbose_name = 'Verificación Host'
        verbose_name_plural = 'Verificaciones Hosts'
    
    def __str__(self):
        return f"Verificación - {self.user.get_full_name()}"
