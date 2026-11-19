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

    subject = 'Confirma tu correo · ABCPet'
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]
    text_content = (
        f'Hola{" " + user.first_name if user.first_name else ""}:\n\n'
        f'Confirma tu correo para activar tu cuenta en ABCPet abriendo este enlace:\n{confirmation_link}\n\n'
        'Si no creaste una cuenta en ABCPet, puedes ignorar este mensaje.\n\n'
        'ABCPet - Cuidado de mascotas en Chile\ncontacto@abcpet.cl'
    )
    html_content = render_to_string('emails/confirmation_email.html', {
        'confirmation_link': confirmation_link,
        'first_name': user.first_name,
    })

    email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
    email.attach_alternative(html_content, "text/html")
    email.send()
    
def send_otp_email(user):
    """
    Genera un código OTP de 6 dígitos y lo envía al correo del usuario
    utilizando una plantilla HTML elegante y minimalista.
    El código expira después de 10 minutos.
    """
    # Generar código OTP aleatorio de 4 dígitos
    import secrets
    otp_code = ''.join(secrets.choice(string.digits) for _ in range(6))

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
    subject = f'{otp_code} es tu código de verificación de ABCPet'
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]
    
    # Contenido texto plano (alternativo para clientes que no soportan HTML)
    text_content = f"""
    ¡Hola {user.first_name}!

    Estás a un paso de acceder a ABCPet, la comunidad de cuidadores de mascotas más confiable de Chile.

    Tu código de verificación es: {otp_code}

    Este código vence en 10 minutos.

    Si no has solicitado este código, puedes ignorar este mensaje de manera segura.

    Con cariño,
    El equipo de ABCPet

    ---
    ABCPet - Cuidado excepcional para tu mascota
    contacto@abcpet.cl
    """
    
    # Preparar el contexto para la plantilla HTML
    # Usar URL pública del logo de ABCPet
    logo_url = 'https://abcpet.cl/static/abcpet_app/images/email/abcpet-logo.png'
    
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
    # No se imprime el código: quedaría en los logs del servidor.
    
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
            pass
        
        # Aún así retornar el código para que el usuario pueda continuar
        return otp_code
    except Exception as e:
        print(f"❌ Error inesperado al enviar OTP: {e}")
        return otp_code

def send_welcome_email(user):
    """
    Envía un email de bienvenida al usuario después de verificar su cuenta exitosamente.
    """
    # Asunto del correo
    subject = f'Te damos la bienvenida a ABCPet, {user.first_name}'.rstrip(', ')
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]
    
    # Contenido texto plano
    text_content = f"""
    ¡Hola {user.first_name}!
    
    ¡Bienvenido a ABCPet! Tu cuenta ha sido creada exitosamente.
    
    Datos de tu cuenta:
    Usuario: {user.email}
    
    Ahora puedes:
    • Buscar cuidadores certificados para tu mascota
    • Crear el perfil de tus mascotas
    • Hacer reservas y gestionar tus servicios
    • Convertirte en Super Amigo y ofrecer tus servicios
    • Conectar con una comunidad que ama a los animales
    
    Comienza explorando nuestra plataforma y encuentra el cuidador perfecto para tu mejor amigo.
    
    ¡Gracias por confiar en ABCPet!

    El equipo de ABCPet

    ---
    ABCPet - Cuidado de mascotas en Chile
    contacto@abcpet.cl
    """
    
    # URL del logo
    logo_url = 'https://abcpet.cl/static/abcpet_app/images/email/abcpet-logo.png'
    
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


def notificar_admin(titulo, intro, filas=None, cita=None, boton_path='/administrador/',
                    boton_texto='Abrir el panel', etiqueta='AVISO DEL PANEL', asunto=None):
    """Aviso interno al equipo de ABCPet (reserva nueva, ticket nuevo, etc.). Nunca rompe el flujo."""
    import logging
    logger = logging.getLogger(__name__)
    try:
        base = (getattr(settings, 'EMAIL_ASSET_BASE', '') or 'https://abcpet.cl').rstrip('/')
        para = getattr(settings, 'EMAIL_HOST_USER', '') or 'contacto@abcpet.cl'
        texto = intro + '\n\n' + '\n'.join(f'{k}: {v}' for k, v in (filas or [])) + f'\n\n{base}{boton_path}'
        m = EmailMultiAlternatives(asunto or f'[Panel ABCPet] {titulo}', texto, settings.DEFAULT_FROM_EMAIL, [para])
        m.attach_alternative(render_to_string('emails/alerta_admin.html', {
            'titulo': titulo, 'intro': intro, 'filas': filas or [], 'cita': cita,
            'boton_url': base + boton_path, 'boton_texto': boton_texto, 'etiqueta': etiqueta,
        }), 'text/html')
        m.send(fail_silently=True)
    except Exception:
        logger.exception('No se pudo enviar el aviso interno "%s"', titulo)
