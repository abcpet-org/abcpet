from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator

User = get_user_model()


class ConfiguracionHospedaje(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_hospedaje')
    
    tarifa_base_noche = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=28000,
        verbose_name='Tarifa base por noche'
    )
    tarifa_mascota_adicional = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=5000,
        verbose_name='Tarifa mascota adicional'
    )
    
    max_mascotas = models.PositiveIntegerField(default=2, verbose_name='Máximo de mascotas')
    tamano_aceptado_pequeno = models.BooleanField(default=True, verbose_name='Acepta tamaño pequeño')
    tamano_aceptado_mediano = models.BooleanField(default=True, verbose_name='Acepta tamaño mediano')
    tamano_aceptado_grande = models.BooleanField(default=False, verbose_name='Acepta tamaño grande')
    tamano_aceptado_gigante = models.BooleanField(default=False, verbose_name='Acepta tamaño gigante')
    
    acepta_cachorros = models.BooleanField(default=True, verbose_name='Acepta cachorros')
    acepta_gatos = models.BooleanField(default=False, verbose_name='Acepta gatos')
    
    tipo_vivienda = models.CharField(max_length=50, blank=True, verbose_name='Tipo de vivienda')
    tiene_jardin_patio = models.BooleanField(default=False, verbose_name='Tiene jardín/patio')
    jardin_cercado = models.BooleanField(default=False, verbose_name='Jardín cercado')
    
    instrucciones_especiales = models.TextField(blank=True, verbose_name='Instrucciones especiales')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración Hospedaje'
        verbose_name_plural = 'Configuraciones Hospedaje'
        db_table = 'host_config_hospedaje'
    
    def __str__(self):
        return f"Hospedaje - {self.user.get_full_name()}"


class ConfiguracionCuidadoCasa(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_cuidado_casa')
    
    tarifa_base_noche = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=25000,
        verbose_name='Tarifa base por noche'
    )
    
    max_mascotas = models.PositiveIntegerField(default=3, verbose_name='Máximo de mascotas')
    tamano_aceptado_pequeno = models.BooleanField(default=True)
    tamano_aceptado_mediano = models.BooleanField(default=True)
    tamano_aceptado_grande = models.BooleanField(default=True)
    tamano_aceptado_gigante = models.BooleanField(default=False)
    
    acepta_cachorros = models.BooleanField(default=True)
    acepta_gatos = models.BooleanField(default=True)
    
    experiencia_descripcion = models.TextField(blank=True, verbose_name='Descripción de experiencia')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración Cuidado en Casa'
        verbose_name_plural = 'Configuraciones Cuidado en Casa'
        db_table = 'host_config_cuidado_casa'
    
    def __str__(self):
        return f"Cuidado Casa - {self.user.get_full_name()}"


class ConfiguracionVisitas(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_visitas')
    
    tarifa_por_visita = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=15000,
        verbose_name='Tarifa por visita'
    )
    
    duracion_visita = models.PositiveIntegerField(default=30, verbose_name='Duración visita (minutos)')
    max_visitas_dia = models.PositiveIntegerField(default=3, verbose_name='Máximo visitas por día')
    
    servicios_visita = models.TextField(blank=True, verbose_name='Servicios incluidos en visita')
    zonas_cobertura = models.TextField(blank=True, verbose_name='Zonas de cobertura')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración Visitas'
        verbose_name_plural = 'Configuraciones Visitas'
        db_table = 'host_config_visitas'
    
    def __str__(self):
        return f"Visitas - {self.user.get_full_name()}"


class ConfiguracionGuarderia(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_guarderia')
    
    tarifa_base_dia = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=25000,
        verbose_name='Tarifa base por día'
    )
    
    horario_inicio = models.TimeField(
        default='08:00',
        verbose_name='Horario inicio',
        help_text='Horario de inicio de atención'
    )
    horario_fin = models.TimeField(
        default='18:00',
        verbose_name='Horario fin',
        help_text='Horario de fin de atención'
    )
    
    max_mascotas = models.PositiveIntegerField(default=4, verbose_name='Máximo de mascotas')
    tamano_aceptado_pequeno = models.BooleanField(default=True)
    tamano_aceptado_mediano = models.BooleanField(default=True)
    tamano_aceptado_grande = models.BooleanField(default=False)
    
    acepta_cachorros = models.BooleanField(default=True)
    
    actividades_descripcion = models.TextField(blank=True, verbose_name='Descripción de actividades')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración Guardería'
        verbose_name_plural = 'Configuraciones Guardería'
        db_table = 'host_config_guarderia'
    
    def __str__(self):
        return f"Guardería - {self.user.get_full_name()}"


class ConfiguracionPaseos(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_paseos')
    
    tarifa_base_paseo = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=10000,
        verbose_name='Tarifa base por paseo'
    )
    
    duracion_paseo = models.PositiveIntegerField(default=30, verbose_name='Duración paseo (minutos)')
    max_perros_paseo = models.PositiveIntegerField(default=2, verbose_name='Máximo perros por paseo')
    
    tamano_aceptado_pequeno = models.BooleanField(default=True)
    tamano_aceptado_mediano = models.BooleanField(default=True)
    tamano_aceptado_grande = models.BooleanField(default=False)
    
    zonas_cobertura = models.TextField(blank=True, verbose_name='Zonas de cobertura')
    horarios_disponibles = models.TextField(blank=True, verbose_name='Horarios disponibles')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración Paseos'
        verbose_name_plural = 'Configuraciones Paseos'
        db_table = 'host_config_paseos'
    
    def __str__(self):
        return f"Paseos - {self.user.get_full_name()}"


class ConfiguracionEntrenamiento(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='config_entrenamiento')
    
    tarifa_base_sesion = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=35000,
        verbose_name='Tarifa base por sesión'
    )
    
    duracion_sesion = models.PositiveIntegerField(default=60, verbose_name='Duración sesión (minutos)')
    
    tipo_entrenamiento = models.TextField(blank=True, verbose_name='Tipos de entrenamiento ofrecidos')
    certificaciones = models.TextField(blank=True, verbose_name='Certificaciones')
    anos_experiencia = models.PositiveIntegerField(default=0, verbose_name='Años de experiencia')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Configuración Entrenamiento'
        verbose_name_plural = 'Configuraciones Entrenamiento'
        db_table = 'host_config_entrenamiento'
    
    def __str__(self):
        return f"Entrenamiento - {self.user.get_full_name()}"
