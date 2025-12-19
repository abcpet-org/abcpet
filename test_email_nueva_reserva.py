"""
Script para probar el envío del email de nueva solicitud de reserva
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

# Datos de prueba
context = {
    'superamigo_nombre': 'Peter',
    'cliente_nombre': 'Carolina Martínez',
    'reserva_id': '3335174926',
    'servicio_nombre': 'Hospedaje',
    'fecha_inicio': '23 de diciembre de 2025',
    'fecha_fin': '30 de diciembre de 2025',
    'hora_inicio': '14:00',
    'hora_fin': '10:00',
    'noches': 7,
    'numero_mascotas': 2,
    'mascotas': [
        'Coco (Perro - Pastor Belga Malinois)',
        'Luna (Gato - Siamés)'
    ],
    'mensaje_cliente': 'Hola, me gustaría que cuides a mis mascotas durante las vacaciones de navidad. Son muy tranquilos y amigables con otros animales.',
    'precio_total': 346823,
    'precio_total_formateado': '$346.823 CLP',
    'logo_url': 'https://abcpet.co/static/abcpet_app/images/logo.png',
    'dashboard_url': 'http://127.0.0.1:8000/superamigo/reservas/',
    'current_year': timezone.now().year,
}

# Renderizar el HTML del email
html_content = render_to_string('emails/nueva_solicitud_reserva.html', context)

# Crear el subject del email
subject = f'Nueva solicitud de reservación ID: {context["reserva_id"]} de: {context["cliente_nombre"]}'

# Email de destino (cambiar por tu email)
destinatario = 'prfulle@gmail.com'

# Crear el email
email = EmailMultiAlternatives(
    subject=subject,
    body=f'Tienes una nueva solicitud de reserva #{context["reserva_id"]}',
    from_email=settings.DEFAULT_FROM_EMAIL,
    to=[destinatario]
)
email.attach_alternative(html_content, "text/html")

# Enviar
try:
    email.send()
    print(f"✅ Email de prueba enviado exitosamente a {destinatario}")
    print(f"📧 Subject: {subject}")
except Exception as e:
    print(f"❌ Error al enviar email: {str(e)}")
