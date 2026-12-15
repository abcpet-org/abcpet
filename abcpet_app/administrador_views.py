"""Panel de administración de negocio de ABCPet (/administrador/).

Resumen con ingresos, reservas, SuperAmigos (aprobación), tickets de soporte y usuarios.
El CRUD genérico de modelos (admin_panel.py) queda como sección "Avanzado".
Solo staff; las acciones que cambian datos van por POST.
"""
import csv
import datetime
import logging
from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .admin_panel import panel_required
from .models import CustomUser, Mascota, UserProfile, UserWallet
from .reservas_precio import total_a_cobrar

logger = logging.getLogger(__name__)

COMISION = Decimal('0.25')
PAGADAS = ('aceptada', 'completada')
ESTADO_RESERVA = {
    'pendiente': ('Pendiente', 'amber'), 'confirmada_host': ('Por pagar', 'brand'),
    'confirmada_cliente': ('En proceso', 'sky'), 'aceptada': ('Pagada', 'teal'),
    'completada': ('Completada', 'ink'), 'rechazada': ('Rechazada', 'mute'), 'cancelada': ('Cancelada', 'mute'),
}
ESTADO_HOST = {
    'aprobado': ('Aprobado', 'teal'), 'pendiente_revision': ('Por revisar', 'amber'), 'rechazado': ('Rechazado', 'mute'),
}
TONO_TICKET = {'abierto': 'amber', 'en_proceso': 'sky', 'esperando_respuesta': 'brand',
               'resuelto': 'teal', 'cerrado': 'ink', 'cancelado': 'mute'}
SERVICIOS_FLAGS = (('servicio_hospedaje', 'Hospedaje'), ('servicio_cuidado_casa', 'Cuidado en casa'),
                   ('servicio_guarderia', 'Guardería'), ('servicio_paseos', 'Paseos'),
                   ('servicio_visitas', 'Visitas'), ('servicio_entrenamiento', 'Entrenamiento'))
MESES_CORTOS = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic')
RANGOS_GRAFICO = ((7, '7 días'), (30, '30 días'), (90, '90 días'), (365, '12 meses'))
PASOS_REGISTRO_HOST = (
    ('inicio', 'Eligiendo servicios'), ('configuracion', 'Configurando servicios'),
    ('perfil_basico', 'Perfil básico'), ('fotos', 'Subiendo fotos'), ('mascotas', 'Datos de mascotas'),
    ('testimonios', 'Testimonios'), ('verificacion', 'Verificación y pago'),
    ('pendiente_revision', 'Esperando revisión'), ('aprobado', 'Aprobados'),
)
PLANTILLAS_TICKET = (
    ('Saludo · en revisión', 'Hola {nombre}:\n\nGracias por escribirnos. Ya estamos revisando tu caso y te respondemos a la brevedad.\n\nSaludos,\nEquipo ABCPet'),
    ('Pedir más datos', 'Hola {nombre}:\n\nPara ayudarte mejor necesitamos un poco más de información: ¿nos puedes contar qué pasó, en qué fecha y, si aplica, el número de reserva?\n\nCon eso lo resolvemos al tiro.\n\nSaludos,\nEquipo ABCPet'),
    ('Cómo funciona una reserva', 'Hola {nombre}:\n\nTe contamos cómo funciona: eliges al SuperAmigo, envías la solicitud y, cuando él la confirma, te llega el enlace para pagar con WebPay. El pago queda protegido por ABCPet y el SuperAmigo lo recibe después del servicio.\n\n¿Te quedó alguna duda? Respóndenos por aquí.\n\nSaludos,\nEquipo ABCPet'),
    ('Reembolso en proceso', 'Hola {nombre}:\n\nTu reembolso ya está en proceso. Transbank lo devuelve al mismo medio de pago y puede demorar de 3 a 10 días hábiles según tu banco.\n\nTe avisamos apenas esté listo.\n\nSaludos,\nEquipo ABCPet'),
    ('Cierre · resuelto', 'Hola {nombre}:\n\n¡Listo! Tu caso quedó resuelto. Si vuelve a pasar o necesitas otra cosa, escríbenos cuando quieras.\n\nGracias por confiar en ABCPet.\n\nSaludos,\nEquipo ABCPet'),
)


def _qs_base(request):
    from urllib.parse import urlencode
    pares = [(k, v) for k, v in request.GET.items() if k not in ('p',) and v]
    return urlencode(pares) + '&' if pares else ''


def _pagina(request, qs, por_pagina=25):
    pag = Paginator(qs, por_pagina)
    try:
        num = max(1, int(request.GET.get('p') or 1))
    except ValueError:
        num = 1
    return pag.get_page(num)


def _ingreso_abcpet(s):
    """Lo que gana ABCPet en una reserva pagada: 25 % del subtotal + tarifa de servicio - descuento aplicado."""
    base = Decimal(str(s.precio_base or 0))
    tarifa = Decimal(str(s.tarifa_servicio or 0))
    descuento = Decimal(str(s.precio_total or 0)) - Decimal(total_a_cobrar(s))
    return base * COMISION + tarifa - max(descuento, Decimal(0))


def _fecha_pago(s):
    return s.fecha_confirmacion_cliente or s.fecha_actualizacion


def _reservas_pagadas():
    from .host_registration.models import SolicitudReserva
    return (SolicitudReserva.objects.filter(estado__in=PAGADAS)
            .filter(Q(transbank_transaction_id__isnull=False) | Q(confirmada_por_cliente=True))
            .select_related('cliente', 'superamigo'))


