# -*- coding: utf-8 -*-
"""
Crea cuidadores (SuperAmigos) de demostración, activos y aprobados, con perfil,
servicios configurados, mascotas y fotos reales descargadas. Idempotente:
si el email ya existe, omite ese cuidador.

Uso:  python manage.py seed_cuidadores
"""
import unicodedata
import urllib.request
from datetime import time as dtime

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

User = get_user_model()

PASSWORD = 'Cuidador2026@@'

# ── Comunas del sector oriente de Santiago (coordenadas aproximadas) ──
COMUNAS = {
    'Las Condes':   (-33.4085, -70.5674),
    'Vitacura':     (-33.3899, -70.5750),
    'Lo Barnechea': (-33.3510, -70.5180),
    'Providencia':  (-33.4269, -70.6100),
    'La Reina':     (-33.4450, -70.5380),
}

# ── 15 cuidadores (3 por comuna), servicios dinámicos ──
CUIDADORES = [
    # Las Condes
    dict(nombre='Martín',    apellido='Fuentes',   g='men',   pid=32, comuna='Las Condes',
         exp=6, titulo='Amante de los perros en Las Condes',
         desc='Ingeniero que trabaja desde casa. Tengo patio cercado y disponibilidad total para cuidar a tu mascota como parte de la familia.',
         servicios=['hospedaje', 'paseos', 'guarderia'],
         mascotas=[dict(n='Toby', t='perro', raza='Labrador', edad=4, tam='grande', peso=30, dog=10),
                   dict(n='Luna', t='gato', raza='Doméstico', edad=3, tam='pequeno', peso=4, dog=None)]),
    dict(nombre='Valentina', apellido='Rojas',     g='women', pid=44, comuna='Las Condes',
         exp=4, titulo='Cuidado cariñoso en tu hogar',
         desc='Estudiante de veterinaria. Me encanta cuidar mascotas en su propio entorno para que se sientan seguras y tranquilas.',
         servicios=['cuidado_casa', 'visitas'],
         mascotas=[dict(n='Coco', t='perro', raza='Poodle', edad=2, tam='pequeno', peso=6, dog=11)]),
    dict(nombre='Sebastián', apellido='Muñoz',     g='men',   pid=51, comuna='Las Condes',
         exp=8, titulo='Paseos y entrenamiento profesional',
         desc='Adiestrador canino certificado. Ofrezco paseos energéticos y sesiones de entrenamiento positivo para todo tipo de perros.',
         servicios=['paseos', 'entrenamiento'],
         mascotas=[dict(n='Rocco', t='perro', raza='Pastor Alemán', edad=5, tam='grande', peso=34, dog=12)]),
    # Vitacura
    dict(nombre='Isidora',   apellido='Larraín',   g='women', pid=65, comuna='Vitacura',
         exp=7, titulo='Guardería diurna con jardín',
         desc='Tengo una casa amplia con jardín en Vitacura. Tus mascotas pasarán el día jugando y bien cuidadas mientras trabajas.',
         servicios=['hospedaje', 'guarderia'],
         mascotas=[dict(n='Maple', t='perro', raza='Golden Retriever', edad=3, tam='grande', peso=28, dog=13)]),
    dict(nombre='Tomás',     apellido='Errázuriz', g='men',   pid=68, comuna='Vitacura',
         exp=9, titulo='Cuidador integral en Vitacura',
         desc='Más de 9 años cuidando mascotas de vecinos y amigos. Hospedaje, cuidado en casa y paseos con total responsabilidad.',
         servicios=['hospedaje', 'cuidado_casa', 'paseos'],
         mascotas=[dict(n='Simba', t='gato', raza='Naranjo', edad=2, tam='pequeno', peso=5, dog=None),
                   dict(n='Zeus',  t='perro', raza='Beagle', edad=4, tam='mediano', peso=14, dog=14)]),
    dict(nombre='Josefa',    apellido='Vial',      g='women', pid=71, comuna='Vitacura',
         exp=3, titulo='Visitas y paseos de confianza',
         desc='Amante de los animales, puntual y cariñosa. Hago visitas para alimentar, jugar y sacar a pasear a tu regalón.',
         servicios=['visitas', 'paseos'],
         mascotas=[dict(n='Nina', t='perro', raza='Quiltro', edad=6, tam='mediano', peso=16, dog=15)]),
    # Lo Barnechea
    dict(nombre='Benjamín',  apellido='Undurraga', g='men',   pid=75, comuna='Lo Barnechea',
         exp=10, titulo='Hospedaje campestre en Lo Barnechea',
         desc='Casa con gran terreno cercado, ideal para perros activos. Ofrezco hospedaje y entrenamiento en un ambiente natural.',
         servicios=['hospedaje', 'entrenamiento'],
         mascotas=[dict(n='Thor', t='perro', raza='Husky Siberiano', edad=3, tam='grande', peso=27, dog=16)]),
    dict(nombre='Antonia',   apellido='Echeñique', g='women', pid=79, comuna='Lo Barnechea',
         exp=5, titulo='Guardería y paseos activos',
         desc='Me dedico full time a las mascotas. Guardería con juegos y paseos diarios por los cerros de Lo Barnechea.',
         servicios=['guarderia', 'paseos'],
         mascotas=[dict(n='Kira', t='perro', raza='Border Collie', edad=2, tam='mediano', peso=18, dog=17)]),
    dict(nombre='Vicente',   apellido='Correa',    g='men',   pid=83, comuna='Lo Barnechea',
         exp=6, titulo='Cuidado en casa y visitas',
         desc='Responsable y detallista. Cuido tu mascota en tu hogar y realizo visitas con reportes de fotos cada día.',
         servicios=['cuidado_casa', 'visitas', 'paseos'],
         mascotas=[dict(n='Pelusa', t='gato', raza='Siamés', edad=4, tam='pequeno', peso=4, dog=None)]),
    # Providencia
    dict(nombre='Catalina',  apellido='Soto',      g='women', pid=85, comuna='Providencia',
         exp=4, titulo='Paseos y visitas en Providencia',
         desc='Vivo en pleno Providencia y conozco todos los parques. Paseos seguros y visitas puntuales para tu compañero.',
         servicios=['paseos', 'visitas'],
         mascotas=[dict(n='Bruno', t='perro', raza='Bulldog Francés', edad=3, tam='pequeno', peso=9, dog=18)]),
    dict(nombre='Matías',    apellido='Herrera',   g='men',   pid=90, comuna='Providencia',
         exp=7, titulo='Hospedaje y guardería céntrica',
         desc='Departamento pet-friendly con terraza. Hospedaje, guardería y paseos para mascotas pequeñas y medianas.',
         servicios=['hospedaje', 'guarderia', 'paseos'],
         mascotas=[dict(n='Dexter', t='perro', raza='Dachshund', edad=5, tam='pequeno', peso=8, dog=19)]),
    dict(nombre='Fernanda',  apellido='Castro',    g='women', pid=91, comuna='Providencia',
         exp=8, titulo='Cuidado en casa y entrenamiento',
         desc='Educadora canina. Cuido en tu hogar y refuerzo conductas positivas con paciencia y método.',
         servicios=['cuidado_casa', 'entrenamiento'],
         mascotas=[dict(n='Frida', t='perro', raza='Schnauzer', edad=4, tam='mediano', peso=12, dog=20)]),
    # La Reina
    dict(nombre='Diego',     apellido='Morales',   g='men',   pid=92, comuna='La Reina',
         exp=5, titulo='Paseos, visitas y guardería',
         desc='Deportista amante de los perros. Paseos largos por La Reina, visitas y guardería con mucho cariño.',
         servicios=['paseos', 'visitas', 'guarderia'],
         mascotas=[dict(n='Otto', t='perro', raza='Boxer', edad=3, tam='grande', peso=29, dog=21)]),
    dict(nombre='Camila',    apellido='Tapia',     g='women', pid=94, comuna='La Reina',
         exp=6, titulo='Hospedaje hogareño en La Reina',
         desc='Casa tranquila con patio. Recibo a tu mascota como una más de la familia, con paseos y mucho amor.',
         servicios=['hospedaje', 'cuidado_casa'],
         mascotas=[dict(n='Mango', t='perro', raza='Cocker Spaniel', edad=2, tam='mediano', peso=13, dog=22),
                   dict(n='Miel',  t='gato', raza='Doméstico', edad=1, tam='pequeno', peso=3, dog=None)]),
    dict(nombre='Joaquín',   apellido='Reyes',     g='men',   pid=97, comuna='La Reina',
         exp=9, titulo='Entrenamiento y paseos profesionales',
         desc='Instructor canino con enfoque en obediencia y socialización. Paseos estructurados y entrenamiento a domicilio.',
         servicios=['entrenamiento', 'paseos'],
         mascotas=[dict(n='Rex', t='perro', raza='Rottweiler', edad=4, tam='grande', peso=38, dog=23)]),
]


