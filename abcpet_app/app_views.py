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
        {'txt': 'Haz tu primera reserva', 'ok': tiene_reservas, 'url': '/#explorar', 'cta': 'Buscar'},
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
                messages.success(request, f'¡{m.nombre_mascota} ya es parte de ABCPet! 🐾')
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
