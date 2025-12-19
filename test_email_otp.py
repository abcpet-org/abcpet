#!/usr/bin/env python3
"""
Script de prueba para enviar email OTP con el nuevo formato
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.utils.email_utils import send_otp_email

User = get_user_model()

print("=" * 60)
print("🧪 TEST DE EMAIL OTP CON NUEVO FORMATO")
print("=" * 60)

# Buscar o crear usuario de prueba
email = 'prfulle@gmail.com'
try:
    user = User.objects.get(email=email)
    print(f"✅ Usuario encontrado: {user.first_name} {user.last_name}")
except User.DoesNotExist:
    print(f"⚠️  Usuario no encontrado, creando usuario de prueba...")
    user = User.objects.create(
        email=email,
        username=email,
        first_name='Peter',
        last_name='Fulle'
    )
    print(f"✅ Usuario creado: {user.first_name} {user.last_name}")

print(f"\n📧 Enviando email OTP a: {email}")
print(f"👤 Usuario: {user.first_name} {user.last_name}")
print("\n" + "=" * 60)

# Enviar el OTP
try:
    otp_code = send_otp_email(user)
    print("\n" + "=" * 60)
    print("✅ EMAIL ENVIADO EXITOSAMENTE")
    print("=" * 60)
    print(f"\n🔐 Código OTP: {otp_code}")
    print(f"📨 Destinatario: {email}")
    print(f"📬 Remitente: ABCPet <contacto@abcpet.cl>")
    print(f"📋 Asunto: 🐾 Tu código de verificación ABCPet")
    print("\n💡 Revisa tu bandeja de entrada (y spam si no lo ves)")
    print("=" * 60)
except Exception as e:
    print("\n" + "=" * 60)
    print(f"❌ ERROR AL ENVIAR EMAIL: {e}")
    print("=" * 60)
    import traceback
    traceback.print_exc()
