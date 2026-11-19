"""Solicitud de reserva (cliente) y detalle de la reserva con chat (cliente y SuperAmigo)."""
import datetime
import json
import logging
import re

from decimal import Decimal
from zoneinfo import ZoneInfo

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.mail import EmailMultiAlternatives
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from . import reservas_precio as rp
from .models import Mascota, MascotaFoto, UserProfile
from .utils.fechas import fecha_larga

logger = logging.getLogger(__name__)

# (tipo, nombre, descripción, modelo de configuración, campo de tarifa, flag en ProgresoRegistroHost)
SERVICIOS = [
    ('hospedaje', 'Hospedaje', 'Duerme en casa del SuperAmigo', 'ConfiguracionHospedaje', 'tarifa_base_noche', 'servicio_hospedaje'),
    ('cuidado_casa', 'Cuidado en casa', 'El SuperAmigo se queda en tu hogar', 'ConfiguracionCuidadoCasa', 'tarifa_base_noche', 'servicio_cuidado_casa'),
    ('guarderia', 'Guardería', 'Cuidado de día en casa del SuperAmigo', 'ConfiguracionGuarderia', 'tarifa_base_dia', 'servicio_guarderia'),
    ('paseos', 'Paseos', 'Un paseo por día en tu barrio', 'ConfiguracionPaseos', 'tarifa_base_paseo', 'servicio_paseos'),
    ('visitas', 'Visitas', 'Una visita por día a tu casa', 'ConfiguracionVisitas', 'tarifa_por_visita', 'servicio_visitas'),
    ('entrenamiento', 'Entrenamiento', 'Una sesión por día', 'ConfiguracionEntrenamiento', 'tarifa_base_sesion', 'servicio_entrenamiento'),
]
ICONO = {'hospedaje': 'bed-double', 'cuidado_casa': 'house-heart', 'guarderia': 'sun', 'paseos': 'footprints',
         'visitas': 'door-open', 'entrenamiento': 'graduation-cap'}


def _servicios(progreso, superamigo):
    from .host_registration import models as hm
    lista = []
    for tipo, nombre, desc, modelo, campo, flag in SERVICIOS:
        if not getattr(progreso, flag, False):
            continue
        cfg = getattr(hm, modelo).objects.filter(user=superamigo).first()
        precio = getattr(cfg, campo, None) if cfg else None
        if not precio:
            continue
        lista.append({'tipo': tipo, 'nombre': nombre, 'descripcion': desc, 'precio': float(precio),
                      'unidad': rp.UNIDAD[tipo][0], 'icono': ICONO[tipo], 'por_noche': tipo in rp.POR_NOCHE})
    return lista


def _bloqueados(superamigo):
    from .host_registration.models import DisponibilidadHost, SolicitudReserva
    hoy = datetime.date.today()
    dias = set(DisponibilidadHost.objects.filter(user=superamigo, fecha__gte=hoy).values_list('fecha', flat=True))
    for ini, fin in (SolicitudReserva.objects.filter(superamigo=superamigo, estado__in=['aceptada', 'en_progreso'], fecha_fin__gte=hoy)
                     .values_list('fecha_inicio', 'fecha_fin')):
        d = max(ini, hoy)
        while d <= fin:
            dias.add(d)
            d += datetime.timedelta(days=1)
    return dias


def _telefono(txt):
    d = re.sub(r'\D', '', txt or '')
    if d.startswith('56') and len(d) == 11:
        d = d[2:]
    return d


