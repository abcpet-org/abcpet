#!/usr/bin/env python3
"""
Script para crear superadmin en producción
"""
import os
import sys
import django

# Configurar Django para RENDER
sys.path.append('/opt/render/project/src')  # Path de Render
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser, UserProfile

def create_superadmin():
    print("👑 CREANDO SUPERADMIN EN PRODUCCIÓN")
    print("=" * 50)
    
    # Datos del superadmin
    ADMIN_USERNAME = "admin"
    ADMIN_EMAIL = "prfulle@gmail.com"
    ADMIN_PASSWORD = "ABCpet2025!"  # Cambiar después del primer login
    ADMIN_FIRST_NAME = "Peter"
    ADMIN_LAST_NAME = "Fulle"
    
    try:
        # 1. VERIFICAR SI YA EXISTE
        existing_admin = CustomUser.objects.filter(username=ADMIN_USERNAME).first()
        if existing_admin:
            print(f"⚠️  Admin '{ADMIN_USERNAME}' ya existe!")
            print(f"   Email: {existing_admin.email}")
            print(f"   Superuser: {existing_admin.is_superuser}")
            print(f"   Staff: {existing_admin.is_staff}")
            print(f"   Activo: {existing_admin.is_active}")
            
            # Actualizar permisos si es necesario
            updated = False
            if not existing_admin.is_superuser:
                existing_admin.is_superuser = True
                updated = True
            if not existing_admin.is_staff:
                existing_admin.is_staff = True
                updated = True
            if not existing_admin.is_active:
                existing_admin.is_active = True
                updated = True
                
            if updated:
                existing_admin.save()
                print("✅ Permisos actualizados")
            
            return True
        
        # 2. CREAR NUEVO SUPERADMIN
        admin_user = CustomUser.objects.create_user(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            password=ADMIN_PASSWORD,
            first_name=ADMIN_FIRST_NAME,
            last_name=ADMIN_LAST_NAME
        )
        
        # Dar permisos de superuser
        admin_user.is_superuser = True
        admin_user.is_staff = True
        admin_user.is_active = True
        admin_user.save()
        
        print(f"✅ Superadmin creado exitosamente:")
        print(f"   • Username: {admin_user.username}")
        print(f"   • Email: {admin_user.email}")
        print(f"   • ID: {admin_user.id}")
        print(f"   • Password: {ADMIN_PASSWORD}")
        
        # 3. CREAR PERFIL DE USUARIO SI NO EXISTE
        profile, created = UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                'region': 'Región Metropolitana',
                'comuna': 'Santiago',
                'direccion': 'Admin Address',
                'telefono': '+56999999999'
            }
        )
        
        if created:
            print(f"✅ Perfil de usuario creado")
        else:
            print(f"✅ Perfil de usuario ya existía")
        
        print(f"\n🎯 ACCESO COMPLETO:")
        print(f"   URL Admin: https://abcpet.co/admin/")
        print(f"   Username: {ADMIN_USERNAME}")
        print(f"   Password: {ADMIN_PASSWORD}")
        print(f"\n⚠️  CAMBIAR CONTRASEÑA después del primer login!")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = create_superadmin()
    if success:
        print("\n🚀 ¡Superadmin listo para usar!")
    else:
        print("\n💥 Error creando superadmin")
    
    sys.exit(0 if success else 1)
