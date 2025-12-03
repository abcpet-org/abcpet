#!/usr/bin/env python3
"""
Script para crear un usuario de prueba para testing
"""

import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import UserProfile

User = get_user_model()

def create_test_user():
    """
    Crea un usuario de prueba para testing
    """
    
    print("🔧 CREANDO USUARIO DE PRUEBA")
    print("=" * 40)
    
    # Datos del usuario de prueba
    email = "test@abcpet.com"
    password = "test123456"
    first_name = "Usuario"
    last_name = "Prueba"
    
    try:
        # Verificar si ya existe
        if User.objects.filter(email=email).exists():
            print(f"✅ Usuario ya existe: {email}")
            user = User.objects.get(email=email)
        else:
            # Crear usuario
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                username=f"test_user_{User.objects.count() + 1}"
            )
            print(f"✅ Usuario creado: {email}")
        
        # Crear o actualizar perfil
        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={
                'rut': '12345678-9',
                'phone_number': '987654321',
                'country': 'Chile',
                'region': 'Metropolitana',
                'comuna': 'Las Condes',
                'calle_numero': 'Av. Test 123'
            }
        )
        
        if created:
            print("✅ Perfil de usuario creado")
        else:
            print("✅ Perfil de usuario ya existe")
        
        print("\n🎯 CREDENCIALES DE PRUEBA:")
        print(f"Email: {email}")
        print(f"Password: {password}")
        
        print("\n📋 INSTRUCCIONES:")
        print("1. Ve a: http://192.168.100.17:8003/login/")
        print(f"2. Ingresa email: {email}")
        print(f"3. Ingresa password: {password}")
        print("4. Después ve a: http://192.168.100.17:8003/register_host/")
        print("5. ¡Ahora verás la sección del álbum de fotos!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creando usuario: {e}")
        return False

if __name__ == "__main__":
    success = create_test_user()
    if success:
        print("\n✅ USUARIO DE PRUEBA LISTO")
    else:
        print("\n❌ ERROR CREANDO USUARIO")