# ================================================================ resumen
@panel_required
def inicio(request):
    from .host_registration.models import ProgresoRegistroHost, SolicitudReserva
    from .models_soporte import Ticket
    hoy = timezone.localdate()
    hace30 = hoy - datetime.timedelta(days=29)
    mes_ini = hoy.replace(day=1)

    pagadas = list(_reservas_pagadas())
    def _monto(s): return Decimal(total_a_cobrar(s))
    cobrado_mes = sum((_monto(s) for s in pagadas if _fecha_pago(s) and _fecha_pago(s).date() >= mes_ini), Decimal(0))
    abcpet_mes = sum((_ingreso_abcpet(s) for s in pagadas if _fecha_pago(s) and _fecha_pago(s).date() >= mes_ini), Decimal(0))
    cobrado_total = sum((_monto(s) for s in pagadas), Decimal(0))

    reservas = SolicitudReserva.objects.all()
    r_estados = dict(reservas.values_list('estado').annotate(c=Count('id')))
    hosts = dict(ProgresoRegistroHost.objects.values_list('estado_actual').annotate(c=Count('id')))
    tickets_abiertos = Ticket.objects.exclude(estado__es_final=True).count()

    # serie del gráfico con rango elegible: 7/30 días por día, 90 por semana, 12 meses por mes
    try:
        rango = int(request.GET.get('r') or 30)
    except ValueError:
        rango = 30
    if rango not in dict(RANGOS_GRAFICO):
        rango = 30
    if rango == 365:
        m, meses12 = mes_ini, []
        for _ in range(12):
            meses12.append(m)
            m = (m - datetime.timedelta(days=1)).replace(day=1)
        buckets = [(b, (b + datetime.timedelta(days=32)).replace(day=1), MESES_CORTOS[b.month - 1])
                   for b in reversed(meses12)]
    elif rango == 90:
        d0 = hoy - datetime.timedelta(days=90)
        buckets = [(d0 + datetime.timedelta(days=i * 7), d0 + datetime.timedelta(days=i * 7 + 7),
                    f'{(d0 + datetime.timedelta(days=i * 7)).day}/{(d0 + datetime.timedelta(days=i * 7)).month}')
                   for i in range(13)]
    else:
        d0 = hoy - datetime.timedelta(days=rango - 1)
        buckets = [(d0 + datetime.timedelta(days=i), d0 + datetime.timedelta(days=i + 1),
                    f'{(d0 + datetime.timedelta(days=i)).day}/{(d0 + datetime.timedelta(days=i)).month}')
                   for i in range(rango)]
    desde = buckets[0][0]

    creadas_d = {}
    for f in reservas.filter(fecha_creacion__date__gte=desde).values_list('fecha_creacion', flat=True):
        d = timezone.localtime(f).date()
        creadas_d[d] = creadas_d.get(d, 0) + 1
    cobros_d = {}
    for s in pagadas:
        f = _fecha_pago(s)
        if f and f.date() >= desde:
            cobros_d[f.date()] = cobros_d.get(f.date(), Decimal(0)) + _monto(s)
    serie = [{'txt': txt,
              'reservas': sum(c for d, c in creadas_d.items() if a <= d < fin),
              'monto': int(sum((v for d, v in cobros_d.items() if a <= d < fin), Decimal(0)))}
             for a, fin, txt in buckets]
    max_monto = max([x['monto'] for x in serie] + [1])
    max_res = max([x['reservas'] for x in serie] + [1])
    for x in serie:
        x['alto'] = round(x['monto'] * 100 / max_monto, 1)
        x['alto_r'] = round(x['reservas'] * 100 / max_res, 1)

    # comparación contra el período anterior del mismo largo
    dur = (hoy - desde).days + 1
    ant_desde = desde - datetime.timedelta(days=dur)
    monto_act = sum(x['monto'] for x in serie)
    res_act = sum(x['reservas'] for x in serie)
    monto_ant = int(sum((_monto(s) for s in pagadas
                         if _fecha_pago(s) and ant_desde <= _fecha_pago(s).date() < desde), Decimal(0)))
    res_ant = reservas.filter(fecha_creacion__date__gte=ant_desde, fecha_creacion__date__lt=desde).count()

    def _delta(act, ant):
        return round((act - ant) * 100.0 / ant, 1) if ant else None

    # desglose del mes: por servicio y mejores SuperAmigos
    pagadas_mes = [s for s in pagadas if _fecha_pago(s) and _fecha_pago(s).date() >= mes_ini]
    por_serv, por_host = {}, {}
    for s in pagadas_mes:
        monto = _monto(s)
        a = por_serv.setdefault(s.servicio_tipo, {'nombre': s.get_servicio_tipo_display(), 'n': 0, 'monto': Decimal(0)})
        a['n'] += 1
        a['monto'] += monto
        h = por_host.setdefault(s.superamigo_id, {'u': s.superamigo, 'n': 0, 'neto': Decimal(0)})
        h['n'] += 1
        h['neto'] += monto - _ingreso_abcpet(s)
    servicios_mes = sorted(por_serv.values(), key=lambda x: -x['monto'])
    max_serv = max([x['monto'] for x in servicios_mes] + [Decimal(1)])
    for x in servicios_mes:
        x['pct'] = round(float(x['monto'] * 100 / max_serv), 1)
        x['monto'] = int(x['monto'])
    top_hosts = sorted(por_host.values(), key=lambda x: -x['neto'])[:5]
    for x in top_hosts:
        x['neto'] = int(x['neto'])

    # embudo de registro de SuperAmigos: en qué paso está cada persona hoy
    emb_tot = sum(hosts.values())
    max_emb = max([hosts.get(k, 0) for k, _ in PASOS_REGISTRO_HOST] + [1])
    embudo = [{'clave': k, 'nombre': n, 'n': hosts.get(k, 0),
               'pct': round(hosts.get(k, 0) * 100 / max_emb, 1)} for k, n in PASOS_REGISTRO_HOST]

    ult_reservas = list(SolicitudReserva.objects.select_related('cliente', 'superamigo').order_by('-fecha_creacion')[:6])
    for r in ult_reservas:
        r.ui = ESTADO_RESERVA.get(r.estado, (r.estado, 'mute'))
    ult_tickets = list(Ticket.objects.select_related('usuario', 'estado', 'prioridad').order_by('-fecha_creacion')[:5])
    for t in ult_tickets:
        t.tono = TONO_TICKET.get(t.estado.nombre, 'mute')

    return render(request, 'administrador/negocio/inicio.html', {
        'seccion': 'inicio',
        'kpi': {
            'cobrado_mes': int(cobrado_mes), 'abcpet_mes': int(abcpet_mes), 'cobrado_total': int(cobrado_total),
            'pagos_mes': sum(1 for s in pagadas if _fecha_pago(s) and _fecha_pago(s).date() >= mes_ini),
            'usuarios': CustomUser.objects.count(),
            'usuarios_30d': CustomUser.objects.filter(date_joined__date__gte=hace30).count(),
            'reservas_total': reservas.count(),
            'pendientes': r_estados.get('pendiente', 0), 'por_pagar': r_estados.get('confirmada_host', 0),
            'hosts_aprobados': hosts.get('aprobado', 0), 'hosts_revision': hosts.get('pendiente_revision', 0),
            'tickets_abiertos': tickets_abiertos,
        },
        'serie': serie, 'mes_txt': hoy.strftime('%m/%Y'),
        'serie_tot': {'monto': monto_act, 'reservas': res_act},
        'rango': rango, 'rangos': RANGOS_GRAFICO,
        'delta_monto': _delta(monto_act, monto_ant), 'delta_res': _delta(res_act, res_ant),
        'monto_ant': monto_ant, 'res_ant': res_ant,
        'embudo': embudo, 'emb_tot': emb_tot,
        'emb_conv': round(hosts.get('aprobado', 0) * 100 / emb_tot, 1) if emb_tot else 0,
        'emb_rech': hosts.get('rechazado', 0),
        'servicios_mes': servicios_mes, 'top_hosts': top_hosts,
        'ult_reservas': ult_reservas, 'ult_tickets': ult_tickets,
    })


