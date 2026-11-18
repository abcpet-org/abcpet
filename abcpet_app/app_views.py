"""Panel del cliente y gestión de mascotas (rediseño)."""
import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .mascotas_forms import MAX_FOTOS, MascotaWizardForm, validar_fotos
from .models import Mascota, MascotaFoto, UserProfile, UserWallet

ACTIVAS = ('pendiente', 'confirmada_host', 'confirmada_cliente', 'aceptada')
SERVICIO_NOMBRE = {'hospedaje': 'Hospedaje', 'cuidado_casa': 'Cuidado en casa', 'guarderia': 'Guardería',
                   'paseos': 'Paseos', 'visitas': 'Visitas', 'entrenamiento': 'Entrenamiento'}
ESTADO = {'pendiente': ('Esperando respuesta', 'amber'), 'confirmada_host': ('Confirmada por el SuperAmigo', 'teal'),
          'confirmada_cliente': ('Confirmada por ti', 'teal'), 'aceptada': ('Aceptada', 'teal')}


def _destino_seguro(request, url):
    if url and url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return url
    return None


def _mascotas_con_foto(user):
    return (Mascota.objects.filter(user=user).order_by('id')
            .prefetch_related(Prefetch('mascotafoto_set', queryset=MascotaFoto.objects.order_by('id'))))


def _peso_txt(m):
    return f'{float(m.peso):g}'.replace('.', ',') if m.peso is not None else ''


def _foto(m):
    fotos = list(m.mascotafoto_set.all())
    f = next((x for x in fotos if x.imagen and x.imagen.name and not x.imagen.name.endswith('default.jpg')), None)
    return f.imagen.url if f else None


@login_required
def dashboard(request):
    user = request.user
    perfil, _ = UserProfile.objects.get_or_create(user=user)
    from .host_registration.models import SolicitudReserva
    hoy = datetime.date.today()

    mascotas = list(_mascotas_con_foto(user))
    for m in mascotas:
        m.foto_url = _foto(m)

    proximas = list(SolicitudReserva.objects.filter(cliente=user, estado__in=ACTIVAS, fecha_fin__gte=hoy)
                    .select_related('superamigo').order_by('fecha_inicio')[:3])
    for r in proximas:
        r.servicio_nombre = SERVICIO_NOMBRE.get(r.servicio_tipo, r.servicio_tipo.replace('_', ' ').capitalize())
        r.estado_txt, r.estado_color = ESTADO.get(r.estado, (r.get_estado_display(), 'ink'))
        r.dias_para = (r.fecha_inicio - hoy).days
    reservas_activas = SolicitudReserva.objects.filter(cliente=user, estado__in=ACTIVAS).count()
    tiene_reservas = SolicitudReserva.objects.filter(cliente=user).exists()

    wallet = UserWallet.objects.filter(user=user).first() or UserWallet.objects.create(user=user, balance=0)

    try:
        from .models import CedulaChilena
        cedula_ok = CedulaChilena.objects.filter(user=user, estado_verificacion='aprobado').exists()
    except Exception:
        cedula_ok = False
    pasos = [
        {'txt': 'Crea tu cuenta', 'ok': True, 'url': None, 'cta': ''},
        {'txt': 'Agrega a tu mascota', 'ok': bool(mascotas), 'url': reverse('mascota_crear'), 'cta': 'Agregar'},
        {'txt': 'Sube una foto de perfil', 'ok': bool(perfil.profile_picture), 'url': reverse('mi_perfil'), 'cta': 'Subir'},
        {'txt': 'Agrega tu teléfono y comuna', 'ok': bool(perfil.phone_number and perfil.comuna), 'url': reverse('mi_perfil'), 'cta': 'Completar'},
        {'txt': 'Verifica tu identidad', 'ok': cedula_ok, 'url': reverse('mi_perfil'), 'cta': 'Verificar'},
        {'txt': 'Haz tu primera reserva', 'ok': tiene_reservas, 'url': reverse('buscar_servicios'), 'cta': 'Buscar'},
    ]
    hechos = sum(p['ok'] for p in pasos)

    from .home_data import construir_superamigos
    todos = construir_superamigos()
    comuna = (perfil.comuna or '').strip().lower()
    recomendados = sorted(todos, key=lambda h: (h['comuna'].lower() != comuna, h.get('es_ejemplo', False),
                                                -(h['anos_experiencia'] or 0)))[:4]

    contexto = {
        'mascotas': mascotas,
        'proximas': proximas,
        'reservas_activas': reservas_activas,
        'saldo': wallet.balance,
        'pasos': pasos,
        'pasos_hechos': hechos,
        'progreso_pct': round(hechos * 100 / len(pasos)),
        'perfil_completo': hechos == len(pasos),
        'recomendados': recomendados,
        'show_welcome_modal': request.session.pop('show_welcome_modal', False),
        'hora': datetime.datetime.utcnow().hour - 3,  # Chile continental
    }
    return render(request, 'abcpet_app/app/dashboard.html', contexto)


