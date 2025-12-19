"""
Script para probar el email de reset de contraseña.

Para ejecutar este script:
1. Asegúrate de que el servidor Django esté corriendo
2. Ve a http://127.0.0.1:8000/reset_password/
3. Ingresa tu email: prfulle@gmail.com
4. Recibirás el email con el nuevo formato minimalista

O usa el siguiente código en el Django shell:

python manage.py shell

Luego ejecuta:

from abcpet_app.models import CustomUser
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
import datetime

# Simular envío
test_code = "12345678"
to_email = "prfulle@gmail.com"
site_url = "http://127.0.0.1:8000"
logo_url = f"{site_url}/static/abcpet_app/images/logo.png"

context = {
    'verification_code': test_code,
    'login_url': f"{site_url}/reset_password/",
    'logo_url': logo_url,
    'current_year': datetime.datetime.now().year
}

html_content = render_to_string('emails/reset_password_code.html', context)
text_content = f'Tu código: {test_code}'

email = EmailMultiAlternatives(
    'Restablecer contraseña - abcpet',
    text_content,
    'contacto@abcpet.cl',
    [to_email]
)
email.attach_alternative(html_content, "text/html")
email.send()
print("✅ Email enviado!")
"""

print("📧 Para probar el email de reset de contraseña:")
print("   1. Ve a: http://127.0.0.1:8000/reset_password/")
print("   2. Ingresa tu email: prfulle@gmail.com")
print("   3. Recibirás el email con el nuevo formato minimalista")
