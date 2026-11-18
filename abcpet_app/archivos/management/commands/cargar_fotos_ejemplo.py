"""
Carga en el almacenamiento de Kilby los retratos y portadas de los perfiles, y marca los 15
SuperAmigos de demostración como "Perfil de ejemplo".

Idempotente. Con --si-faltan solo completa lo que falta (útil en el pre-deploy).
Uso:  python manage.py cargar_fotos_ejemplo [--si-faltan]
"""
import unicodedata
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand

ASSETS = Path(__file__).resolve().parents[3] / 'seed_assets' / 'ejemplos'

# nombre completo -> (retrato o None, portada, es_ejemplo)
PERFILES = {
    'jose miguel castillo': (None, '3.jpg', False),
    'cristhian jamasmie': (None, '6.jpg', False),
    'martin fuentes': ('martin.fuentes.jpg', '27.jpg', True),
    'valentina rojas': ('valentina.rojas.jpg', '28.jpg', True),
    'sebastian munoz': ('sebastian.munoz.jpg', '29.jpg', True),
    'isidora larrain': ('isidora.larrain.jpg', '30.jpg', True),
    'tomas errazuriz': ('tomas.errazuriz.jpg', '31.jpg', True),
    'josefa vial': ('josefa.vial.jpg', '32.jpg', True),
    'benjamin undurraga': ('benjamin.undurraga.jpg', '33.jpg', True),
    'antonia echenique': ('antonia.echenique.jpg', '34.jpg', True),
    'vicente correa': ('vicente.correa.jpg', '35.jpg', True),
    'catalina soto': ('catalina.soto.jpg', '36.jpg', True),
    'matias herrera': ('matias.herrera.jpg', '37.jpg', True),
    'fernanda castro': ('fernanda.castro.jpg', '38.jpg', True),
    'diego morales': ('diego.morales.jpg', '39.jpg', True),
    'camila tapia': ('camila.tapia.jpg', '40.jpg', True),
    'joaquin reyes': ('joaquin.reyes.jpg', '41.jpg', True),
}


def normalizar(s):
    s = unicodedata.normalize('NFD', (s or '').lower())
    return ' '.join(''.join(c for c in s if unicodedata.category(c) != 'Mn').split())


class Command(BaseCommand):
    help = 'Carga retratos y portadas en Kilby y marca los perfiles de ejemplo.'

    def add_arguments(self, parser):
        parser.add_argument('--si-faltan', action='store_true', help='Solo completa lo que falta.')

    def handle(self, *args, **opts):
        from abcpet_app.archivos.models import PerfilPublicoExtra
        from abcpet_app.host_registration.models import FotoGaleriaHost, ProgresoRegistroHost

        solo_faltantes = opts['si_faltan']
        hechos = 0
        for p in ProgresoRegistroHost.objects.filter(estado_actual='aprobado').select_related('user'):
            conf = PERFILES.get(normalizar(p.user.get_full_name()))
            if not conf:
                continue
            retrato, portada, ejemplo = conf
            extra, _ = PerfilPublicoExtra.objects.get_or_create(user=p.user)
            cambios = []
            if extra.es_ejemplo != ejemplo:
                extra.es_ejemplo = ejemplo
                cambios.append('ejemplo' if ejemplo else 'real')

            if portada and (not solo_faltantes or not extra.portada or not default_storage.exists(extra.portada.name)):
                extra.portada.save(f'{p.user_id}-{portada}', ContentFile((ASSETS / 'portadas' / portada).read_bytes()), save=False)
                cambios.append('portada')
            extra.save()

            # Retrato: solo para perfiles de ejemplo; los reales usan la foto que suban ellos.
            if retrato and ejemplo:
                principal = FotoGaleriaHost.objects.filter(user=p.user, es_foto_principal=True).first()
                if not solo_faltantes or principal is None or not default_storage.exists(principal.imagen.name):
                    FotoGaleriaHost.objects.filter(user=p.user).delete()
                    foto = FotoGaleriaHost(user=p.user, es_foto_principal=True, orden=0, titulo='Foto de perfil')
                    foto.imagen.save(retrato, ContentFile((ASSETS / 'retratos' / retrato).read_bytes()), save=True)
                    cambios.append('retrato')

            if cambios:
                hechos += 1
                self.stdout.write(f'+ {p.user.get_full_name()}: {", ".join(cambios)}')
        self.stdout.write(self.style.SUCCESS(f'Listo. Perfiles actualizados: {hechos}'))