# ================================================================ pendientes (badges en vivo)
@panel_required
def pendientes_json(request):
    """Contadores del menú, para refrescar los badges sin recargar la página."""
    from django.http import JsonResponse

    from .templatetags.adm_extras import pendientes_admin
    return JsonResponse(pendientes_admin())


# ================================================================ búsqueda global
@panel_required
def buscar(request):
    """Búsqueda global del panel (paleta ⌘K). Devuelve JSON agrupado por tipo."""
    from django.http import JsonResponse

    from .host_registration.models import ProgresoRegistroHost, SolicitudReserva
    from .models_soporte import Ticket
    q = (request.GET.get('q') or '').strip()[:80]
    grupos = []
    if len(q) >= 2:
        us = list(CustomUser.objects.filter(
            Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        ).order_by('-date_joined')[:5])
        if us:
            grupos.append({'titulo': 'Usuarios', 'ic': 'users', 'items': [
                {'t': u.get_full_name() or u.email, 's': u.email, 'url': reverse('adm_usuario', args=[u.pk]),
                 'chip': 'Superadmin' if u.is_superuser else ('Staff' if u.is_staff else ('Inactivo' if not u.is_active else ''))}
                for u in us]})
        rs = list(SolicitudReserva.objects.filter(
            Q(numero_reserva__icontains=q) | Q(cliente__email__icontains=q) | Q(cliente__first_name__icontains=q) |
            Q(superamigo__email__icontains=q) | Q(superamigo__first_name__icontains=q)
        ).select_related('cliente', 'superamigo').order_by('-fecha_creacion')[:5])
        if rs:
            grupos.append({'titulo': 'Reservas', 'ic': 'calendar-check', 'items': [
                {'t': f'{r.get_servicio_tipo_display()} #{r.numero_reserva}',
                 's': f'{r.cliente.first_name or r.cliente.email} → {r.superamigo.first_name or r.superamigo.email}',
                 'url': reverse('adm_reservas') + f'?q={r.numero_reserva}',
                 'chip': ESTADO_RESERVA.get(r.estado, (r.estado,))[0]} for r in rs]})
        ts = list(Ticket.objects.filter(
            Q(numero_ticket__icontains=q) | Q(asunto__icontains=q) | Q(usuario__email__icontains=q)
        ).select_related('usuario', 'estado').order_by('-fecha_creacion')[:5])
        if ts:
            grupos.append({'titulo': 'Soporte', 'ic': 'life-buoy', 'items': [
                {'t': t.asunto[:70], 's': f'{t.numero_ticket} · {t.usuario.email}',
                 'url': reverse('adm_ticket', args=[t.pk]), 'chip': t.estado.get_nombre_display()} for t in ts]})
        hs = list(ProgresoRegistroHost.objects.filter(
            Q(user__email__icontains=q) | Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q)
        ).select_related('user').order_by('-fecha_actualizacion')[:5])
        if hs:
            grupos.append({'titulo': 'SuperAmigos', 'ic': 'hand-heart', 'items': [
                {'t': p.user.get_full_name() or p.user.email, 's': p.user.email,
                 'url': reverse('adm_superamigos') + f'?q={p.user.email}',
                 'chip': ESTADO_HOST.get(p.estado_actual, (p.get_estado_actual_display(),))[0]} for p in hs]})
    return JsonResponse({'q': q, 'grupos': grupos})


