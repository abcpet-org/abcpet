#!/usr/bin/env python
"""
Script para crear superusuario en producción
"""
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser

def create_superuser():
    """Crear superusuario con credenciales predefinidas"""
    email = "admin@abcpet.co"
    password = "admin123456"
    
    # Verificar si ya existe
    if CustomUser.objects.filter(email=email).exists():
        print(f"❌ Usuario {email} ya existe")
        user = CustomUser.objects.get(email=email)
        print(f"   - ID: {user.id}")
        print(f"   - Superuser: {user.is_superuser}")
        print(f"   - Activo: {user.is_active}")
        return
    
    # Crear superusuario
    try:
        user = CustomUser.objects.create_user(
            email=email,
            password=password,
            first_name="Admin",
            last_name="ABC Pet",
            is_staff=True,
            is_superuser=True,
            is_active=True
        )
        
        print(f"✅ Superusuario creado exitosamente:")
        print(f"   - Email: {email}")
        print(f"   - Password: {password}")
        print(f"   - ID: {user.id}")
        
    except Exception as e:
        print(f"❌ Error creando superusuario: {e}")

if __name__ == "__main__":
    create_superuser()