# ---------------------------------------------------------------- mascotas
@login_required
def mis_mascotas(request):
    mascotas = list(_mascotas_con_foto(request.user))
    for m in mascotas:
        m.foto_url = _foto(m)
        m.peso_txt = _peso_txt(m)
    return render(request, 'abcpet_app/app/mascotas_lista.html', {'mascotas': mascotas})


def _datos(request):
    """Acepta el peso con coma decimal (12,5) como se escribe en Chile."""
    data = request.POST.copy()
    data['peso'] = (data.get('peso') or '').replace(',', '.').strip()
    return data


def _guardar(request, form, mascota=None):
    ya = mascota.mascotafoto_set.count() if mascota else 0
    fotos, error = validar_fotos(request.FILES.getlist('fotos'), ya)
    if error:
        form.add_error(None, error)
        return None
    m = form.save(commit=False)
    m.user = request.user
    m.save()
    for f in fotos:
        MascotaFoto.objects.create(mascota=m, imagen=f)
    return m


def _contexto_form(form, mascota=None, next_url=''):
    return {
        'form': form, 'mascota': mascota, 'next': next_url, 'max_fotos': MAX_FOTOS,
        'fotos': list(mascota.mascotafoto_set.order_by('id')) if mascota else [],
        'razas_perro': Mascota.get_razas_por_tipo('Perro')[1:],
        'razas_gato': Mascota.get_razas_por_tipo('Gato')[1:],
        'horarios': Mascota.HORARIO_ALIMENTACION_CHOICES, 'energias': Mascota.ENERGIA_CHOICES,
        'solo': Mascota.DEJAR_SOLO_CHOICES,
    }


@login_required
def mascota_crear(request):
    next_url = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST':
        form = MascotaWizardForm(_datos(request))
        if form.is_valid():
            m = _guardar(request, form)
            if m:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': True, 'mascota': {'id': m.id, 'nombre': m.nombre_mascota,
                                                                      'tipo': m.tipo_mascota, 'raza': m.raza}})
                messages.success(request, f'¡{m.nombre_mascota} ya es parte de ABCPet!')
                return redirect(_destino_seguro(request, next_url) or reverse('mascota_detalle', args=[m.id]))
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    else:
        form = MascotaWizardForm(initial={'nivel_energia': 'Medio', 'puede_dejar_solo': '2_4_horas',
                                          'horario_alimentacion': ['Manana', 'Noche'],
                                          'tipo_mascota': request.GET.get('tipo', '')})
    return render(request, 'abcpet_app/app/mascota_form.html', _contexto_form(form, None, next_url))


@login_required
def mascota_editar(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id, user=request.user)
    if request.method == 'POST':
        form = MascotaWizardForm(_datos(request), instance=mascota)
        if form.is_valid():
            m = _guardar(request, form, mascota)
            if m:
                messages.success(request, f'Guardamos los cambios de {m.nombre_mascota}.')
                return redirect('mascota_detalle', m.id)
    else:
        form = MascotaWizardForm(instance=mascota)
    return render(request, 'abcpet_app/app/mascota_form.html', _contexto_form(form, mascota))


@login_required
def mascota_detalle(request, mascota_id):
    m = get_object_or_404(_mascotas_con_foto(request.user), pk=mascota_id)
    fotos = [f for f in m.mascotafoto_set.all() if f.imagen and not f.imagen.name.endswith('default.jpg')]
    hoy = datetime.date.today()
    meses = (hoy.year - m.fecha_adopcion_nacimiento.year) * 12 + hoy.month - m.fecha_adopcion_nacimiento.month
    edad_txt = (f'{meses} mes{"es" if meses != 1 else ""}' if meses < 12
                else f'{meses // 12} año{"s" if meses // 12 != 1 else ""}')
    horarios = dict(Mascota.HORARIO_ALIMENTACION_CHOICES)
    from .host_registration.models import SolicitudReserva
    reservas = (SolicitudReserva.objects.filter(cliente=request.user, mascotas=m).select_related('superamigo')
                .order_by('-fecha_inicio')[:5])
    for r in reservas:
        r.servicio_nombre = SERVICIO_NOMBRE.get(r.servicio_tipo, r.servicio_tipo)
    m.peso_txt = _peso_txt(m)
    return render(request, 'abcpet_app/app/mascota_detalle.html', {
        'm': m, 'fotos': fotos, 'edad_txt': edad_txt, 'reservas': reservas,
        'horarios_txt': [str(horarios.get(h, h)) for h in (m.horario_alimentacion or [])],
        'solo_txt': dict(Mascota.DEJAR_SOLO_CHOICES).get(m.puede_dejar_solo, ''),
    })