# ================================================================ reservas
@panel_required
def reservas(request):
    from .host_registration.models import SolicitudReserva
    qs = SolicitudReserva.objects.select_related('cliente', 'superamigo').prefetch_related('mascotas').order_by('-fecha_creacion')
    estado = request.GET.get('estado', '')
    if estado in ESTADO_RESERVA:
        qs = qs.filter(estado=estado)
    serv = request.GET.get('serv', '')
    if serv in dict(SolicitudReserva.SERVICIO_CHOICES):
        qs = qs.filter(servicio_tipo=serv)

    def _fecha_get(nombre):
        try:
            return datetime.date.fromisoformat(request.GET.get(nombre) or '')
        except ValueError:
            return None
    desde, hasta = _fecha_get('desde'), _fecha_get('hasta')
    if desde:
        qs = qs.filter(fecha_inicio__gte=desde)
    if hasta:
        qs = qs.filter(fecha_inicio__lte=hasta)
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(numero_reserva__icontains=q) | Q(cliente__email__icontains=q) |
                       Q(cliente__first_name__icontains=q) | Q(cliente__last_name__icontains=q) |
                       Q(superamigo__first_name__icontains=q) | Q(superamigo__last_name__icontains=q) |
                       Q(superamigo__email__icontains=q))

    if request.GET.get('csv'):
        resp = HttpResponse(content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = f'attachment; filename="reservas-{timezone.localdate():%Y-%m-%d}.csv"'
        resp.write('﻿')
        w = csv.writer(resp, delimiter=';')
        w.writerow(['Creada', 'N° reserva', 'Servicio', 'Estado', 'Cliente', 'Correo cliente', 'SuperAmigo',
                    'Correo SuperAmigo', 'Inicio', 'Fin', 'Mascotas', 'Total cobrado', 'Ingreso ABCPet', 'ID Transbank'])
        for s in qs[:5000]:
            w.writerow([timezone.localtime(s.fecha_creacion).strftime('%d-%m-%Y %H:%M'), s.numero_reserva,
                        s.get_servicio_tipo_display(), s.get_estado_display(),
                        s.cliente.get_full_name() or '', s.cliente.email,
                        s.superamigo.get_full_name() or '', s.superamigo.email,
                        s.fecha_inicio.strftime('%d-%m-%Y'), s.fecha_fin.strftime('%d-%m-%Y'), s.numero_mascotas,
                        total_a_cobrar(s), int(_ingreso_abcpet(s)) if s.estado in PAGADAS else 0,
                        s.transbank_transaction_id or ''])
        return resp

    pagina = _pagina(request, qs)
    for r in pagina:
        r.ui = ESTADO_RESERVA.get(r.estado, (r.estado, 'mute'))
        r.cobrado = total_a_cobrar(r)
        r.abcpet = int(_ingreso_abcpet(r)) if r.estado in PAGADAS else 0
    conteos = dict(SolicitudReserva.objects.values_list('estado').annotate(c=Count('id')))
    filtros = [('', 'Todas', sum(conteos.values()))] + [(k, v[0], conteos.get(k, 0)) for k, v in ESTADO_RESERVA.items()]
    return render(request, 'administrador/negocio/reservas.html', {
        'seccion': 'reservas', 'pagina': pagina, 'filtros': filtros, 'estado': estado, 'q': q, 'qs_base': _qs_base(request),
        'servicios': SolicitudReserva.SERVICIO_CHOICES, 'serv': serv,
        'desde': desde.isoformat() if desde else '', 'hasta': hasta.isoformat() if hasta else '',
    })


@panel_required
@require_POST
def reservas_lote(request):
    """Acciones en lote sobre reservas seleccionadas; solo transiciones de estado legales."""
    from .host_registration.models import SolicitudReserva
    ids = request.POST.getlist('ids')[:200]
    accion = request.POST.get('accion')
    ahora = timezone.now()
    qs = SolicitudReserva.objects.filter(pk__in=ids)
    n = 0
    if accion == 'confirmar':
        for s in qs.filter(estado='pendiente'):
            s.estado = 'confirmada_host'
            s.confirmada_por_host = True
            s.fecha_confirmacion_host = ahora
            s.save(update_fields=['estado', 'confirmada_por_host', 'fecha_confirmacion_host', 'fecha_actualizacion'])
            n += 1
        messages.success(request, f'{n} reserva{"s" if n != 1 else ""} confirmada{"s" if n != 1 else ""}: quedaron esperando el pago del cliente.') if n else \
            messages.info(request, 'Ninguna de las seleccionadas estaba pendiente; no se confirmó nada.')
    elif accion == 'rechazar':
        for s in qs.filter(estado__in=('pendiente', 'confirmada_host')):
            s.estado = 'rechazada'
            s.fecha_respuesta = ahora
            s.save(update_fields=['estado', 'fecha_respuesta', 'fecha_actualizacion'])
            n += 1
        messages.info(request, f'{n} reserva{"s" if n != 1 else ""} rechazada{"s" if n != 1 else ""}.') if n else \
            messages.info(request, 'Solo se pueden rechazar reservas pendientes o por pagar; no se cambió nada.')
    elif accion == 'completar':
        for s in qs.filter(estado='aceptada'):
            s.estado = 'completada'
            s.save(update_fields=['estado', 'fecha_actualizacion'])
            n += 1
        messages.success(request, f'{n} reserva{"s" if n != 1 else ""} marcada{"s" if n != 1 else ""} como completada{"s" if n != 1 else ""}.') if n else \
            messages.info(request, 'Solo se pueden completar reservas pagadas; no se cambió nada.')
    else:
        messages.error(request, 'Acción no válida.')
    logger.info('admin lote reservas: %s %s por %s → %s cambiadas', accion, ids, request.user.email, n)
    return redirect(request.POST.get('volver') or reverse('adm_reservas'))


@panel_required
def calendario(request):
    """Calendario mensual de reservas: carga por día y quiénes parten ese día."""
    from .host_registration.models import SolicitudReserva
    mes = _mes_param(request)
    sig = (mes + datetime.timedelta(days=32)).replace(day=1)
    hoy = timezone.localdate()
    rs = list(SolicitudReserva.objects.filter(fecha_inicio__lt=sig, fecha_fin__gte=mes)
              .exclude(estado__in=('rechazada', 'cancelada'))
              .select_related('cliente', 'superamigo').order_by('fecha_inicio'))
    for s in rs:
        s.ui = ESTADO_RESERVA.get(s.estado, (s.estado, 'mute'))

    inicio_grilla = mes - datetime.timedelta(days=mes.weekday())  # lunes
    dias, d = [], inicio_grilla
    while d < sig or d.weekday() != 0:
        del_dia = [s for s in rs if s.fecha_inicio <= d <= s.fecha_fin]
        dias.append({'fecha': d, 'en_mes': mes <= d < sig, 'hoy': d == hoy, 'n': len(del_dia),
                     'inician': [s for s in del_dia if s.fecha_inicio == d][:3],
                     'siguen': len([s for s in del_dia if s.fecha_inicio != d])})
        d += datetime.timedelta(days=1)
        if len(dias) > 42:
            break
    semanas = [dias[i:i + 7] for i in range(0, len(dias), 7)]
    agenda = [x for x in dias if x['en_mes'] and x['inician']]
    return render(request, 'administrador/negocio/calendario.html', {
        'seccion': 'reservas', 'semanas': semanas, 'agenda': agenda, 'mes': mes,
        'mes_prev': (mes - datetime.timedelta(days=1)).replace(day=1), 'mes_sig': sig,
        'n_mes': len([s for s in rs if mes <= s.fecha_inicio < sig]),
    })


# ================================================================ ingresos
def _mes_param(request):
    try:
        y, m = (request.GET.get('mes') or '').split('-')
        return datetime.date(int(y), int(m), 1)
    except (ValueError, AttributeError):
        return timezone.localdate().replace(day=1)


@panel_required
def ingresos(request):
    mes = _mes_param(request)
    sig = (mes + datetime.timedelta(days=32)).replace(day=1)
    filas = []
    for s in _reservas_pagadas().order_by('-fecha_actualizacion'):
        f = _fecha_pago(s)
        if not f or not (mes <= f.date() < sig):
            continue
        cobrado = total_a_cobrar(s)
        abcpet = _ingreso_abcpet(s)
        filas.append({'s': s, 'fecha': f, 'cobrado': cobrado, 'abcpet': int(abcpet), 'host': int(Decimal(cobrado) - abcpet)})
    tot = {'cobrado': sum(x['cobrado'] for x in filas), 'abcpet': sum(x['abcpet'] for x in filas),
           'host': sum(x['host'] for x in filas), 'n': len(filas)}

    if request.GET.get('csv'):
        resp = HttpResponse(content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = f'attachment; filename="ingresos-{mes:%Y-%m}.csv"'
        resp.write('﻿')
        w = csv.writer(resp, delimiter=';')
        w.writerow(['Fecha', 'Reserva', 'Servicio', 'Cliente', 'SuperAmigo', 'Total cobrado', 'Ingreso ABCPet', 'Neto SuperAmigo', 'ID Transbank'])
        for x in filas:
            s = x['s']
            w.writerow([timezone.localtime(x['fecha']).strftime('%d-%m-%Y %H:%M'), s.numero_reserva, s.get_servicio_tipo_display(),
                        s.cliente.get_full_name() or s.cliente.email, s.superamigo.get_full_name() or s.superamigo.email,
                        x['cobrado'], x['abcpet'], x['host'], s.transbank_transaction_id or ''])
        w.writerow([]); w.writerow(['TOTAL', '', '', '', '', tot['cobrado'], tot['abcpet'], tot['host'], ''])
        return resp

    meses = []
    m = timezone.localdate().replace(day=1)
    for _ in range(12):
        meses.append(m)
        m = (m - datetime.timedelta(days=1)).replace(day=1)
    return render(request, 'administrador/negocio/ingresos.html', {
        'seccion': 'ingresos', 'filas': filas, 'tot': tot, 'mes': mes, 'meses': meses,
    })


# ================================================================ superamigos
@panel_required
def superamigos(request):
    from .host_registration.models import InformacionBasicaHost, ProgresoRegistroHost, SolicitudReserva
    estado = request.GET.get('estado', '')
    qs = ProgresoRegistroHost.objects.select_related('user').order_by('-fecha_actualizacion')
    if estado == 'aprobado':
        qs = qs.filter(estado_actual='aprobado')
    elif estado == 'pendiente_revision':
        qs = qs.filter(estado_actual='pendiente_revision')
    elif estado == 'en_registro':
        qs = qs.exclude(estado_actual__in=('aprobado', 'pendiente_revision', 'rechazado'))
    elif estado == 'rechazado':
        qs = qs.filter(estado_actual='rechazado')
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(user__email__icontains=q) | Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q))
    pagina = _pagina(request, qs)
    ids = [p.user_id for p in pagina]
    infos = {i.user_id: i for i in InformacionBasicaHost.objects.filter(user_id__in=ids)}
    stats = {r['superamigo']: r for r in (SolicitudReserva.objects.filter(superamigo_id__in=ids, estado__in=PAGADAS)
             .values('superamigo').annotate(n=Count('id'), total=Sum('precio_base')))}
    from .host_registration.models import VerificacionHost
    certs = {v.user_id: v for v in VerificacionHost.objects.filter(user_id__in=ids, hogar_certificado_veterinaria=True)}
    for p in pagina:
        p.info = infos.get(p.user_id)
        p.cert = certs.get(p.user_id)
        st = stats.get(p.user_id, {})
        p.n_pagadas = st.get('n', 0)
        p.ganado = int(Decimal(str(st.get('total') or 0)) * (1 - COMISION))
        p.servicios = [n for f, n in SERVICIOS_FLAGS if getattr(p, f, False)]
        p.ui = ESTADO_HOST.get(p.estado_actual, (p.get_estado_actual_display(), 'sky'))
    tot = dict(ProgresoRegistroHost.objects.values_list('estado_actual').annotate(c=Count('id')))
    filtros = [('', 'Todos', sum(tot.values())), ('aprobado', 'Aprobados', tot.get('aprobado', 0)),
               ('pendiente_revision', 'Por revisar', tot.get('pendiente_revision', 0)),
               ('en_registro', 'En registro', sum(c for e, c in tot.items() if e not in ('aprobado', 'pendiente_revision', 'rechazado'))),
               ('rechazado', 'Rechazados', tot.get('rechazado', 0))]
    return render(request, 'administrador/negocio/superamigos.html', {
        'seccion': 'superamigos', 'pagina': pagina, 'filtros': filtros, 'estado': estado, 'q': q, 'qs_base': _qs_base(request),
    })


