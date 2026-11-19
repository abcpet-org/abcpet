"""Extras del panel de administración: montos CLP renderizados en servidor y pendientes del menú."""
from django import template

register = template.Library()


@register.filter
def clp(v):
    """$1.234.567 — siempre visible, sin depender de JavaScript."""
    try:
        n = int(round(float(v or 0)))
    except (TypeError, ValueError):
        return '—'
    s = f'{abs(n):,}'.replace(',', '.')
    return f'{"-" if n < 0 else ""}${s}'


@register.simple_tag
def pendientes_admin():
    """Contadores para los badges del menú lateral (3 consultas livianas)."""
    from abcpet_app.host_registration.models import ProgresoRegistroHost, SolicitudReserva
    from abcpet_app.models_soporte import Ticket
    return {
        'reservas': SolicitudReserva.objects.filter(estado='pendiente').count(),
        'hosts': ProgresoRegistroHost.objects.filter(estado_actual='pendiente_revision').count(),
        'tickets': Ticket.objects.exclude(estado__es_final=True).count(),
    }
