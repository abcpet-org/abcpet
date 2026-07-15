from django.core.mail import send_mail, EmailMultiAlternatives
from django.urls import reverse
from django.conf import settings
from django.template.loader import render_to_string
from abcpet_app.models import EmailConfirmationToken
from abcpet_app.models import OTPCode
import random
import string  
from django.utils import timezone
from datetime import timedelta
import datetime
from smtplib import SMTPException

def send_confirmation_email(user):
    token = EmailConfirmationToken.objects.create(user=user)
    confirmation_link = settings.SITE_DOMAIN + reverse('confirm_email', args=[token.token])

    subject = 'Confirma tu cuenta ABCPet'
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]
    text_content = f'Please confirm your email address by clicking on this link: {confirmation_link}'
    html_content = render_to_string('emails/confirmation_email.html', {'confirmation_link': confirmation_link})

    email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
    email.attach_alternative(html_content, "text/html")
    email.send()
    
def send_otp_email(user):
    """
    Genera un código OTP de 4 dígitos y lo envía al correo del usuario
    utilizando una plantilla HTML elegante y minimalista.
    El código expira después de 10 minutos.
    """
    # Generar código OTP aleatorio de 4 dígitos
    otp_code = ''.join(random.choices(string.digits, k=4))

    # Calcular tiempo de expiración (10 minutos)
    expiry_time = timezone.now() + timedelta(minutes=10)
    
    # Guardar en la base de datos
    OTPCode.objects.filter(user=user, is_used=False).update(is_used=True)  # Invalidar códigos anteriores
    OTPCode.objects.create(
        user=user,
        code=otp_code,
        expires_at=expiry_time
    )
    
    # Preparar el correo con plantilla HTML
    subject = 'Código de verificación - abcpet'
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]
    
    # Contenido texto plano (alternativo para clientes que no soportan HTML)
    text_content = f"""
    ¡Hola {user.first_name}!
    
    Estás a un paso de acceder a ABCPet, la comunidad de cuidadores de mascotas más confiable de Chile.
    
    Tu código de verificación es: {otp_code}
    
    ⏱️ Este código expirará en 10 minutos.
    
    Si no has solicitado este código, puedes ignorar este mensaje de manera segura.
    
    Con cariño,
    El equipo de ABCPet 🐾
    
    ---
    ABCPet - Cuidado excepcional para tu mascota
    contacto@abcpet.cl
    """
    
    # Preparar el contexto para la plantilla HTML
    # Usar URL pública del logo de ABCPet
    logo_url = 'https://abcpet.co/static/abcpet_app/images/logo.png'
    
    context = {
        'user': user,
        'otp_code': otp_code,
        'login_url': settings.SITE_DOMAIN + reverse('login'),
        'current_year': datetime.datetime.now().year,
        'logo_url': logo_url
    }
    
    # Renderizar la plantilla HTML
    html_content = render_to_string('emails/otp_verification.html', context)
    
    # SIEMPRE mostrar el código en consola para desarrollo
    print("=" * 60)
    print(f"🔐 CÓDIGO OTP GENERADO")
    print(f"📧 Usuario: {user.email}")
    print(f"🔢 Código: {otp_code}")
    print(f"⏰ Expira: {expiry_time.strftime('%H:%M:%S')}")
    print("=" * 60)
    
    # Crear y enviar el correo
    try:
        email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
        email.attach_alternative(html_content, "text/html")
        email.send()
        print(f"✅ OTP enviado exitosamente a {user.email}")
        return otp_code
    except SMTPException as e:
        error_msg = str(e)
        print(f"❌ Error SMTP al enviar OTP: {error_msg}")
        
        # Si hay error de rate limit de Gmail, mostrar advertencia adicional
        if '450' in error_msg or 'rate' in error_msg.lower():
            print(f"⚠️  GMAIL RATE LIMIT DETECTADO")
            print(f"⚠️  Usa el código mostrado arriba: {otp_code}")
        
        # Aún así retornar el código para que el usuario pueda continuar
        return otp_code
    except Exception as e:
        print(f"❌ Error inesperado al enviar OTP: {e}")
        print(f"⚠️  Usa el código OTP: {otp_code}")
        return otp_code

def send_welcome_email(user):
    """
    Envía un email de bienvenida al usuario después de verificar su cuenta exitosamente.
    """
    # Asunto del correo
    subject = '¡Bienvenido a abcpet! Tu cuenta está lista'
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]
    
    # Contenido texto plano
    text_content = f"""
    ¡Hola {user.first_name}!
    
    ¡Bienvenido a abcpet! Tu cuenta ha sido creada exitosamente.
    
    Datos de tu cuenta:
    Usuario: {user.email}
    
    Ahora puedes:
    • Buscar cuidadores certificados para tu mascota
    • Crear el perfil de tus mascotas
    • Hacer reservas y gestionar tus servicios
    • Convertirte en Super Amigo y ofrecer tus servicios
    • Conectar con una comunidad que ama a los animales
    
    Comienza explorando nuestra plataforma y encuentra el cuidador perfecto para tu mejor amigo.
    
    ¡Gracias por confiar en abcpet!
    
    El equipo de abcpet 🐾
    
    ---
    abcpet - Cuidado de mascotas en Chile
    contacto@abcpet.cl
    """
    
    # URL del logo
    logo_url = 'https://abcpet.co/static/abcpet_app/images/logo.png'
    
    # Contexto para la plantilla
    context = {
        'user': user,
        'user_email': user.email,
        'dashboard_url': settings.SITE_DOMAIN + reverse('dashboard'),
        'current_year': datetime.datetime.now().year,
        'logo_url': logo_url
    }
    
    # Renderizar la plantilla HTML
    html_content = render_to_string('emails/welcome_email.html', context)
    
    print("=" * 60)
    print(f"📧 ENVIANDO EMAIL DE BIENVENIDA")
    print(f"👤 Usuario: {user.first_name} {user.last_name}")
    print(f"📬 Email: {user.email}")
    print("=" * 60)
    
    # Crear y enviar el correo
    try:
        email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
        email.attach_alternative(html_content, "text/html")
        email.send()
        print(f"✅ Email de bienvenida enviado exitosamente a {user.email}")
        return True
    except SMTPException as e:
        print(f"❌ Error SMTP al enviar email de bienvenida: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado al enviar email de bienvenida: {e}")
        return False
