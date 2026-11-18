"""Almacenamiento de archivos subidos dentro de la base de datos de Kilby (ver ArchivoMedia)."""
import hashlib
import io
import mimetypes
import posixpath

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
from django.utils.encoding import filepath_to_uri

# Fotos públicas: se reducen si vienen enormes (cámaras de celular de 12 MP pesan 4-6 MB).
PREFIJOS_PUBLICOS = (
    'hosts/galeria/', 'hosts/mascotas/', 'profile_pictures/', 'mascota_photos/', 'portadas/', 'blog/portadas/',
    'testimonios/avatars/', 'album_host_images', 'host_images', 'host_gallery/', 'host_pets/', 'fotos_album_host',
    'fotos_casa', 'fotos_perfil',
)
LADO_MAXIMO = 1800


def es_publico(nombre):
    return nombre.startswith(PREFIJOS_PUBLICOS)


def _optimizar(nombre, datos):
    """Reduce fotos públicas muy grandes manteniendo el formato. Si algo falla, guarda el original."""
    ext = posixpath.splitext(nombre)[1].lower()
    if not es_publico(nombre) or ext not in ('.jpg', '.jpeg', '.png', '.webp'):
        return datos
    try:
        from PIL import Image, ImageOps
        im = Image.open(io.BytesIO(datos))
        if max(im.size) <= LADO_MAXIMO and len(datos) <= 900 * 1024:
            return datos
        im = ImageOps.exif_transpose(im)
        im.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
        out = io.BytesIO()
        if ext in ('.jpg', '.jpeg'):
            im.convert('RGB').save(out, 'JPEG', quality=84, optimize=True, progressive=True)
        elif ext == '.webp':
            im.save(out, 'WEBP', quality=84)
        else:
            im.save(out, 'PNG', optimize=True)
        nuevo = out.getvalue()
        return nuevo if len(nuevo) < len(datos) else datos
    except Exception:
        return datos


@deconstructible
class AlmacenamientoKilby(Storage):

    def _modelo(self):
        from .models import ArchivoMedia
        return ArchivoMedia

    def _open(self, name, mode='rb'):
        obj = self._modelo().objects.filter(nombre=name).only('contenido').first()
        if obj is None:
            raise FileNotFoundError(name)
        return ContentFile(bytes(obj.contenido), name=name)

    def _save(self, name, content):
        if hasattr(content, 'seek'):
            try:
                content.seek(0)
            except Exception:
                pass
        datos = content.read()
        if isinstance(datos, str):
            datos = datos.encode('utf-8')
        datos = _optimizar(name, datos)
        from .usuario_actual import usuario_actual
        user = usuario_actual()
        self._modelo().objects.update_or_create(nombre=name, defaults={
            'contenido': datos,
            'tipo': mimetypes.guess_type(name)[0] or 'application/octet-stream',
            'tamano': len(datos),
            'sha256': hashlib.sha256(datos).hexdigest(),
            'subido_por': user,
        })
        return name

    def exists(self, name):
        return self._modelo().objects.filter(nombre=name).exists()

    def delete(self, name):
        self._modelo().objects.filter(nombre=name).delete()

    def size(self, name):
        obj = self._modelo().objects.filter(nombre=name).only('tamano').first()
        if obj is None:
            raise FileNotFoundError(name)
        return obj.tamano

    def url(self, name):
        return settings.MEDIA_URL.rstrip('/') + '/' + filepath_to_uri(name)

    def listdir(self, path):
        path = path.rstrip('/') + '/' if path else ''
        dirs, files = set(), []
        for nombre in self._modelo().objects.filter(nombre__startswith=path).values_list('nombre', flat=True):
            resto = nombre[len(path):]
            if '/' in resto:
                dirs.add(resto.split('/', 1)[0])
            else:
                files.append(resto)
        return sorted(dirs), sorted(files)

    def get_modified_time(self, name):
        obj = self._modelo().objects.filter(nombre=name).only('actualizado').first()
        if obj is None:
            raise FileNotFoundError(name)
        return obj.actualizado

    def get_created_time(self, name):
        obj = self._modelo().objects.filter(nombre=name).only('creado').first()
        if obj is None:
            raise FileNotFoundError(name)
        return obj.creado
