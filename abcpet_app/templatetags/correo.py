"""Etiquetas para las plantillas de correo: URLs absolutas (los correos no tienen 'request')."""
from django import template
from django.conf import settings
from django.templatetags.static import static

register = template.Library()


def _base():
    return (getattr(settings, 'EMAIL_ASSET_BASE', '') or 'https://abcpet.cl').rstrip('/')


@register.simple_tag
def email_asset(path):
    """URL absoluta de un archivo estático, por ejemplo el logo."""
    return _base() + static(path)


@register.simple_tag
def sitio(path='/'):
    """URL absoluta dentro del sitio."""
    return _base() + (path if path.startswith('/') else '/' + path)