def _enviar_correos(request, solicitud, superamigo, mascotas, duracion):
    nombres = [f'{m.nombre_mascota} ({m.tipo_mascota} - {m.raza})' for m in mascotas]
    base = {
        'reserva_id': solicitud.numero_reserva, 'servicio_nombre': solicitud.get_servicio_tipo_display(),
        'fecha_inicio': fecha_larga(solicitud.fecha_inicio), 'fecha_fin': fecha_larga(solicitud.fecha_fin),
        'hora_inicio': solicitud.hora_inicio, 'hora_fin': solicitud.hora_fin, 'noches': solicitud.noches, 'duracion': duracion,
        'numero_mascotas': solicitud.numero_mascotas, 'mascotas': nombres, 'precio_total': solicitud.precio_total,
        'precio_total_formateado': f'${int(solicitud.precio_total):,} CLP'.replace(',', '.'),
    }
    envios = [
        ('emails/nueva_solicitud_reserva.html', superamigo.email,
         f'{request.user.get_full_name() or request.user.username} quiere reservar contigo · Solicitud #{solicitud.numero_reserva}',
         dict(base, superamigo_nombre=superamigo.first_name or superamigo.username,
              cliente_nombre=request.user.get_full_name() or request.user.username, mensaje_cliente=solicitud.mensaje_cliente,
              dashboard_url=request.build_absolute_uri(reverse('superamigo:reservas')))),
        ('emails/confirmacion_solicitud_cliente.html', request.user.email,
         f'Enviamos tu solicitud a {superamigo.get_full_name() or superamigo.username} · #{solicitud.numero_reserva}',
         dict(base, cliente_nombre=request.user.first_name or request.user.username,
              superamigo_nombre=superamigo.get_full_name() or superamigo.username,
              dashboard_url=request.build_absolute_uri(reverse('reservas_usuario')))),
    ]
    for plantilla, para, asunto, ctx in envios:
        if not para:
            continue
        try:
            m = EmailMultiAlternatives(asunto, f'Solicitud de reserva #{solicitud.numero_reserva}', settings.DEFAULT_FROM_EMAIL, [para])
            m.attach_alternative(render_to_string(plantilla, ctx), 'text/html')
            m.send(fail_silently=False)
        except Exception:
            logger.exception('No se pudo enviar %s para la solicitud %s', plantilla, solicitud.pk)

    # aviso interno al equipo: nueva solicitud en el panel
    from .utils.email_utils import notificar_admin
    notificar_admin(
        titulo=f'Nueva solicitud #{solicitud.numero_reserva}',
        intro='Acaba de llegar una solicitud de reserva nueva.',
        filas=[('Servicio', solicitud.get_servicio_tipo_display()),
               ('Cliente', f'{request.user.get_full_name() or request.user.username} · {request.user.email}'),
               ('SuperAmigo', f'{superamigo.get_full_name() or superamigo.username} · {superamigo.email}'),
               ('Fechas', f'{fecha_larga(solicitud.fecha_inicio)} → {fecha_larga(solicitud.fecha_fin)}'),
               ('Total', base['precio_total_formateado'])],
        cita=solicitud.mensaje_cliente or None,
        boton_path='/administrador/reservas/?estado=pendiente', boton_texto='Ver en el panel',
        etiqueta='NUEVA RESERVA')