@login_required
@require_POST
def mascota_eliminar(request, mascota_id):
    m = get_object_or_404(Mascota, pk=mascota_id, user=request.user)
    from .host_registration.models import SolicitudReserva
    if SolicitudReserva.objects.filter(mascotas=m, estado__in=ACTIVAS).exists():
        messages.error(request, f'{m.nombre_mascota} tiene una reserva activa. Cancélala o espera a que termine.')
        return redirect('mascota_detalle', m.id)
    nombre = m.nombre_mascota
    for f in m.mascotafoto_set.all():
        if f.imagen and not f.imagen.name.endswith('default.jpg'):
            f.imagen.delete(save=False)
    m.delete()
    messages.success(request, f'Eliminamos a {nombre}.')
    return redirect('mis_mascotas')


@login_required
@require_POST
def mascota_foto_eliminar(request, foto_id):
    f = get_object_or_404(MascotaFoto, pk=foto_id, mascota__user=request.user)
    mid = f.mascota_id
    if f.imagen and not f.imagen.name.endswith('default.jpg'):
        f.imagen.delete(save=False)
    f.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    messages.success(request, 'Foto eliminada.')
    return redirect('mascota_editar', mid)


# ---------------------------------------------------------------- rutas antiguas
@login_required
def legado_editar(request):
    mid = request.GET.get('mascota_id') or request.POST.get('mascota_id')
    return redirect('mascota_editar', mid) if mid and str(mid).isdigit() else redirect('mis_mascotas')


@login_required
def legado_detalle(request, mascota_id=None, nombre_mascota=None):
    return redirect('mascota_detalle', mascota_id) if mascota_id else redirect('mis_mascotas')


# ---------------------------------------------------------------- buscar servicios
@login_required
def buscar_servicios(request):
    """Buscador dentro del panel: IA + categorías + comuna + mapa, sin salir de la cuenta."""
    from .home_data import construir_superamigos, estadisticas
    perfil, _ = UserProfile.objects.get_or_create(user=request.user)
    superamigos = construir_superamigos()
    mascotas = [{'nombre': m.nombre_mascota, 'tipo': m.tipo_mascota, 'raza': m.raza, 'peso': _peso_txt(m)}
                for m in Mascota.objects.filter(user=request.user).order_by('id')[:4]]
    return render(request, 'abcpet_app/app/buscar.html', {
        'superamigos': superamigos,
        'stats': estadisticas(superamigos),
        'mis_mascotas_ia': mascotas,
        'mi_comuna': _comuna(perfil),
    })


def _comuna(perfil):
    c = (perfil.comuna or '').strip()
    return '' if c == 'Valor por Defecto' else c


# ---------------------------------------------------------------- reservas
FINALES = ('rechazada', 'cancelada', 'completada')
ESTADO_UI = {
    'pendiente': ('Esperando respuesta', 'amber', 'clock'),
    'confirmada_host': ('Lista para pagar', 'brand', 'credit-card'),
    'confirmada_cliente': ('En proceso', 'sky', 'hourglass'),
    'aceptada': ('Confirmada', 'teal', 'circle-check'),
    'completada': ('Completada', 'ink', 'flag'),
    'rechazada': ('No aceptada', 'mute', 'circle-x'),
    'cancelada': ('Cancelada', 'mute', 'ban'),
}


