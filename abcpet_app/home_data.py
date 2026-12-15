"""
Datos públicos de SuperAmigos (cuidadores aprobados) para el home, el mapa y la búsqueda con IA.

Todo lo que sale de aquí es información que ya es pública en el sitio: nombre, comuna,
servicios, precios, experiencia, fotos de galería y una ubicación APROXIMADA.
"""
import hashlib
import random

from django.conf import settings

SERVICIOS = [
    # (tipo, nombre, icono font-awesome, flag en ProgresoRegistroHost, modelo, campo tarifa, unidad)
    ('hospedaje', 'Hospedaje', 'fa-house-chimney-window', 'servicio_hospedaje', 'ConfiguracionHospedaje', 'tarifa_base_noche', 'noche'),
    ('cuidado_casa', 'Cuidado en casa', 'fa-house-user', 'servicio_cuidado_casa', 'ConfiguracionCuidadoCasa', 'tarifa_base_noche', 'noche'),
    ('visitas', 'Visitas', 'fa-door-open', 'servicio_visitas', 'ConfiguracionVisitas', 'tarifa_por_visita', 'visita'),
    ('guarderia', 'Guardería', 'fa-sun', 'servicio_guarderia', 'ConfiguracionGuarderia', 'tarifa_base_dia', 'día'),
    ('paseos', 'Paseos', 'fa-person-walking', 'servicio_paseos', 'ConfiguracionPaseos', 'tarifa_base_paseo', 'paseo'),
    ('entrenamiento', 'Entrenamiento', 'fa-graduation-cap', 'servicio_entrenamiento', 'ConfiguracionEntrenamiento', 'tarifa_base_sesion', 'sesión'),
]
SERVICIO_NOMBRE = {s[0]: s[1] for s in SERVICIOS}

# Centro aproximado de cada comuna, para cuidadores sin coordenadas.
CENTROIDES = {
    'las condes': (-33.4085, -70.5676), 'vitacura': (-33.3897, -70.5766),
    'lo barnechea': (-33.3515, -70.5175), 'providencia': (-33.4314, -70.6093),
    'ñuñoa': (-33.4569, -70.5966), 'la reina': (-33.4449, -70.5405),
    'maipú': (-33.5110, -70.7580), 'santiago': (-33.4489, -70.6693),
    'peñalolén': (-33.4858, -70.5329), 'la florida': (-33.5226, -70.5986),
    'macul': (-33.4847, -70.5994), 'san miguel': (-33.4969, -70.6517),
}
CENTRO_SANTIAGO = (-33.4489, -70.6693)


def _offset_privado(user_id):
    """Desplazamiento estable de ~200-500 m. Estable para que no se pueda promediar
    entre visitas, y derivado de SECRET_KEY para que no se pueda calcular desde el id."""
    seed = hashlib.sha256(f"{settings.SECRET_KEY}:mapa:{user_id}".encode()).hexdigest()
    rnd = random.Random(int(seed[:16], 16))
    return (rnd.uniform(0.002, 0.005) * rnd.choice([-1, 1]),
            rnd.uniform(0.002, 0.005) * rnd.choice([-1, 1]))


def _coordenadas(info, user_id):
    d_lat, d_lng = _offset_privado(user_id)
    if info.latitude and info.longitude:
        return float(info.latitude) + d_lat, float(info.longitude) + d_lng, True
    base = CENTROIDES.get((info.comuna or '').strip().lower(), CENTRO_SANTIAGO)
    return base[0] + d_lat * 1.6, base[1] + d_lng * 1.6, False


def _recortar(texto, n):
    texto = (texto or '').strip()
    return texto if len(texto) <= n else texto[:n].rstrip() + '…'