def solicitar_reserva(request, user_id):
    from .archivos.models import PerfilPublicoExtra
    from .host_registration.models import FotoGaleriaHost, InformacionBasicaHost, ProgresoRegistroHost, SolicitudReserva

    if PerfilPublicoExtra.objects.filter(user_id=user_id, es_ejemplo=True).exists():
        messages.info(request, 'Este es un perfil de ejemplo y todavía no recibe reservas.')
        return redirect('perfil_superamigo', user_id=user_id)
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path(), reverse('login'))
    progreso = ProgresoRegistroHost.objects.filter(user_id=user_id, estado_actual='aprobado').select_related('user').first()
    if not progreso:
        raise Http404('SuperAmigo no encontrado')
    superamigo = progreso.user
    if superamigo == request.user:
        messages.info(request, 'No puedes reservar contigo mismo.')
        return redirect('perfil_superamigo', user_id=user_id)

    info = InformacionBasicaHost.objects.filter(user=superamigo).first()
    servicios = _servicios(progreso, superamigo)
    bloqueados = _bloqueados(superamigo)
    perfil, _ = UserProfile.objects.get_or_create(user=request.user)
    mascotas = list(Mascota.objects.filter(user=request.user).order_by('id'))
    fotos = {}
    for f in MascotaFoto.objects.filter(mascota__in=mascotas).order_by('id'):
        if f.imagen and f.mascota_id not in fotos and not f.imagen.name.endswith('default.jpg'):
            fotos[f.mascota_id] = f.imagen.url

    errores, datos = {}, {}
    if request.method == 'POST':
        P = request.POST
        datos = {k: P.get(k, '') for k in ('servicio_tipo', 'fecha_inicio', 'fecha_fin', 'hora_inicio', 'hora_fin',
                                          'telefono_cliente', 'mensaje_cliente', 'detalles_mascotas')}
        datos['mascotas'] = [int(x) for x in P.getlist('mascotas_seleccionadas') if str(x).isdigit()]
        servicio = next((s for s in servicios if s['tipo'] == datos['servicio_tipo']), None)
        if not servicio:
            errores['servicio'] = 'Elige uno de los servicios del SuperAmigo.'
        inicio, fin, err = rp.validar_fechas(datos['servicio_tipo'], datos['fecha_inicio'], datos['fecha_fin'], bloqueados)
        if err:
            errores['fechas'] = err
        hora_ini = datos['hora_inicio'] if re.fullmatch(r'\d{2}:\d{2}', datos['hora_inicio']) else None
        hora_fin = datos['hora_fin'] if re.fullmatch(r'\d{2}:\d{2}', datos['hora_fin']) else None
        elegidas = [m for m in mascotas if m.id in datos['mascotas']]
        if not elegidas:
            errores['mascotas'] = ('Elige para qué mascota es la reserva.' if mascotas
                                   else 'Agrega a tu mascota para que el SuperAmigo sepa a quién cuidará.')
        telefono = _telefono(datos['telefono_cliente'])
        if len(telefono) != 9:
            errores['telefono'] = 'Escribe un celular de 9 dígitos, por ejemplo 9 1234 5678.'
        mensaje = (datos['mensaje_cliente'] or '').strip()[:2000]
        if len(mensaje) < 10:
            errores['mensaje'] = 'Escribe un mensaje corto para presentarte (mínimo 10 caracteres).'

        if not errores:
            calc = rp.calcular(servicio['tipo'], servicio['precio'], inicio, fin, hora_ini, hora_fin, len(elegidas))
            notas = (datos['detalles_mascotas'] or '').strip()[:2000]
            resumen = 'Mascotas: ' + ', '.join(f'{m.nombre_mascota} ({m.tipo_mascota} - {m.raza})' for m in elegidas)
            solicitud = SolicitudReserva.objects.create(
                cliente=request.user, superamigo=superamigo, servicio_tipo=servicio['tipo'],
                fecha_inicio=inicio, fecha_fin=fin, hora_inicio=hora_ini, hora_fin=hora_fin,
                numero_mascotas=len(elegidas), detalles_mascotas=resumen + ('\n\n' + notas if notas else ''),
                telefono_cliente=telefono, mensaje_cliente=mensaje,
                precio_base=calc['subtotal_servicio'], precio_upgrades=0, precio_total=calc['precio_total'],
                noches=calc['noches'], horas_adicionales=calc['horas_adicionales'], precio_por_noche=servicio['precio'],
                precio_horas_adicionales=calc['precio_horas_adicionales'], tarifa_servicio=calc['tarifa_servicio'],
                detalles_calculo=dict(calc, servicio=servicio['tipo']), estado='pendiente',
            )
            solicitud.mascotas.set(elegidas)
            if telefono and not perfil.phone_number:
                perfil.phone_number = telefono
                perfil.save(update_fields=['phone_number'])
            _enviar_correos(request, solicitud, superamigo, elegidas, calc['unidades_txt'])
            messages.success(request, f'Solicitud enviada a {superamigo.first_name or "tu SuperAmigo"}. Te avisaremos por correo cuando responda.')
            return redirect('reservas_usuario')

    pedido = datos.get('servicio_tipo') or request.GET.get('servicio', '')
    servicio_inicial = pedido if any(s['tipo'] == pedido for s in servicios) else (servicios[0]['tipo'] if servicios else '')
    if not datos:
        datos = {'telefono_cliente': perfil.phone_number or '',
                 'mascotas': [mascotas[0].id] if len(mascotas) == 1 else []}
    foto = (FotoGaleriaHost.objects.filter(user=superamigo).order_by('-es_foto_principal', 'id').first())
    return render(request, 'abcpet_app/solicitar_reserva.html', {
        'superamigo': superamigo,
        'info_basica': info,
        'foto_host': foto.imagen.url if foto and foto.imagen else '',
        'servicios': servicios,
        'servicio_inicial': servicio_inicial,
        'mascotas': [{'id': m.id, 'nombre': m.nombre_mascota, 'tipo': m.tipo_mascota, 'raza': m.raza,
                      'foto': fotos.get(m.id), 'elegida': m.id in datos.get('mascotas', [])} for m in mascotas],
        'datos': datos,
        'errores': errores,
        'bloqueados': sorted(d.isoformat() for d in bloqueados),
        'tarifa': rp.TARIFA_SERVICIO,
        'max_dias': rp.MAX_DIAS,
        'unidades': {k: list(v) for k, v in rp.UNIDAD.items()},
    }, status=400 if errores else 200)


