#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser, UserProfile, CedulaChilena

def verificar_perfil_peter():
    try:
        # Buscar usuario Peter Fulle
        user = CustomUser.objects.get(email='prfulle@gmail.com')
        print(f"✅ Usuario encontrado: {user.username} - {user.email}")
        print(f"📧 Nombre completo: {user.first_name} {user.last_name}")
        
        # Verificar UserProfile
        try:
            profile = UserProfile.objects.get(user=user)
            print(f"\n📋 INFORMACIÓN DEL PERFIL:")
            print(f"   - RUT: {profile.rut}")
            print(f"   - Teléfono: {profile.phone_number}")
            print(f"   - Género: {profile.genero}")
            print(f"   - Fecha nacimiento: {profile.fecha_nacimiento}")
            print(f"   - País: {profile.country}")
            print(f"   - Región: {profile.region}")
            print(f"   - Comuna: {profile.comuna}")
            print(f"   - Dirección: {profile.calle_numero}")
            print(f"   - Foto de perfil: {bool(profile.profile_picture)}")
        except UserProfile.DoesNotExist:
            print("❌ No se encontró UserProfile")
            return
        
        # Verificar cédula
        try:
            cedula = CedulaChilena.objects.get(user=user)
            print(f"\n🆔 VERIFICACIÓN DE IDENTIDAD:")
            print(f"   - Estado verificación: {cedula.estado_verificacion}")
            print(f"   - Documento subido: {bool(cedula.imagen_documento)}")
            print(f"   - RUT de cédula: {cedula.rut}")
            print(f"   - Nombres en cédula: {cedula.nombres}")
            print(f"   - Apellidos en cédula: {cedula.apellidos}")
        except CedulaChilena.DoesNotExist:
            print("❌ No se encontró verificación de cédula")
            cedula = None
        
        # Evaluación completa
        print(f"\n🔍 EVALUACIÓN DE COMPLETITUD:")
        
        informacion_personal = bool(
            user.first_name and 
            user.last_name and 
            profile.phone_number and
            profile.rut and
            profile.fecha_nacimiento and
            profile.genero
        )
        print(f"   - Información personal completa: {informacion_personal}")
        
        direccion_completa = bool(
            profile.country and 
            profile.region and 
            profile.comuna and 
            profile.calle_numero
        )
        print(f"   - Dirección completa: {direccion_completa}")
        
        identidad_verificada = bool(
            cedula and cedula.estado_verificacion == 'aprobado'
        )
        print(f"   - Identidad verificada: {identidad_verificada}")
        
        foto_perfil = bool(profile.profile_picture)
        print(f"   - Foto de perfil: {foto_perfil}")
        
        perfil_completo = all([informacion_personal, direccion_completa, identidad_verificada, foto_perfil])
        print(f"\n✅ PERFIL COMPLETO: {perfil_completo}")
        
        if not perfil_completo:
            print(f"\n❌ PROBLEMAS DETECTADOS:")
            if not informacion_personal:
                print("   - Falta información personal")
            if not direccion_completa:
                print("   - Falta dirección completa")
            if not identidad_verificada:
                print("   - Falta verificación de identidad")
            if not foto_perfil:
                print("   - Falta foto de perfil")
        
    except CustomUser.DoesNotExist:
        print("❌ Usuario Peter Fulle no encontrado")

if __name__ == "__main__":
    verificar_perfil_peter()
