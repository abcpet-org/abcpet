"""Fechas en español sin depender de LANGUAGE_CODE (el sitio corre con 'en-us')."""
import datetime
from zoneinfo import ZoneInfo

from django import template
from django.utils import timezone

from abcpet_app.utils.fechas import DIAS, MESES

register = template.Library()
CHILE = ZoneInfo('America/Santiago')


def _local(v):
    if isinstance(v, datetime.datetime):
        if timezone.is_aware(v):
            v = v.astimezone(CHILE)
        return v
    return v


@register.filter
def dia_mes(v):
    """21 nov"""
    v = _local(v)
    return f'{v.day} {MESES[v.month - 1][:3]}' if v else ''


@register.filter
def fecha_es(v):
    """21 nov 2026"""
    v = _local(v)
    return f'{v.day} {MESES[v.month - 1][:3]} {v.year}' if v else ''


@register.filter
def mes_corto(v):
    v = _local(v)
    return MESES[v.month - 1][:3] if v else ''


@register.filter
def mes_anio(v):
    """noviembre 2026"""
    v = _local(v)
    return f'{MESES[v.month - 1]} {v.year}' if v else ''


@register.filter
def dia_semana(v):
    """jue"""
    v = _local(v)
    return DIAS[v.weekday()][:3] if v else ''


@register.filter
def hora_cl(v):
    """14:05 en hora de Chile"""
    v = _local(v)
    return v.strftime('%H:%M') if isinstance(v, datetime.datetime) else ''