# ================================================================ detalle de la reserva + chat
CHILE = ZoneInfo('America/Santiago')
# La pantalla de aceptación siempre le ha mostrado al SuperAmigo el 75 % del subtotal del servicio
# (la tarifa de servicio va completa a ABCPet).
COMISION_ABCPET = Decimal('0.25')
ABIERTOS = ('pendiente', 'confirmada_host')
PAGADOS = ('aceptada', 'completada')
CERRADOS = ('rechazada', 'cancelada')
MAX_MENSAJE = 2000
_PAGO_LEGADO = re.compile(r'Monto Total Pagado:\*\*\s*\$([\d.,]+)')


def _clp(n):
    return '$' + f'{int(round(float(n or 0))):,}'.replace(',', '.')


def _cuando(dias):
    return 'hoy' if dias == 0 else 'mañana' if dias == 1 else f'en {dias} días'


def _msg(m, user, pagada):
    """Mensaje listo para el chat. Los avisos automáticos de pago se muestran como tarjeta de sistema."""
    local = m.fecha_envio.astimezone(CHILE)
    texto = m.contenido or ''
    sistema = None
    if pagada:
        if texto.startswith('Pago confirmado\n'):
            sistema = {'titulo': 'Pago confirmado', 'detalle': texto.split('\n')[1].strip()}
        elif 'PAGO CONFIRMADO EXITOSAMENTE' in texto[:60]:
            monto = _PAGO_LEGADO.search(texto)
            sistema = {'titulo': 'Pago confirmado',
                       'detalle': ('$' + monto.group(1).replace(',', '.') + ' CLP · ' if monto else '') + 'Webpay Plus'}
    return {'id': m.id, 'texto': '' if sistema else texto, 'mio': m.remitente_id == user.id, 'hora': local.strftime('%H:%M'),
            'dia': local.date().isoformat(), 'leido': m.leido, 'sistema': sistema}


def _participante(request, solicitud_id):
    """(solicitud, es_host) o (None, None) si no existe o el usuario no participa."""
    from .host_registration.models import SolicitudReserva
    s = SolicitudReserva.objects.select_related('cliente', 'superamigo').filter(pk=solicitud_id).first()
    if not s or request.user.id not in (s.cliente_id, s.superamigo_id):
        return None, None
    return s, request.user.id == s.superamigo_id


@require_http_methods(['GET', 'POST'])
def reserva_mensajes(request, solicitud_id):
    """Chat de la reserva. GET ?desde=<id> trae lo nuevo; POST mensaje=<texto> envía."""
    from .host_registration.models import MensajeSolicitud
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Inicia sesión para continuar.'}, status=401)
    s, es_host = _participante(request, solicitud_id)
    if not s:
        return JsonResponse({'success': False, 'error': 'Reserva no encontrada.'}, status=404)
    pagada = s.estado in PAGADOS
    if request.method == 'POST':
        if s.estado in CERRADOS:
            return JsonResponse({'success': False, 'error': 'Esta conversación está cerrada.'}, status=400)
        texto = (request.POST.get('mensaje') or '').strip()
        if not texto:
            return JsonResponse({'success': False, 'error': 'Escribe un mensaje.'}, status=400)
        if len(texto) > MAX_MENSAJE:
            return JsonResponse({'success': False, 'error': f'El mensaje es muy largo (máximo {MAX_MENSAJE} caracteres).'}, status=400)
        hace_un_min = timezone.now() - datetime.timedelta(minutes=1)
        if MensajeSolicitud.objects.filter(solicitud=s, remitente=request.user, fecha_envio__gte=hace_un_min).count() >= 20:
            return JsonResponse({'success': False, 'error': 'Vas muy rápido. Espera un momento.'}, status=429)
        m = MensajeSolicitud.objects.create(solicitud=s, remitente=request.user, contenido=texto)
        return JsonResponse({'success': True, 'mensaje': _msg(m, request.user, pagada)})

    try:
        desde = max(0, int(request.GET.get('desde') or 0))
    except ValueError:
        desde = 0
    nuevos = list(MensajeSolicitud.objects.filter(solicitud=s, id__gt=desde).order_by('id')[:200])
    if any(not m.leido and m.remitente_id != request.user.id for m in nuevos):
        MensajeSolicitud.objects.filter(solicitud=s, leido=False).exclude(remitente=request.user).update(leido=True)
    leido_hasta = (MensajeSolicitud.objects.filter(solicitud=s, remitente=request.user, leido=True)
                   .order_by('-id').values_list('id', flat=True).first()) or 0
    otro_at = s.cliente_escribiendo_at if es_host else s.superamigo_escribiendo_at
    return JsonResponse({
        'success': True, 'mensajes': [_msg(m, request.user, pagada) for m in nuevos], 'leido_hasta': leido_hasta,
        'escribiendo': bool(otro_at and otro_at >= timezone.now() - datetime.timedelta(seconds=6)), 'estado': s.estado,
    })