@panel_required
@require_POST
def superamigo_estado(request, user_id):
    from .host_registration.models import ProgresoRegistroHost
    p = get_object_or_404(ProgresoRegistroHost, user_id=user_id)
    accion = request.POST.get('accion')
    if accion == 'aprobar':
        p.estado_actual = 'aprobado'
        p.fecha_aprobacion = timezone.now()
        p.save(update_fields=['estado_actual', 'fecha_aprobacion', 'fecha_actualizacion'])
        messages.success(request, f'{p.user.get_full_name() or p.user.email} quedó aprobado y ya aparece en la búsqueda.')
    elif accion == 'rechazar':
        p.estado_actual = 'rechazado'
        p.save(update_fields=['estado_actual', 'fecha_actualizacion'])
        messages.info(request, f'{p.user.get_full_name() or p.user.email} quedó rechazado.')
    elif accion in ('certificar', 'quitar_certificacion'):
        from .host_registration.models import VerificacionHost
        v, _ = VerificacionHost.objects.get_or_create(user_id=user_id)
        nombre_usuario = p.user.get_full_name() or p.user.email
        if accion == 'certificar':
            vet = (request.POST.get('veterinaria') or '').strip()[:150]
            if p.estado_actual != 'aprobado':
                messages.error(request, 'Primero hay que aprobar al SuperAmigo para certificar su hogar.')
            elif not vet:
                messages.error(request, 'Escribe el nombre de la veterinaria que certificó el hogar.')
            else:
                v.hogar_certificado_veterinaria = True
                v.veterinaria_certificadora = vet
                v.fecha_certificacion_hogar = timezone.localdate()
                v.notas_admin = (v.notas_admin + '\n' if v.notas_admin else '') + \
                    f"[{timezone.localtime():%Y-%m-%d %H:%M}] Hogar certificado por {vet} (marcado por {request.user.email})."
                v.save(update_fields=['hogar_certificado_veterinaria', 'veterinaria_certificadora',
                                      'fecha_certificacion_hogar', 'notas_admin'])
                messages.success(request, f'El hogar de {nombre_usuario} quedó certificado por {vet}.')
        else:
            v.hogar_certificado_veterinaria = False
            v.notas_admin = (v.notas_admin + '\n' if v.notas_admin else '') + \
                f"[{timezone.localtime():%Y-%m-%d %H:%M}] Certificación de hogar retirada por {request.user.email}."
            v.save(update_fields=['hogar_certificado_veterinaria', 'notas_admin'])
            messages.info(request, f'Se retiró la certificación del hogar de {nombre_usuario}.')
    elif accion == 'pausar':
        p.estado_actual = 'pendiente_revision'
        p.save(update_fields=['estado_actual', 'fecha_actualizacion'])
        messages.info(request, f'{p.user.get_full_name() or p.user.email} quedó pausado (no aparece en la búsqueda).')
    return redirect(request.POST.get('volver') or reverse('adm_superamigos'))


