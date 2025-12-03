#!/usr/bin/env python
"""
Script para crear un superusuario para acceder al Super Admin Dashboard
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser, UserProfile

# Datos del superadmin
email = "admin@abcpet.com"
username = "superadmin"
password = "Admin123456"
first_name = "Super"
last_name = "Admin"

# Verificar si ya existe
if CustomUser.objects.filter(email=email).exists():
    print(f"❌ Ya existe un usuario con el email {email}")
    user = CustomUser.objects.get(email=email)
    
    # Actualizar a superuser si no lo es
    if not user.is_superuser:
        user.is_superuser = True
        user.is_staff = True
        user.is_active = True
        user.save()
        print(f"✅ Usuario {email} actualizado a SUPERUSUARIO")
    else:
        print(f"✅ Usuario {email} ya es SUPERUSUARIO")
    
    print(f"\n🔐 Credenciales:")
    print(f"   Email: {email}")
    print(f"   Contraseña: {password}")
    print(f"\n🌐 Acceso:")
    print(f"   Login: http://127.0.0.1:8000/login/")
    print(f"   Dashboard: http://127.0.0.1:8000/superadmin/")
else:
    # Crear nuevo superusuario
    user = CustomUser.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name
    )
    
    # Configurar permisos de superusuario
    user.is_superuser = True
    user.is_staff = True
    user.is_active = True
    user.save()
    
    # Crear perfil si no existe
    try:
        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={
                'telefono': '+56912345678',
                'direccion': 'Santiago, Chile'
            }
        )
        if created:
            print("✅ Perfil de usuario creado")
    except Exception as e:
        print(f"⚠️ Error al crear perfil: {e}")
    
    print(f"✅ SUPERUSUARIO CREADO EXITOSAMENTE")
    print(f"\n🔐 Credenciales:")
    print(f"   Email: {email}")
    print(f"   Contraseña: {password}")
    print(f"\n👤 Datos:")
    print(f"   Nombre: {first_name} {last_name}")
    print(f"   Username: {username}")
    print(f"\n🌐 Acceso:")
    print(f"   1. Ve a: http://127.0.0.1:8000/login/")
    print(f"   2. Inicia sesión con el email y contraseña")
    print(f"   3. Serás redirigido a: http://127.0.0.1:8000/superadmin/")
    print(f"\n📊 También puedes acceder al Django Admin:")
    print(f"   http://127.0.0.1:8000/admin/")

print(f"\n✨ Listo para usar el Super Admin Dashboard!")
