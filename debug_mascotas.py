#!/usr/bin/env python
"""
Script para debuggear problemas con mascotas en la base de datos
"""
import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import Mascota, CustomUser

def debug_mascotas():
    print("🔍 DEBUGGING MASCOTAS EN LA BASE DE DATOS")
    print("=" * 50)
    
    # Verificar si hay mascotas
    total_mascotas = Mascota.objects.count()
    print(f"📊 Total de mascotas en la base: {total_mascotas}")
    
    if total_mascotas > 0:
        print("\n📋 LISTA DE MASCOTAS:")
        for mascota in Mascota.objects.all()[:10]:  # Solo las primeras 10
            print(f"  ID: {mascota.id} | Nombre: '{mascota.nombre_mascota}' | Usuario: {mascota.user.username}")
    
    # Verificar mascota específica con ID 3
    print(f"\n🎯 VERIFICANDO MASCOTA CON ID 3:")
    try:
        mascota_3 = Mascota.objects.get(id=3)
        print(f"  ✅ Encontrada: ID={mascota_3.id}, Nombre='{mascota_3.nombre_mascota}', Usuario={mascota_3.user.username}")
        print(f"  📝 Nombre en minúsculas: '{mascota_3.nombre_mascota.lower()}'")
        
        # Verificar si el nombre coincide con 'ralf'
        if mascota_3.nombre_mascota.lower() == 'ralf':
            print("  ✅ El nombre coincide exactamente con 'ralf'")
        else:
            print(f"  ⚠️  El nombre NO coincide con 'ralf'. Actual: '{mascota_3.nombre_mascota.lower()}'")
            
    except Mascota.DoesNotExist:
        print("  ❌ No existe mascota con ID 3")
    
    # Buscar mascotas con nombre similar a 'ralf'
    print(f"\n🔎 BUSCANDO MASCOTAS CON NOMBRE SIMILAR A 'ralf':")
    mascotas_ralf = Mascota.objects.filter(nombre_mascota__icontains='ralf')
    if mascotas_ralf.exists():
        for mascota in mascotas_ralf:
            print(f"  📌 ID: {mascota.id} | Nombre: '{mascota.nombre_mascota}' | Usuario: {mascota.user.username}")
    else:
        print("  ❌ No se encontraron mascotas con nombre similar a 'ralf'")

if __name__ == "__main__":
    debug_mascotas()