# ================================================================ tickets
@panel_required
def tickets(request):
    from .models_soporte import Ticket
    qs = Ticket.objects.select_related('usuario', 'estado', 'prioridad', 'categoria', 'asignado_a').order_by('-fecha_creacion')
    estado = request.GET.get('estado', '')
    if estado == 'abiertos':
        qs = qs.exclude(estado__es_final=True)
    elif estado == 'mios':
        qs = qs.filter(asignado_a=request.user).exclude(estado__es_final=True)
    elif estado == 'cerrados':
        qs = qs.filter(estado__es_final=True)
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(numero_ticket__icontains=q) | Q(asunto__icontains=q) | Q(usuario__email__icontains=q))
    pagina = _pagina(request, qs)
    for t in pagina:
        t.tono = TONO_TICKET.get(t.estado.nombre, 'mute')
    from .models_soporte import Ticket as T
    filtros = [('abiertos', 'Abiertos', T.objects.exclude(estado__es_final=True).count()),
               ('mios', 'Míos', T.objects.filter(asignado_a=request.user).exclude(estado__es_final=True).count()),
               ('cerrados', 'Cerrados', T.objects.filter(estado__es_final=True).count()),
               ('', 'Todos', T.objects.count())]
    return render(request, 'administrador/negocio/tickets.html', {
        'seccion': 'tickets', 'pagina': pagina, 'filtros': filtros, 'estado': estado or 'abiertos' if not q else estado, 'q': q, 'qs_base': _qs_base(request),
    })


