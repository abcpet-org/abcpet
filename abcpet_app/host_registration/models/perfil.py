from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()


class InformacionBasicaHost(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='info_basica_host')
    
    titulo_perfil = models.CharField(max_length=100, verbose_name='Título del perfil')
    descripcion = models.TextField(verbose_name='Descripción')
    
    direccion = models.CharField(max_length=255, verbose_name='Dirección')
    comuna = models.CharField(max_length=100, verbose_name='Comuna')
    region = models.CharField(max_length=100, verbose_name='Región')
    
    # Coordenadas geográficas para Google Maps
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name='Latitud')
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name='Longitud')
    
    telefono = models.CharField(max_length=20, verbose_name='Teléfono')
    telefono_emergencia = models.CharField(max_length=20, verbose_name='Teléfono emergencia')
    contacto_emergencia_nombre = models.CharField(max_length=100, verbose_name='Nombre contacto emergencia')
    
    anos_experiencia = models.PositiveIntegerField(default=0, verbose_name='Años de experiencia')
    
    disponible_fines_semana = models.BooleanField(default=True, verbose_name='Disponible fines de semana')
    disponible_festivos = models.BooleanField(default=True, verbose_name='Disponible festivos')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Información Básica Host'
        verbose_name_plural = 'Información Básica Hosts'
        db_table = 'host_info_basica'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.titulo_perfil}"


class FotoGaleriaHost(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fotos_galeria')
    
    imagen = models.ImageField(upload_to='hosts/galeria/', verbose_name='Imagen')
    titulo = models.CharField(max_length=100, blank=True, verbose_name='Título')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    orden = models.PositiveIntegerField(default=0, verbose_name='Orden')
    
    es_foto_principal = models.BooleanField(default=False, verbose_name='Foto principal')
    
    fecha_subida = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Foto Galería'
        verbose_name_plural = 'Fotos Galería'
        db_table = 'host_foto_galeria'
        ordering = ['orden', '-fecha_subida']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - Foto {self.id}"


class MascotaHost(models.Model):
    TAMANO_CHOICES = [
        ('pequeno', 'Pequeño (0-10kg)'),
        ('mediano', 'Mediano (11-25kg)'),
        ('grande', 'Grande (26-40kg)'),
        ('gigante', 'Gigante (41kg+)')
    ]
    
    TIPO_CHOICES = [
        ('perro', 'Perro'),
        ('gato', 'Gato'),
        ('otro', 'Otro')
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mascotas_host')
    
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, verbose_name='Tipo')
    raza = models.CharField(max_length=100, blank=True, verbose_name='Raza')
    edad = models.PositiveIntegerField(validators=[MinValueValidator(0), MaxValueValidator(30)], verbose_name='Edad (años)')
    tamano = models.CharField(max_length=20, choices=TAMANO_CHOICES, verbose_name='Tamaño')
    peso = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)], verbose_name='Peso (kg)')
    
    foto = models.ImageField(upload_to='hosts/mascotas/', blank=True, verbose_name='Foto')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    
    es_sociable_perros = models.BooleanField(default=True, verbose_name='Sociable con perros')
    es_sociable_gatos = models.BooleanField(default=True, verbose_name='Sociable con gatos')
    es_sociable_ninos = models.BooleanField(default=True, verbose_name='Sociable con niños')
    
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Mascota del Host'
        verbose_name_plural = 'Mascotas del Host'
        db_table = 'host_mascota'
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.user.get_full_name()})"


class DisponibilidadHost(models.Model):
    """Modelo para gestionar las fechas bloqueadas del host"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fechas_bloqueadas')
    fecha = models.DateField(verbose_name='Fecha bloqueada')
    motivo = models.CharField(max_length=200, blank=True, verbose_name='Motivo del bloqueo')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Disponibilidad Host'
        verbose_name_plural = 'Disponibilidad Hosts'
        db_table = 'host_disponibilidad'
        unique_together = ['user', 'fecha']
        ordering = ['fecha']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.fecha}"
