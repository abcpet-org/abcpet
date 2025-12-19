#!/usr/bin/env python3
"""
Script de prueba para enviar email de bienvenida
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.utils.email_utils import send_welcome_email

User = get_user_model()

print("=" * 60)
print("🧪 TEST DE EMAIL DE BIENVENIDA")
print("=" * 60)

# Buscar usuario
email = 'prfulle@gmail.com'
try:
    user = User.objects.get(email=email)
    print(f"✅ Usuario encontrado: {user.first_name} {user.last_name}")
except User.DoesNotExist:
    print(f"❌ Usuario no encontrado")
    exit(1)

print(f"\n📧 Enviando email de bienvenida a: {email}")
print(f"👤 Usuario: {user.first_name} {user.last_name}")
print("\n" + "=" * 60)

# Enviar el email de bienvenida
success = send_welcome_email(user)

if success:
    print("\n" + "=" * 60)
    print("✅ EMAIL DE BIENVENIDA ENVIADO")
    print("=" * 60)
    print(f"\n📨 Destinatario: {email}")
    print(f"📬 Remitente: abcpet <contacto@abcpet.cl>")
    print(f"📋 Asunto: ¡Bienvenido a abcpet! Tu cuenta está lista")
    print("\n💡 Revisa tu bandeja de entrada (y spam si no lo ves)")
    print("=" * 60)
else:
    print("\n" + "=" * 60)
    print(f"❌ ERROR AL ENVIAR EMAIL")
    print("=" * 60)