@panel_required
@require_POST
def ticket_asignar(request, ticket_id):
    """Asignarse un ticket con un clic desde la lista."""
    from .models_soporte import Ticket
    t = get_object_or_404(Ticket, pk=ticket_id)
    t.asignado_a = request.user
    t.save(update_fields=['asignado_a', 'fecha_actualizacion'])
    messages.success(request, f'Ticket {t.numero_ticket} asignado a ti.')
    return redirect(request.POST.get('volver') or reverse('adm_tickets'))


def _estado_ticket(nombre):
    from .models_soporte import EstadoTicket
    e, _ = EstadoTicket.objects.get_or_create(
        nombre=nombre, defaults={'descripcion': dict(EstadoTicket.ESTADOS).get(nombre, nombre),
                                 'es_final': nombre in ('resuelto', 'cerrado', 'cancelado')})
    return e


@panel_required
def ticket_detalle(request, ticket_id):
    from .models_soporte import RespuestaTicket, Ticket
    try:
        t = (Ticket.objects.select_related('usuario', 'estado', 'prioridad', 'categoria', 'asignado_a')
             .get(Q(pk=ticket_id) if len(str(ticket_id)) > 20 else Q(numero_ticket=ticket_id)))
    except (Ticket.DoesNotExist, ValueError):
        raise Http404

    if request.method == 'POST':
        accion = request.POST.get('accion', '')
        ahora = timezone.now()
        if accion in ('responder', 'nota'):
            texto = (request.POST.get('contenido') or '').strip()[:5000]
            if texto:
                RespuestaTicket.objects.create(ticket=t, autor=request.user, contenido=texto,
                                               tipo='agente' if accion == 'responder' else 'nota_interna',
                                               es_privada=accion == 'nota')
                cambios = []
                if not t.fecha_primera_respuesta and accion == 'responder':
                    t.fecha_primera_respuesta = ahora
                    cambios.append('fecha_primera_respuesta')
                if accion == 'responder' and not t.estado.es_final and t.estado.nombre != 'esperando_respuesta':
                    t.estado = _estado_ticket('esperando_respuesta')
                    cambios.append('estado')
                if not t.asignado_a:
                    t.asignado_a = request.user
                    cambios.append('asignado_a')
                if cambios:
                    t.save(update_fields=cambios + ['fecha_actualizacion'])
                messages.success(request, 'Respuesta enviada.' if accion == 'responder' else 'Nota interna guardada.')
            else:
                messages.error(request, 'Escribe el mensaje antes de enviar.')
        elif accion == 'estado':
            nombre = request.POST.get('estado')
            from .models_soporte import EstadoTicket
            if nombre in dict(EstadoTicket.ESTADOS):
                t.estado = _estado_ticket(nombre)
                if nombre in ('resuelto', 'cerrado') and not t.fecha_resolucion:
                    t.fecha_resolucion = ahora
                t.save(update_fields=['estado', 'fecha_resolucion', 'fecha_actualizacion'])
                messages.success(request, f'Ticket marcado como {t.estado.get_nombre_display().lower()}.')
        elif accion == 'asignarme':
            t.asignado_a = request.user
            t.save(update_fields=['asignado_a', 'fecha_actualizacion'])
            messages.success(request, 'Ticket asignado a ti.')
        return redirect('adm_ticket', ticket_id=t.pk)

    respuestas = list(t.respuestas.select_related('autor').order_by('fecha_creacion'))
    t.tono = TONO_TICKET.get(t.estado.nombre, 'mute')
    usuario_perfil = UserProfile.objects.filter(user=t.usuario).first()
    from .models_soporte import EstadoTicket
    nombre_u = t.usuario.first_name or 'amigo/a de ABCPet'
    plantillas = [{'titulo': tt, 'texto': tx.format(nombre=nombre_u)} for tt, tx in PLANTILLAS_TICKET]
    return render(request, 'administrador/negocio/ticket_detalle.html', {
        'seccion': 'tickets', 't': t, 'respuestas': respuestas, 'estados': EstadoTicket.ESTADOS,
        'usuario_perfil': usuario_perfil, 'plantillas': plantillas,
        'n_tickets_usuario': t.usuario.ticket_set.count(),
    })


