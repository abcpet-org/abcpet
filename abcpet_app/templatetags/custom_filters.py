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
    75% del subtotal (25% es comisión ABCPet)
    La tarifa administrativa la paga el cliente, NO se descuenta aquí
    """
    try:
        valor = Decimal(str(subtotal))
        # SuperAmigo recibe 75% del subtotal
        ganancia = valor * Decimal('0.75')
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

@register.filter(name='format_price_clp')
def format_price_clp(value):
    """Formatea un precio en formato CLP chileno: $28.000"""
    try:
        valor = int(float(value))
        formatted = f"{valor:,}".replace(',', '.')
        return f"${formatted}"
    except (ValueError, TypeError):
        return "$0"

@register.filter(name='mul')
def mul(value, arg):
    """Multiplica el valor por el argumento"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0
