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

    # serie de 30 días: reservas creadas y monto cobrado por día
    dias = [hace30 + datetime.timedelta(days=i) for i in range(30)]
    creadas = {d['dia']: d['c'] for d in (reservas.filter(fecha_creacion__date__gte=hace30)
               .extra(select={'dia': 'date(fecha_creacion)'}).values('dia').annotate(c=Count('id')))}
    cobros = {}
    for s in pagadas:
        f = _fecha_pago(s)
        if f and f.date() >= hace30:
            k = f.date().isoformat()
            cobros[k] = cobros.get(k, Decimal(0)) + _monto(s)
    serie = [{'dia': d, 'txt': f'{d.day}/{d.month}', 'reservas': creadas.get(d.isoformat(), 0) or creadas.get(d, 0),
              'monto': int(cobros.get(d.isoformat(), 0))} for d in dias]
    max_monto = max([x['monto'] for x in serie] + [1])
    max_res = max([x['reservas'] for x in serie] + [1])
    for x in serie:
        x['alto'] = round(x['monto'] * 100 / max_monto, 1)
        x['alto_r'] = round(x['reservas'] * 100 / max_res, 1)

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
        'serie_tot': {'monto': sum(x['monto'] for x in serie), 'reservas': sum(x['reservas'] for x in serie)},
        'servicios_mes': servicios_mes, 'top_hosts': top_hosts,
        'ult_reservas': ult_reservas, 'ult_tickets': ult_tickets,
    })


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
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(numero_reserva__icontains=q) | Q(cliente__email__icontains=q) |
                       Q(cliente__first_name__icontains=q) | Q(cliente__last_name__icontains=q) |
                       Q(superamigo__first_name__icontains=q) | Q(superamigo__last_name__icontains=q) |
                       Q(superamigo__email__icontains=q))
    pagina = _pagina(request, qs)
    for r in pagina:
        r.ui = ESTADO_RESERVA.get(r.estado, (r.estado, 'mute'))
        r.cobrado = total_a_cobrar(r)
        r.abcpet = int(_ingreso_abcpet(r)) if r.estado in PAGADAS else 0
    conteos = dict(SolicitudReserva.objects.values_list('estado').annotate(c=Count('id')))
    filtros = [('', 'Todas', sum(conteos.values()))] + [(k, v[0], conteos.get(k, 0)) for k, v in ESTADO_RESERVA.items()]
    return render(request, 'administrador/negocio/reservas.html', {
        'seccion': 'reservas', 'pagina': pagina, 'filtros': filtros, 'estado': estado, 'q': q, 'qs_base': _qs_base(request),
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
    for p in pagina:
        p.info = infos.get(p.user_id)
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
    return render(request, 'administrador/negocio/ticket_detalle.html', {
        'seccion': 'tickets', 't': t, 'respuestas': respuestas, 'estados': EstadoTicket.ESTADOS,
        'usuario_perfil': usuario_perfil,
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