# ================================================================ usuarios
@panel_required
def usuarios(request):
    from .host_registration.models import SolicitudReserva
    qs = CustomUser.objects.order_by('-date_joined')
    filtro = request.GET.get('f', '')
    if filtro == 'activos':
        qs = qs.filter(is_active=True)
    elif filtro == 'inactivos':
        qs = qs.filter(is_active=False)
    elif filtro == 'staff':
        qs = qs.filter(is_staff=True)
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(username__icontains=q))

    if request.GET.get('csv'):
        resp = HttpResponse(content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = f'attachment; filename="usuarios-{timezone.localdate():%Y-%m-%d}.csv"'
        resp.write('﻿')
        w = csv.writer(resp, delimiter=';')
        w.writerow(['Correo', 'Nombre', 'Usuario', 'Activo', 'Staff', 'Registro', 'Último acceso',
                    'Reservas como cliente', 'Saldo monedero'])
        us = list(qs[:10000])
        ids_csv = [u.id for u in us]
        res_csv = dict(SolicitudReserva.objects.filter(cliente_id__in=ids_csv).values_list('cliente').annotate(c=Count('id')))
        sal_csv = dict(UserWallet.objects.filter(user_id__in=ids_csv).values_list('user_id', 'balance'))
        for u in us:
            w.writerow([u.email, u.get_full_name(), u.username, 'Sí' if u.is_active else 'No',
                        'Sí' if u.is_staff else 'No', timezone.localtime(u.date_joined).strftime('%d-%m-%Y'),
                        timezone.localtime(u.last_login).strftime('%d-%m-%Y %H:%M') if u.last_login else '',
                        res_csv.get(u.id, 0), int(sal_csv.get(u.id) or 0)])
        return resp

    pagina = _pagina(request, qs)
    ids = [u.id for u in pagina]
    mascotas = dict(Mascota.objects.filter(user_id__in=ids).values_list('user').annotate(c=Count('id')))
    reservas_n = dict(SolicitudReserva.objects.filter(cliente_id__in=ids).values_list('cliente').annotate(c=Count('id')))
    saldos = dict(UserWallet.objects.filter(user_id__in=ids).values_list('user_id', 'balance'))
    perfiles = {p.user_id: p for p in UserProfile.objects.filter(user_id__in=ids)}
    for u in pagina:
        u.n_mascotas = mascotas.get(u.id, 0)
        u.n_reservas = reservas_n.get(u.id, 0)
        u.saldo = int(saldos.get(u.id) or 0)
        u.perfil = perfiles.get(u.id)
    filtros = [('', 'Todos', CustomUser.objects.count()), ('activos', 'Activos', CustomUser.objects.filter(is_active=True).count()),
               ('inactivos', 'Inactivos', CustomUser.objects.filter(is_active=False).count()),
               ('staff', 'Staff', CustomUser.objects.filter(is_staff=True).count())]
    return render(request, 'administrador/negocio/usuarios.html', {
        'seccion': 'usuarios', 'pagina': pagina, 'filtros': filtros, 'f': filtro, 'q': q, 'qs_base': _qs_base(request),
    })


@panel_required
def usuario_detalle(request, user_id):
    """Ficha completa de un usuario: contacto, mascotas, reservas, billetera y tickets."""
    from .host_registration.models import ProgresoRegistroHost, SolicitudReserva
    from .models_soporte import Ticket
    u = get_object_or_404(CustomUser, pk=user_id)
    perfil = UserProfile.objects.filter(user=u).first()
    wallet = UserWallet.objects.filter(user=u).first()
    mascotas = list(Mascota.objects.filter(user=u).order_by('nombre_mascota'))
    como_cliente = list(SolicitudReserva.objects.filter(cliente=u).select_related('superamigo').order_by('-fecha_creacion')[:8])
    como_host = list(SolicitudReserva.objects.filter(superamigo=u).select_related('cliente').order_by('-fecha_creacion')[:8])
    for r in como_cliente + como_host:
        r.ui = ESTADO_RESERVA.get(r.estado, (r.estado, 'mute'))
        r.cobrado = total_a_cobrar(r)
    gastado = sum((Decimal(total_a_cobrar(r)) for r in SolicitudReserva.objects.filter(cliente=u, estado__in=PAGADAS)), Decimal(0))
    tickets_u = list(Ticket.objects.filter(usuario=u).select_related('estado').order_by('-fecha_creacion')[:6])
    for t in tickets_u:
        t.tono = TONO_TICKET.get(t.estado.nombre, 'mute')
    progreso = ProgresoRegistroHost.objects.filter(user=u).first()
    return render(request, 'administrador/negocio/usuario_detalle.html', {
        'seccion': 'usuarios', 'u': u, 'perfil': perfil,
        'saldo': int(wallet.balance) if wallet and wallet.balance else 0,
        'mascotas': mascotas, 'como_cliente': como_cliente, 'como_host': como_host,
        'n_cliente': SolicitudReserva.objects.filter(cliente=u).count(),
        'n_host': SolicitudReserva.objects.filter(superamigo=u).count(),
        'gastado': int(gastado), 'tickets_u': tickets_u, 'progreso': progreso,
        'host_ui': ESTADO_HOST.get(progreso.estado_actual, (progreso.get_estado_actual_display(), 'sky')) if progreso else None,
    })


@panel_required
@require_POST
def usuario_activo(request, user_id):
    u = get_object_or_404(CustomUser, pk=user_id)
    if u == request.user:
        messages.error(request, 'No puedes desactivar tu propia cuenta.')
    elif (u.is_staff or u.is_superuser) and not request.user.is_superuser:
        messages.error(request, 'Solo un superusuario puede modificar cuentas de staff.')
    else:
        u.is_active = not u.is_active
        u.save(update_fields=['is_active'])
        messages.success(request, f'{u.email} {"reactivado" if u.is_active else "desactivado"}.')
    return redirect(request.POST.get('volver') or reverse('adm_usuarios'))
