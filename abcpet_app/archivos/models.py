from django.conf import settings
from django.db import models


class ArchivoMedia(models.Model):
    """Un archivo subido (foto, documento) guardado en la base de datos de Kilby.

    Vive en Postgres para que quede incluido en los respaldos continuos de la base y para que los
    deploys sigan sin cortes (un disco en el servicio obliga a detenerlo en cada deploy)."""
    nombre = models.CharField(max_length=255, unique=True, verbose_name='Ruta')
    contenido = models.BinaryField()
    tipo = models.CharField(max_length=100, blank=True, verbose_name='Tipo MIME')
    tamano = models.PositiveIntegerField(default=0, verbose_name='Tamaño (bytes)')
    sha256 = models.CharField(max_length=64, blank=True)
    subido_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='archivos_subidos')
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'media_archivo'
        verbose_name = 'Archivo'
        verbose_name_plural = 'Archivos'

    def __str__(self):
        return self.nombre


class PerfilPublicoExtra(models.Model):
    """Datos extra del perfil público de un SuperAmigo: portada (banner) y si es un perfil de ejemplo."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil_extra')
    es_ejemplo = models.BooleanField(
        default=False, verbose_name='Perfil de ejemplo',
        help_text='Perfil de demostración: se muestra con la etiqueta "Perfil de ejemplo" y no recibe reservas.')
    portada = models.ImageField(upload_to='portadas/', blank=True, verbose_name='Portada')

    class Meta:
        db_table = 'perfil_publico_extra'
        verbose_name = 'Perfil público (extra)'
        verbose_name_plural = 'Perfiles públicos (extra)'

    def __str__(self):
        return f'{self.user} · {"ejemplo" if self.es_ejemplo else "real"}'