def _estado_ui(s, es_host):
    otro = (s.cliente if es_host else s.superamigo).first_name or ('el cliente' if es_host else 'tu SuperAmigo')
    hoy = datetime.date.today()
    e = s.estado
    if e == 'pendiente':
        r = (('Por responder', 'amber', 'clock', f'{otro} espera tu respuesta', 'Revisa los detalles y acepta si puedes cuidar esos días.')
             if es_host else
             ('Esperando respuesta', 'amber', 'clock', f'Esperando la respuesta de {otro}',
              'Te avisaremos por correo cuando responda. Mientras tanto pueden conversar por el chat.'))
    elif e == 'confirmada_host':
        r = (('Esperando pago', 'sky', 'hourglass', f'Esperando el pago de {otro}', 'Ya aceptaste. La reserva queda confirmada cuando pague.')
             if es_host else
             ('Lista para pagar', 'brand', 'credit-card', f'{otro} aceptó tu solicitud', 'Paga para dejar la reserva confirmada.'))
    elif e == 'confirmada_cliente':
        r = ('En proceso', 'sky', 'hourglass', 'Reserva en proceso', '')
    elif e == 'aceptada' and s.fecha_fin < hoy:
        r = ('Finalizada', 'ink', 'flag', 'El servicio terminó', 'Gracias por confiar en ABCPet.')
    elif e == 'aceptada' and s.fecha_inicio <= hoy:
        r = ('En curso', 'teal', 'circle-check', 'Reserva en curso', 'Cualquier novedad, escríbanse por el chat.')
    elif e == 'aceptada':
        r = ('Confirmada', 'teal', 'circle-check', 'Reserva confirmada y pagada', 'Comienza ' + _cuando((s.fecha_inicio - hoy).days) + '.')
    elif e == 'completada':
        r = ('Completada', 'ink', 'flag', 'Reserva completada', 'Gracias por confiar en ABCPet.')
    elif e == 'rechazada':
        r = (('Rechazada', 'mute', 'circle-x', 'Rechazaste esta solicitud', 'Las fechas quedaron libres en tu calendario.')
             if es_host else
             ('No aceptada', 'mute', 'circle-x', f'{otro} no pudo aceptar', 'No se hizo ningún cobro. Puedes buscar otro SuperAmigo para esas fechas.'))
    else:
        r = ('Cancelada', 'mute', 'ban', (f'{otro} canceló la solicitud' if es_host else 'Cancelaste esta solicitud'),
             'No se hizo ningún cobro.')
    return dict(zip(('etiqueta', 'tono', 'icono', 'titulo', 'texto'), r))


