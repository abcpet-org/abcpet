"""Cálculo del precio de una solicitud de reserva.

Es la única fuente de verdad: el total que se guarda aquí es el que después se cobra en WebPay.
La página de solicitud replica esta misma lógica en JS solo para mostrar el resumen en vivo.

Reglas
- Hospedaje y Cuidado en casa se cobran por noche: noches = días entre llegada y salida (mínimo 1).
  Si se retira más tarde que la hora de entrega, esas horas se cobran a precio_noche / 24.
- Guardería (por día), Paseos (por paseo), Visitas (por visita) y Entrenamiento (por sesión):
  una unidad por cada día del rango, ambos extremos incluidos.
- El precio se multiplica por el número de mascotas y se suma la tarifa de servicio fija.
"""
import datetime

TARIFA_SERVICIO = 4990
POR_NOCHE = ('hospedaje', 'cuidado_casa')
UNIDAD = {'hospedaje': ('noche', 'noches'), 'cuidado_casa': ('noche', 'noches'), 'guarderia': ('día', 'días'),
          'paseos': ('paseo', 'paseos'), 'visitas': ('visita', 'visitas'), 'entrenamiento': ('sesión', 'sesiones')}
MAX_DIAS = 60


def _minutos(hora):
    if isinstance(hora, datetime.time):
        return hora.hour * 60 + hora.minute
    try:
        h, m = str(hora).split(':')[:2]
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def unidades_txt(servicio, n):
    uno, varios = UNIDAD.get(servicio, ('día', 'días'))
    return f'{n} {uno if n == 1 else varios}'


def calcular(servicio, precio_unitario, fecha_inicio, fecha_fin, hora_inicio=None, hora_fin=None, n_mascotas=1):
    """Devuelve el desglose. Supone fechas ya validadas (fin >= inicio; fin > inicio si es por noche)."""
    precio = float(precio_unitario)
    n_mascotas = max(1, int(n_mascotas or 1))
    dias = (fecha_fin - fecha_inicio).days + 1
    horas_extra = 0.0
    if servicio in POR_NOCHE:
        unidades = max(1, dias - 1)
        mi, mf = _minutos(hora_inicio), _minutos(hora_fin)
        if mi is not None and mf is not None and mf > mi:
            horas_extra = round((mf - mi) / 60, 2)
    else:
        unidades = dias
    precio_horas = round(horas_extra * precio / 24)
    subtotal = round(precio * unidades * n_mascotas + precio_horas)
    return {
        'unidades': unidades,
        'unidades_txt': unidades_txt(servicio, unidades),
        'noches': unidades if servicio in POR_NOCHE else 0,
        'dias_calendario': dias,
        'precio_unitario': precio,
        'numero_mascotas': n_mascotas,
        'horas_adicionales': horas_extra,
        'precio_horas_adicionales': precio_horas,
        'subtotal_servicio': subtotal,
        'tarifa_servicio': TARIFA_SERVICIO,
        'precio_total': subtotal + TARIFA_SERVICIO,
    }


def validar_fechas(servicio, fecha_inicio_txt, fecha_fin_txt, bloqueados=(), hoy=None):
    """Devuelve (inicio, fin, error)."""
    hoy = hoy or datetime.date.today()
    try:
        inicio = datetime.date.fromisoformat((fecha_inicio_txt or '').strip())
        fin = datetime.date.fromisoformat((fecha_fin_txt or '').strip())
    except ValueError:
        return None, None, 'Elige las fechas en el calendario.'
    if inicio < hoy:
        return None, None, 'La fecha de inicio ya pasó. Elige una fecha desde hoy.'
    if fin < inicio:
        return None, None, 'La fecha de término debe ser posterior a la de inicio.'
    if servicio in POR_NOCHE and fin == inicio:
        return None, None, 'El hospedaje es por noche: elige al menos una noche (la salida debe ser otro día).'
    if (fin - inicio).days + 1 > MAX_DIAS:
        return None, None, f'Puedes solicitar hasta {MAX_DIAS} días por reserva.'
    ocupados = sorted(d for d in bloqueados if inicio <= d <= fin)
    if ocupados:
        lista = ', '.join(f'{d.day}/{d.month}' for d in ocupados[:4]) + ('…' if len(ocupados) > 4 else '')
        return None, None, f'El SuperAmigo no está disponible esos días ({lista}). Elige otras fechas.'
    return inicio, fin, None


def total_a_cobrar(solicitud):
    """Monto que se cobra en WebPay: el total, menos el descuento si se aplicó un código promocional."""
    if solicitud.codigo_promocional and solicitud.precio_con_descuento is not None:
        return int(solicitud.precio_con_descuento)
    return int(solicitud.precio_total or 0)
