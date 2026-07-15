# -*- coding: utf-8 -*-
"""
Asigna las fotos reales (carpeta seed_assets/cuidadores) a los 15 cuidadores demo,
respetando el sexo. Reemplaza la foto principal existente. Idempotente.

Uso:  python manage.py asignar_fotos_cuidadores
"""
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

ASSETS = Path(__file__).resolve().parents[2] / 'seed_assets' / 'cuidadores'

# email -> archivo (coincidiendo el sexo)
MAPA = [
    # Hombres
    ('martin.fuentes@abcpet.cl',      'hombre1.jpg'),
    ('sebastian.munoz@abcpet.cl',     'hombre2.jpg'),
    ('tomas.errazuriz@abcpet.cl',     'hombre3.jpg'),
    ('benjamin.undurraga@abcpet.cl',  'hombre4.jpg'),
    ('vicente.correa@abcpet.cl',      'hombre5.jpg'),
    ('matias.herrera@abcpet.cl',      'hombre6.jpg'),
    ('diego.morales@abcpet.cl',       'hombre7.jpg'),
    ('joaquin.reyes@abcpet.cl',       'hombre2.jpg'),
    # Mujeres
    ('valentina.rojas@abcpet.cl',     'mujer1.jpg'),
    ('isidora.larrain@abcpet.cl',     'mujer2.jpg'),
    ('josefa.vial@abcpet.cl',         'mujer3.jpg'),
    ('antonia.echenique@abcpet.cl',   'mujer4.jpg'),
    ('catalina.soto@abcpet.cl',       'mujer5.jpg'),
    ('fernanda.castro@abcpet.cl',     'mujer6.jpg'),
    ('camila.tapia@abcpet.cl',        'mujer7.jpg'),
]


class Command(BaseCommand):
    help = 'Asigna fotos reales a los cuidadores demo (según sexo), reemplazando la foto principal.'

    def handle(self, *args, **opts):
        from abcpet_app.host_registration.models import FotoGaleriaHost

        ok, err = 0, 0
        for email, archivo in MAPA:
            u = User.objects.filter(email__iexact=email).first()
            if not u:
                self.stdout.write(self.style.WARNING(f"- {email}: usuario no existe, se omite"))
                continue
            ruta = ASSETS / archivo
            if not ruta.exists():
                self.stdout.write(self.style.ERROR(f"x {email}: falta el archivo {archivo}"))
                err += 1
                continue
            try:
                data = ruta.read_bytes()
                # borrar fotos previas del cuidador
                FotoGaleriaHost.objects.filter(user=u).delete()
                foto = FotoGaleriaHost(user=u, es_foto_principal=True, orden=0, titulo='Foto de perfil')
                foto.imagen.save(f"{email.split('@')[0]}.jpg", ContentFile(data), save=True)
                ok += 1
                self.stdout.write(self.style.SUCCESS(f"+ {email} <- {archivo}"))
            except Exception as e:
                err += 1
                self.stdout.write(self.style.ERROR(f"x {email}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"\nListo. Asignadas: {ok} · Errores: {err}"))