def sin_acentos(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def bajar(url):
    """Descarga bytes de una imagen; retorna None si falla."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (ABCPet seeder)'})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
            return data if data and len(data) > 500 else None
    except Exception as e:
        print(f'   ! no se pudo descargar {url}: {e}')
        return None


class Command(BaseCommand):
    help = 'Crea 15 cuidadores de demo (sector oriente de Santiago) con perfil, servicios, mascotas y fotos.'

    def handle(self, *args, **opts):
        from abcpet_app.models import UserProfile
        from abcpet_app.host_registration.models import (
            ProgresoRegistroHost, InformacionBasicaHost, FotoGaleriaHost, MascotaHost,
            ConfiguracionHospedaje, ConfiguracionCuidadoCasa, ConfiguracionVisitas,
            ConfiguracionGuarderia, ConfiguracionPaseos, ConfiguracionEntrenamiento,
        )

        creados, omitidos = 0, 0

        for idx, c in enumerate(CUIDADORES):
            email = f"{sin_acentos(c['nombre']).lower()}.{sin_acentos(c['apellido']).lower()}@abcpet.cl"
            if User.objects.filter(email__iexact=email).exists():
                self.stdout.write(f"= {email} ya existe, se omite")
                omitidos += 1
                continue

            base_lat, base_lng = COMUNAS[c['comuna']]
            # offset determinístico por índice para separar los pines en el mapa
            off = (idx % 3 - 1) * 0.004
            lat = round(base_lat + off, 7)
            lng = round(base_lng + ((idx % 5) - 2) * 0.004, 7)

            try:
                with transaction.atomic():
                    u = User.objects.create_user(
                        username=email, email=email, password=PASSWORD,
                        first_name=c['nombre'], last_name=c['apellido'],
                        is_active=True,
                    )
                    if hasattr(u, 'is_confirmed'):
                        u.is_confirmed = True
                        u.save(update_fields=['is_confirmed'])

                    UserProfile.objects.update_or_create(
                        user=u,
                        defaults=dict(
                            comuna=c['comuna'], region='Región Metropolitana',
                            calle_numero=f"Av. {c['comuna']} {1000 + idx * 37}",
                            country='Chile', latitude=lat, longitude=lng,
                        ),
                    )

                    ProgresoRegistroHost.objects.update_or_create(
                        user=u,
                        defaults=dict(
                            estado_actual='aprobado',
                            servicio_hospedaje='hospedaje' in c['servicios'],
                            servicio_cuidado_casa='cuidado_casa' in c['servicios'],
                            servicio_visitas='visitas' in c['servicios'],
                            servicio_guarderia='guarderia' in c['servicios'],
                            servicio_paseos='paseos' in c['servicios'],
                            servicio_entrenamiento='entrenamiento' in c['servicios'],
                            servicios_completado=True, configuracion_completado=True,
                            perfil_basico_completado=True, fotos_completado=True,
                            mascotas_completado=True, testimonios_completado=True,
                            verificacion_completado=True,
                            fecha_envio=timezone.now(), fecha_aprobacion=timezone.now(),
                        ),
                    )

                    InformacionBasicaHost.objects.update_or_create(
                        user=u,
                        defaults=dict(
                            titulo_perfil=c['titulo'], descripcion=c['desc'],
                            direccion=f"Av. {c['comuna']} {1000 + idx * 37}",
                            comuna=c['comuna'], region='Región Metropolitana',
                            latitude=lat, longitude=lng,
                            telefono=f"+569{7000000 + idx * 111111}",
                            telefono_emergencia=f"+569{6000000 + idx * 121212}",
                            contacto_emergencia_nombre='Contacto de emergencia',
                            anos_experiencia=c['exp'],
                            disponible_fines_semana=True, disponible_festivos=True,
                        ),
                    )

                    # Configuración por servicio (tarifas con algo de variación)
                    v = idx * 500
                    if 'hospedaje' in c['servicios']:
                        ConfiguracionHospedaje.objects.update_or_create(
                            user=u, defaults=dict(tarifa_base_noche=25000 + v, acepta_gatos=True,
                                                  tiene_jardin_patio=True, jardin_cercado=True))
                    if 'cuidado_casa' in c['servicios']:
                        ConfiguracionCuidadoCasa.objects.update_or_create(
                            user=u, defaults=dict(tarifa_base_noche=22000 + v, acepta_gatos=True))
                    if 'visitas' in c['servicios']:
                        ConfiguracionVisitas.objects.update_or_create(
                            user=u, defaults=dict(tarifa_por_visita=12000 + v // 2))
                    if 'guarderia' in c['servicios']:
                        ConfiguracionGuarderia.objects.update_or_create(
                            user=u, defaults=dict(tarifa_base_dia=20000 + v,
                                                  horario_inicio=dtime(8, 0), horario_fin=dtime(19, 0)))
                    if 'paseos' in c['servicios']:
                        ConfiguracionPaseos.objects.update_or_create(
                            user=u, defaults=dict(tarifa_base_paseo=9000 + v // 3))
                    if 'entrenamiento' in c['servicios']:
                        ConfiguracionEntrenamiento.objects.update_or_create(
                            user=u, defaults=dict(tarifa_base_sesion=30000 + v, anos_experiencia=c['exp']))

                    # Foto de perfil (retrato)
                    img = bajar(f"https://randomuser.me/api/portraits/{c['g']}/{c['pid']}.jpg")
                    if img:
                        foto = FotoGaleriaHost(user=u, es_foto_principal=True, orden=0,
                                               titulo='Foto de perfil')
                        foto.imagen.save(f"{sin_acentos(c['nombre']).lower()}_perfil.jpg",
                                         ContentFile(img), save=True)

                    # Mascotas del cuidador
                    for j, m in enumerate(c['mascotas']):
                        mh = MascotaHost(
                            user=u, nombre=m['n'], tipo=m['t'], raza=m['raza'],
                            edad=m['edad'], tamano=m['tam'], peso=m['peso'],
                            descripcion=f"{m['n']} es muy sociable y cariñoso/a.",
                            es_sociable_perros=True, es_sociable_gatos=True, es_sociable_ninos=True,
                        )
                        if m['t'] == 'perro' and m.get('dog') is not None:
                            pimg = bajar(f"https://placedog.net/500/500?id={m['dog']}")
                        else:
                            pimg = bajar("https://cataas.com/cat?width=500&height=500")
                        if pimg:
                            mh.foto.save(f"{sin_acentos(m['n']).lower()}_{u.id}.jpg",
                                         ContentFile(pimg), save=False)
                        mh.save()

                creados += 1
                self.stdout.write(self.style.SUCCESS(
                    f"+ {c['nombre']} {c['apellido']} ({c['comuna']}) -> {email} [{', '.join(c['servicios'])}]"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"x Error creando {email}: {e}"))

        self.stdout.write(self.style.SUCCESS(
            f"\nListo. Creados: {creados} · Omitidos: {omitidos} · Password: {PASSWORD}"))