@login_required
def mis_reservas(request):
    from django.db.models import Count
    from .host_registration.models import (FotoGaleriaHost, InformacionBasicaHost, MensajeSolicitud,
                                           SolicitudReserva)
    user = request.user
    hoy = datetime.date.today()
    mascotas_qs = Mascota.objects.prefetch_related(Prefetch('mascotafoto_set', queryset=MascotaFoto.objects.order_by('id')))
    reservas = list(SolicitudReserva.objects.filter(cliente=user).select_related('superamigo')
                    .prefetch_related(Prefetch('mascotas', queryset=mascotas_qs)).order_by('-fecha_creacion'))

    ids = {r.superamigo_id for r in reservas}
    comunas = dict(InformacionBasicaHost.objects.filter(user_id__in=ids).values_list('user_id', 'comuna'))
    fotos = {}
    for f in FotoGaleriaHost.objects.filter(user_id__in=ids).order_by('-es_foto_principal', 'id'):
        if f.imagen and f.user_id not in fotos:
            fotos[f.user_id] = f.imagen.url
    no_leidos = dict(MensajeSolicitud.objects.filter(solicitud__cliente=user, leido=False).exclude(remitente=user)
                     .values('solicitud_id').annotate(c=Count('id')).values_list('solicitud_id', 'c'))

    for r in reservas:
        r.servicio_nombre = SERVICIO_NOMBRE.get(r.servicio_tipo, r.get_servicio_tipo_display())
        r.estado_txt, r.estado_tono, r.estado_icono = ESTADO_UI.get(r.estado, (r.get_estado_display(), 'mute', 'circle'))
        r.grupo = 'historial' if (r.estado in FINALES or r.fecha_fin < hoy) else 'activa'
        r.host_nombre = r.superamigo.get_full_name().strip() or 'SuperAmigo ABCPet'
        r.host_comuna = comunas.get(r.superamigo_id) or ''
        r.host_foto = fotos.get(r.superamigo_id)
        r.no_leidos = no_leidos.get(r.id, 0)
        r.dias = r.calcular_dias()
        r.dias_para = (r.fecha_inicio - hoy).days
        r.por_pagar = r.estado == 'confirmada_host'
        r.mascotas_ui = [{'nombre': m.nombre_mascota, 'foto': _foto(m), 'tipo': m.tipo_mascota} for m in r.mascotas.all()]

    # activas: la más próxima primero; historial: la más reciente primero
    reservas.sort(key=lambda r: (r.grupo != 'activa', r.fecha_inicio.toordinal() * (1 if r.grupo == 'activa' else -1)))
    activas = [r for r in reservas if r.grupo == 'activa']
    proxima = min((r for r in activas if r.estado in ACTIVAS and r.fecha_inicio >= hoy),
                  key=lambda r: r.fecha_inicio, default=None)
    return render(request, 'abcpet_app/app/reservas.html', {
        'reservas': reservas,
        'proxima': proxima,
        'n_activas': len(activas),
        'n_historial': len(reservas) - len(activas),
        'n_por_pagar': sum(1 for r in reservas if r.por_pagar and r.grupo == 'activa'),
        'n_no_leidos': sum(r.no_leidos for r in reservas),
    })


# ---------------------------------------------------------------- perfil
GENEROS = ('Femenino', 'Masculino', 'Otro', 'Prefiero no decirlo')
MAX_FOTO_PERFIL_MB = 8


def _rut_valido(rut):
    """Normaliza y valida un RUT chileno con su dígito verificador. Devuelve '12.345.678-5' o None."""
    import re
    limpio = re.sub(r'[^0-9kK]', '', rut or '').upper()
    if len(limpio) < 8 or len(limpio) > 9 or not limpio[:-1].isdigit():
        return None
    cuerpo, dv = limpio[:-1], limpio[-1]
    suma, mult = 0, 2
    for d in reversed(cuerpo):
        suma += int(d) * mult
        mult = 2 if mult == 7 else mult + 1
    esperado = {10: 'K', 11: '0'}.get(11 - suma % 11, str(11 - suma % 11))
    if dv != esperado:
        return None
    return f'{int(cuerpo):,}'.replace(',', '.') + '-' + dv


def _completitud(user, perfil):
    items = [
        ('Foto de perfil', bool(perfil.profile_picture)),
        ('Nombre y apellido', bool(user.first_name and user.last_name)),
        ('Teléfono', bool(perfil.phone_number)),
        ('RUT', bool(perfil.rut)),
        ('Comuna', bool(_comuna(perfil))),
        ('Dirección', bool(perfil.calle_numero)),
    ]
    return items, round(sum(ok for _, ok in items) * 100 / len(items))


@login_required
def perfil(request):
    user = request.user
    perfil_u, _ = UserProfile.objects.get_or_create(user=user)
    try:
        from .models import CedulaChilena
        cedula = CedulaChilena.objects.filter(user=user).first()
    except Exception:
        cedula = None
    items, pct = _completitud(user, perfil_u)
    from .host_registration.models import SolicitudReserva
    return render(request, 'abcpet_app/app/perfil.html', {
        'perfil': perfil_u,
        'mi_comuna': _comuna(perfil_u),
        'mi_region': perfil_u.region if perfil_u.region != 'Valor por Defecto' else '',
        'comunas': [c for c, _ in UserProfile.COMUNAS_SANTIAGO],
        'regiones': [r for r, _ in UserProfile.REGIONES_CHILE],
        'generos': GENEROS,
        'completitud': items,
        'completitud_pct': pct,
        'cedula': cedula,
        'n_mascotas': Mascota.objects.filter(user=user).count(),
        'n_reservas': SolicitudReserva.objects.filter(cliente=user).count(),
    })


