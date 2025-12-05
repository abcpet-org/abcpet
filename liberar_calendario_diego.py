#!/usr/bin/env python
"""
Script para liberar el calendario de disponibilidad de Diego Gonzalez
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.host_registration.models import DisponibilidadHost

User = get_user_model()

def liberar_calendario():
    print("\n" + "="*80)
    print("📅 LIBERANDO CALENDARIO DE DIEGO GONZALEZ")
    print("="*80 + "\n")
    
    try:
        diego = User.objects.get(email='prfulle@gmail.com')
        print(f"✅ Usuario encontrado: {diego.get_full_name()} ({diego.email})")
    except User.DoesNotExist:
        print(f"❌ Usuario no encontrado: prfulle@gmail.com")
        return
    
    print("\n" + "-"*80)
    print("BUSCANDO FECHAS BLOQUEADAS...")
    print("-"*80 + "\n")
    
    # Buscar todas las fechas bloqueadas de Diego
    fechas_bloqueadas = DisponibilidadHost.objects.filter(user=diego)
    
    if fechas_bloqueadas.count() == 0:
        print("ℹ️  No se encontraron fechas bloqueadas")
        return
    
    count = fechas_bloqueadas.count()
    print(f"📋 Fechas bloqueadas encontradas: {count}\n")
    
    # Mostrar algunas fechas como ejemplo
    print("   Ejemplos de fechas bloqueadas:")
    for fecha in fechas_bloqueadas[:10]:
        motivo = f" - {fecha.motivo}" if fecha.motivo else ""
        print(f"      🔒 {fecha.fecha}{motivo}")
    
    if count > 10:
        print(f"      ... y {count - 10} fechas más")
    
    print(f"\n   🗑️  Eliminando {count} fechas bloqueadas...")
    fechas_bloqueadas.delete()
    
    print("\n" + "="*80)
    print("✅ CALENDARIO LIBERADO")
    print("="*80)
    print(f"\n📊 RESUMEN:")
    print(f"   - Total de fechas bloqueadas eliminadas: {count}")
    print(f"\n✅ El calendario de {diego.get_full_name()} ahora está completamente disponible\n")

if __name__ == '__main__':
    respuesta = input("⚠️  ¿Liberar todas las fechas bloqueadas del calendario de Diego Gonzalez? (escribe 'SI' para confirmar): ")
    if respuesta.upper() == 'SI':
        liberar_calendario()
    else:
        print("\n❌ Operación cancelada")