def _edad_txt(f):
    if not f:
        return ''
    hoy = datetime.date.today()
    meses = (hoy.year - f.year) * 12 + hoy.month - f.month - (hoy.day < f.day)
    if meses < 0:
        return ''
    if meses < 12:
        return f'{meses} mes' + ('' if meses == 1 else 'es')
    return f'{meses // 12} año' + ('' if meses // 12 == 1 else 's')


def _fichas(mascotas):
    fotos = {}
    for f in MascotaFoto.objects.filter(mascota__in=mascotas).order_by('id'):
        if f.imagen and not f.imagen.name.endswith('default.jpg'):
            fotos.setdefault(f.mascota_id, []).append(f.imagen.url)
    horas = {'Manana': 'Mañana', 'Tarde': 'Tarde', 'Noche': 'Noche'}
    out = []
    for m in mascotas:
        try:
            comidas = [horas.get(str(h), str(h)) for h in (m.horario_alimentacion or [])]
        except TypeError:
            comidas = []
        out.append({
            'id': m.id, 'nombre': m.nombre_mascota, 'tipo': m.tipo_mascota, 'raza': m.raza or '', 'edad': _edad_txt(m.fecha_adopcion_nacimiento),
            'peso': (f'{float(m.peso):g}'.replace('.', ',') + ' kg') if m.peso else '', 'sexo': m.sexo or '',
            'esterilizado': bool(m.esterilizado_castrado), 'microchip': bool(m.con_microchip),
            'ninos': bool(m.amigable_con_ninos), 'perros': bool(m.amigable_con_perros),
            'energia': m.get_nivel_energia_display() if m.nivel_energia else '', 'comidas': ', '.join(comidas),
            'solo': m.get_puede_dejar_solo_display() if m.puede_dejar_solo else '',
            'medicacion': bool(m.consume_medicacion), 'medicamentos': m.medicamentos or '', 'dosis': m.detalles_medicacion or '',
            'veterinaria': m.informacion_veterinaria or '', 'seguro': m.proveedor_seguro_mascotas or '',
            'sobre': m.sobre_tu_mascota or '', 'notas': m.algo_mas_ninera_deba_saber or '',
            'fotos': fotos.get(m.id, []), 'foto': (fotos.get(m.id) or [''])[0],
        })
    return out


def _liberar_fechas(s):
    """Quita del calendario del SuperAmigo solo los días que bloqueó esta reserva."""
    from .host_registration.models import DisponibilidadHost
    DisponibilidadHost.objects.filter(user=s.superamigo, fecha__range=(s.fecha_inicio, s.fecha_fin),
                                      motivo=f'Reserva #{s.numero_reserva}').delete()


def _duracion(s):
    """(texto de duración, unidades cobradas) según lo que realmente se cobró."""
    dc = s.detalles_calculo or {}
    if dc.get('unidades_txt'):
        return dc['unidades_txt'], int(dc.get('unidades') or 0)
    unit, n = float(s.precio_por_noche or 0), max(1, s.numero_mascotas or 1)
    base = float(s.precio_base or 0) - float(s.precio_horas_adicionales or 0)
    u = int(round(base / (unit * n))) if unit else 0
    return rp.unidades_txt(s.servicio_tipo, u if u >= 1 else s.calcular_dias()), u


def _aceptar(request, s):
    from .host_registration.models import DisponibilidadHost
    s.confirmar_host()
    s.fecha_respuesta = timezone.now()
    s.save(update_fields=['fecha_respuesta'])
    d = s.fecha_inicio
    while d <= s.fecha_fin:
        DisponibilidadHost.objects.get_or_create(user=s.superamigo, fecha=d, defaults={'motivo': f'Reserva #{s.numero_reserva}'})
        d += datetime.timedelta(days=1)
    if not s.cliente.email:
        return
    try:
        ctx = {
            'cliente_nombre': s.cliente.first_name or s.cliente.username, 'superamigo_nombre': s.superamigo.get_full_name() or s.superamigo.username,
            'reserva_id': s.numero_reserva, 'servicio_nombre': s.get_servicio_tipo_display(),
            'fecha_inicio': fecha_larga(s.fecha_inicio), 'fecha_fin': fecha_larga(s.fecha_fin), 'hora_inicio': s.hora_inicio, 'hora_fin': s.hora_fin,
            'noches': s.noches, 'duracion': _duracion(s)[0], 'numero_mascotas': s.numero_mascotas,
            'mascotas': [f'{m.nombre_mascota} ({m.tipo_mascota} - {m.raza})' for m in s.mascotas.all()],
            'precio_total_formateado': _clp(rp.total_a_cobrar(s)) + ' CLP',
            'reserva_url': request.build_absolute_uri(reverse('detalle_reserva', args=[s.id])),
        }
        m = EmailMultiAlternatives(f'¡{ctx["superamigo_nombre"]} aceptó tu reserva! · #{s.numero_reserva}',
                                   f'Tu reserva #{s.numero_reserva} fue aceptada.', settings.DEFAULT_FROM_EMAIL, [s.cliente.email])
        m.attach_alternative(render_to_string('emails/reserva_aceptada_cliente.html', ctx), 'text/html')
        m.send(fail_silently=False)
    except Exception:
        logger.exception('No se pudo avisar al cliente de la aceptación de la reserva %s', s.pk)


def detalle_reserva(request, solicitud_id):
    from .host_registration.models import FotoGaleriaHost, InformacionBasicaHost, MensajeSolicitud, SolicitudReserva
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path(), reverse('login'))
    get_object_or_404(SolicitudReserva, pk=solicitud_id)
    s, es_host = _participante(request, solicitud_id)
    if not s:
        messages.error(request, 'No tienes acceso a esa reserva.')
        return redirect('dashboard')
    user = request.user

    if request.method == 'POST':
        accion = request.POST.get('accion', '')
        if accion == 'aceptar' and es_host and s.estado == 'pendiente':
            _aceptar(request, s)
            messages.success(request, f'Aceptaste la solicitud. Le avisamos a {s.cliente.first_name or "tu cliente"} para que pague.')
        elif accion == 'rechazar' and es_host and s.estado in ABIERTOS:
            s.rechazar(' '.join((request.POST.get('motivo') or '').split())[:500])
            _liberar_fechas(s)
            messages.info(request, 'Rechazaste la solicitud. Las fechas quedaron libres.')
        elif accion == 'cancelar' and not es_host and s.estado in ABIERTOS:
            s.estado = 'cancelada'
            s.fecha_respuesta = timezone.now()
            s.save(update_fields=['estado', 'fecha_respuesta', 'fecha_actualizacion'])
            _liberar_fechas(s)
            messages.info(request, 'Cancelaste la solicitud. No se hizo ningún cobro.')
        else:
            messages.error(request, 'Esa acción ya no está disponible para esta reserva.')
        return redirect('detalle_reserva', solicitud_id=s.id)

    pagada = s.estado in PAGADOS
    otro = s.cliente if es_host else s.superamigo
    MensajeSolicitud.objects.filter(solicitud=s, leido=False).exclude(remitente=user).update(leido=True)
    mensajes = [_msg(m, user, pagada) for m in MensajeSolicitud.objects.filter(solicitud=s).order_by('id')]
    if (s.mensaje_cliente or '').strip():
        creada = s.fecha_creacion.astimezone(CHILE)
        mensajes.insert(0, {'id': 0, 'texto': s.mensaje_cliente.strip(), 'mio': not es_host, 'hora': creada.strftime('%H:%M'),
                            'dia': creada.date().isoformat(), 'leido': True, 'sistema': None, 'inicial': True})

    info = InformacionBasicaHost.objects.filter(user=s.superamigo).first()
    if es_host:
        perfil_otro = UserProfile.objects.filter(user=otro).first()
        foto_otro = perfil_otro.profile_picture.url if perfil_otro and perfil_otro.profile_picture else ''
    else:
        f = FotoGaleriaHost.objects.filter(user=otro).order_by('-es_foto_principal', 'id').first()
        foto_otro = f.imagen.url if f and f.imagen else ''

    elegidas = list(s.mascotas.all().order_by('id'))
    mascotas = _fichas(elegidas or (list(Mascota.objects.filter(user=s.cliente).order_by('id')) if es_host else []))

    hoy = datetime.date.today()
    duracion, unidades = _duracion(s)
    n = max(1, s.numero_mascotas or 1)
    horas = float(s.precio_horas_adicionales or 0)
    base = float(s.precio_base or 0)
    total = rp.total_a_cobrar(s)
    descuento = int(float(s.precio_total or 0)) - total
    precio = {
        'linea': (f'{_clp(s.precio_por_noche)} × {rp.unidades_txt(s.servicio_tipo, unidades)}' + (f' × {n} mascotas' if n > 1 else ''))
                 if unidades >= 1 and s.precio_por_noche else s.get_servicio_tipo_display(),
        'servicio': base - horas, 'horas': horas, 'horas_txt': f'{float(s.horas_adicionales or 0):g}'.replace('.', ','),
        'tarifa': float(s.tarifa_servicio or 0), 'descuento': descuento if descuento > 0 else 0, 'codigo': s.codigo_promocional or '',
        'total': total, 'subtotal': base, 'ganancia': int(Decimal(str(base)) * (1 - COMISION_ABCPET)),
        'comision': int(Decimal(str(base)) * COMISION_ABCPET), 'comision_pct': int(COMISION_ABCPET * 100),
    }

    contacto = None
    if es_host and s.estado in ('confirmada_host',) + PAGADOS:
        contacto = {'telefono': _telefono(s.telefono_cliente), 'email': s.cliente.email if pagada else '', 'direccion': ''}
    elif not es_host and pagada and info:
        contacto = {'telefono': _telefono(info.telefono), 'email': s.superamigo.email,
                    'direccion': ', '.join(x for x in (info.direccion, info.comuna) if x)}
    if contacto and not (contacto['telefono'] or contacto['email'] or contacto['direccion']):
        contacto = None

    acepto = s.estado in ('confirmada_host', 'confirmada_cliente') + PAGADOS
    pasos = [
        {'txt': 'Solicitud enviada', 'ok': True, 'fecha': s.fecha_creacion},
        {'txt': f'{s.superamigo.first_name or "El SuperAmigo"} acepta', 'ok': acepto, 'fecha': (s.fecha_confirmacion_host or s.fecha_respuesta) if acepto else None},
        {'txt': 'Pago confirmado', 'ok': pagada, 'fecha': s.fecha_confirmacion_cliente if pagada else None},
        {'txt': 'Servicio realizado', 'ok': s.estado == 'completada' or (pagada and s.fecha_fin < hoy), 'fecha': None},
    ]
    solapadas = 0
    if es_host and s.estado == 'pendiente':
        solapadas = (SolicitudReserva.objects.filter(superamigo=s.superamigo, estado__in=('confirmada_host', 'aceptada'),
                                                     fecha_inicio__lte=s.fecha_fin, fecha_fin__gte=s.fecha_inicio).exclude(pk=s.pk).count())
    nombre_mascota = mascotas[0]['nombre'] if mascotas else 'tu mascota'
    if s.estado in CERRADOS:
        sugerencias = []
    elif es_host:
        sugerencias = [f'¡Hola {s.cliente.first_name}! Encantado de cuidar a {nombre_mascota}.', '¿A qué hora te acomoda la entrega?',
                       '¿Tiene alguna rutina o cuidado especial?']
    else:
        sugerencias = ['¿A qué hora puedo llevarlo?', '¿Qué debo llevar?', '¿Me puedes enviar fotos durante el cuidado?']

    notas = (s.detalles_mascotas or '').strip()
    if notas.startswith('Mascotas:'):
        notas = notas.split('\n\n', 1)[1].strip() if '\n\n' in notas else ''
    return render(request, 'abcpet_app/detalle_reserva.html', {
        's': s, 'es_host': es_host, 'otro': otro, 'foto_otro': foto_otro, 'info_host': info,
        'estado': _estado_ui(s, es_host), 'pasos': pasos, 'cerrada': s.estado in CERRADOS, 'pagada': pagada,
        'mensajes': mensajes, 'ultimo_id': max([m['id'] for m in mensajes] or [0]), 'sugerencias': sugerencias,
        'mascotas': mascotas, 'mascotas_de_reserva': bool(elegidas), 'duracion': duracion, 'precio': precio, 'contacto': contacto,
        'notas': notas, 'solapadas': solapadas,
        'puede_aceptar': es_host and s.estado == 'pendiente', 'puede_rechazar': es_host and s.estado in ABIERTOS,
        'puede_cancelar': not es_host and s.estado in ABIERTOS, 'puede_pagar': not es_host and s.estado == 'confirmada_host',
        'accion_pendiente': (es_host and s.estado == 'pendiente') or (not es_host and s.estado == 'confirmada_host'),
        'volver_url': reverse('reservas_superamigo') if es_host else reverse('reservas_usuario'),
        'max_mensaje': MAX_MENSAJE,
    })