@login_required
@require_POST
def perfil_guardar(request):
    """Guarda el perfil con validación por campo. Responde JSON {success, errors{campo: msg}}."""
    import re
    user = request.user
    perfil_u, _ = UserProfile.objects.get_or_create(user=user)
    P = request.POST
    errores = {}

    nombre = ' '.join(P.get('first_name', '').split())[:150]
    apellido = ' '.join(P.get('last_name', '').split())[:150]
    if not nombre:
        errores['first_name'] = 'Escribe tu nombre.'

    telefono = re.sub(r'\D', '', P.get('phone_number', ''))
    if telefono.startswith('56') and len(telefono) == 11:
        telefono = telefono[2:]
    if telefono and len(telefono) != 9:
        errores['phone_number'] = 'Usa 9 dígitos, por ejemplo 9 1234 5678.'

    rut_txt = P.get('rut', '').strip()
    rut = ''
    if rut_txt:
        rut = _rut_valido(rut_txt)
        if not rut:
            errores['rut'] = 'Ese RUT no es válido. Revisa el dígito verificador.'

    genero = P.get('genero', '').strip()
    if genero and genero not in GENEROS:
        genero = ''

    fecha = None
    fecha_txt = P.get('fecha_nacimiento', '').strip()
    if fecha_txt:
        try:
            fecha = datetime.date.fromisoformat(fecha_txt)
            hoy = datetime.date.today()
            edad = hoy.year - fecha.year - ((hoy.month, hoy.day) < (fecha.month, fecha.day))
            if edad < 18 or fecha.year < 1900:
                errores['fecha_nacimiento'] = 'Debes ser mayor de 18 años para usar ABCPet.'
        except ValueError:
            errores['fecha_nacimiento'] = 'Revisa la fecha.'

    comunas = {c for c, _ in UserProfile.COMUNAS_SANTIAGO}
    comuna = P.get('comuna', '').strip()
    if comuna and comuna not in comunas:
        errores['comuna'] = 'Elige una comuna de la lista.'
    regiones = {r for r, _ in UserProfile.REGIONES_CHILE}
    region = P.get('region', '').strip()
    if region not in regiones:
        region = 'Región Metropolitana' if comuna else ''

    foto = request.FILES.get('profile_picture')
    if foto:
        if not (getattr(foto, 'content_type', '') or '').startswith('image/'):
            errores['profile_picture'] = 'El archivo debe ser una imagen.'
        elif foto.size > MAX_FOTO_PERFIL_MB * 1024 * 1024:
            errores['profile_picture'] = f'La foto pesa más de {MAX_FOTO_PERFIL_MB} MB.'
        else:
            try:
                from PIL import Image
                Image.open(foto).verify()
                foto.seek(0)
            except Exception:
                errores['profile_picture'] = 'No pudimos leer esa imagen. Prueba con otra (JPG o PNG).'

    if errores:
        return JsonResponse({'success': False, 'errors': errores}, status=400)

    user.first_name, user.last_name = nombre, apellido
    user.save(update_fields=['first_name', 'last_name'])
    perfil_u.phone_number = telefono
    perfil_u.rut = rut
    perfil_u.genero = genero
    perfil_u.fecha_nacimiento = fecha
    perfil_u.comuna = comuna
    perfil_u.region = region
    perfil_u.country = 'Chile'
    perfil_u.calle_numero = ' '.join(P.get('calle_numero', '').split())[:255]
    perfil_u.info_adicional = ' '.join(P.get('info_adicional', '').split())[:255]
    perfil_u.newsletter_email = P.get('newsletter_email') == 'on'
    perfil_u.newsletter_telefono = P.get('newsletter_telefono') == 'on'
    if foto:
        perfil_u.profile_picture = foto
    perfil_u.save()
    items, pct = _completitud(user, perfil_u)
    return JsonResponse({
        'success': True,
        'message': 'Perfil actualizado',
        'foto_url': perfil_u.profile_picture.url if perfil_u.profile_picture else '',
        'nombre': user.get_full_name(),
        'rut': rut,
        'completitud_pct': pct,
        'completitud': [{'txt': t, 'ok': ok} for t, ok in items],
    })


@login_required
@require_POST
def perfil_quitar_foto(request):
    perfil_u, _ = UserProfile.objects.get_or_create(user=request.user)
    if perfil_u.profile_picture:
        perfil_u.profile_picture = None
        perfil_u.save(update_fields=['profile_picture'])
    return JsonResponse({'success': True})