def construir_superamigos(comuna='', servicio='', precio_min='', precio_max=''):
    """Lista de SuperAmigos aprobados, ordenada por user_id, con 9 consultas en total."""
    from abcpet_app.host_registration import models as hm

    progresos = list(
        hm.ProgresoRegistroHost.objects.filter(estado_actual='aprobado')
        .select_related('user').order_by('user_id')
    )
    ids = [p.user_id for p in progresos]
    infos = {i.user_id: i for i in hm.InformacionBasicaHost.objects.filter(user_id__in=ids)}

    fotos = {}
    for f in hm.FotoGaleriaHost.objects.filter(user_id__in=ids).order_by('-es_foto_principal', 'orden', '-fecha_subida'):
        fotos.setdefault(f.user_id, []).append(f)

    extras = {}
    try:
        from abcpet_app.archivos.models import PerfilPublicoExtra
        extras = {e.user_id: e for e in PerfilPublicoExtra.objects.filter(user_id__in=ids)}
    except Exception:  # la app de archivos aún sin migrar
        extras = {}

    certificados = set(hm.VerificacionHost.objects.filter(user_id__in=ids, hogar_certificado_veterinaria=True)
                       .values_list('user_id', flat=True))

    configs = {}
    for tipo, _n, _i, _flag, modelo, _campo, _u in SERVICIOS:
        configs[tipo] = {c.user_id: c for c in getattr(hm, modelo).objects.filter(user_id__in=ids)}

    resultados = []
    for p in progresos:
        info = infos.get(p.user_id)
        if not info:
            continue
        if comuna and (info.comuna or '').strip().lower() != comuna.strip().lower():
            continue

        servicios = []
        for tipo, nombre, icono, flag, _modelo, campo, unidad in SERVICIOS:
            cfg = configs[tipo].get(p.user_id)
            if getattr(p, flag) and cfg is not None:
                servicios.append({'tipo': tipo, 'nombre': nombre, 'icono': icono,
                                  'precio': float(getattr(cfg, campo)), 'unidad': unidad,
                                  'icon': icono})
        if servicio and not any(s['tipo'] == servicio for s in servicios):
            continue
        precio_desde = min((s['precio'] for s in servicios), default=None)
        try:
            if precio_desde is not None and precio_min and precio_desde < float(precio_min):
                continue
            if precio_desde is not None and precio_max and precio_desde > float(precio_max):
                continue
        except ValueError:
            pass

        hosp = configs['hospedaje'].get(p.user_id)
        paseo = configs['paseos'].get(p.user_id)
        tamanos = set()
        for cfg in (hosp, paseo):
            if cfg is None:
                continue
            for t in ('pequeno', 'mediano', 'grande', 'gigante'):
                if getattr(cfg, f'tamano_aceptado_{t}', False):
                    tamanos.add(t)

        lat, lng, exacta = _coordenadas(info, p.user_id)
        galeria = [f.imagen.url for f in fotos.get(p.user_id, [])[:5] if f.imagen]
        nombre = p.user.get_full_name().strip() or 'Cuidador ABCPet'

        resultados.append({
            'user_id': p.user_id,
            'nombre': nombre,
            'nombre_corto': nombre.split(' ')[0].title(),
            'titulo': info.titulo_perfil,
            'descripcion': _recortar(info.descripcion, 150),
            'comuna': info.comuna,
            'region': info.region,
            'anos_experiencia': info.anos_experiencia,
            'foto_url': galeria[0] if galeria else None,
            'foto_perfil_url': galeria[0] if galeria else None,
            'fotos': galeria,
            'servicios': servicios,
            'precio_desde': precio_desde,
            'latitude': lat,
            'longitude': lng,
            'ubicacion_aprox_comuna': not exacta,
            'acepta_gatos': bool(hosp and hosp.acepta_gatos),
            'acepta_cachorros': bool(hosp is None or hosp.acepta_cachorros),
            'tiene_jardin': bool(hosp and hosp.tiene_jardin_patio),
            'tamanos': sorted(tamanos, key=['pequeno', 'mediano', 'grande', 'gigante'].index),
            'fines_semana': info.disponible_fines_semana,
            'hogar_certificado': p.user_id in certificados,
            'es_ejemplo': bool(extras.get(p.user_id) and extras[p.user_id].es_ejemplo),
            'portada_url': (extras[p.user_id].portada.url
                            if extras.get(p.user_id) and extras[p.user_id].portada else None),
        })
    return resultados


def estadisticas(superamigos):
    comunas = {}
    servicios = {s[0]: 0 for s in SERVICIOS}
    for h in superamigos:
        comunas[h['comuna']] = comunas.get(h['comuna'], 0) + 1
        for s in h['servicios']:
            servicios[s['tipo']] += 1
    precios = [h['precio_desde'] for h in superamigos if h['precio_desde']]
    return {
        'total': len(superamigos),
        'verificados': sum(1 for h in superamigos if not h.get('es_ejemplo')),
        'ejemplos': sum(1 for h in superamigos if h.get('es_ejemplo')),
        'comunas': sorted(comunas.items(), key=lambda kv: (-kv[1], kv[0])),
        'total_comunas': len(comunas),
        'servicios': servicios,
        'precio_min': min(precios) if precios else None,
        'experiencia_total': sum(h['anos_experiencia'] or 0 for h in superamigos),
    }
