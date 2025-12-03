from django import template
from decimal import Decimal

register = template.Library()

@register.filter(name='calcular_comision_25')
def calcular_comision_25(value):
    """Calcula el 25% de comisión"""
    try:
        valor = Decimal(str(value))
        comision = valor * Decimal('0.25')
        return round(comision, 0)
    except (ValueError, TypeError):
        return 0

@register.filter(name='calcular_ganancia_superamigo')
def calcular_ganancia_superamigo(subtotal):
    """
    Calcula lo que recibirá el SuperAmigo:
    Subtotal - 25% comisión - $4,990 tarifa
    """
    try:
        valor = Decimal(str(subtotal))
        comision = valor * Decimal('0.25')
        tarifa_admin = Decimal('4990')
        ganancia = valor - comision - tarifa_admin
        return round(ganancia, 0)
    except (ValueError, TypeError):
        return 0

@register.filter(name='format_currency')
def format_currency(value):
    """Formatea un número como moneda chilena"""
    try:
        valor = int(float(value))
        return f"{valor:,}".replace(',', '.')
    except (ValueError, TypeError):
        return "0"
