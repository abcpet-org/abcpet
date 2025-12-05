#!/usr/bin/env python
"""
Script para eliminar todas las reservaciones y mensajes de usuarios específicos
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.host_registration.models import (
    SolicitudReserva, 
    MensajeSolicitud,
    CotizacionServicio
)

User = get_user_model()

def eliminar_datos_usuarios():
    print("\n" + "="*80)
    print("🗑️  ELIMINANDO RESERVACIONES Y MENSAJES")
    print("="*80 + "\n")
    
    # Buscar usuarios
    try:
        diego = User.objects.get(email='prfulle@gmail.com')
        print(f"✅ Usuario encontrado: {diego.get_full_name()} ({diego.email})")
    except User.DoesNotExist:
        print(f"❌ Usuario no encontrado: prfulle@gmail.com")
        diego = None
    
    try:
        carolina = User.objects.get(email='peter@neuramorphic.ai')
        print(f"✅ Usuario encontrado: {carolina.get_full_name()} ({carolina.email})")
    except User.DoesNotExist:
        print(f"❌ Usuario no encontrado: peter@neuramorphic.ai")
        carolina = None
    
    if not diego and not carolina:
        print("\n❌ No se encontraron usuarios para eliminar")
        return
    
    print("\n" + "-"*80)
    print("ELIMINANDO DATOS...")
    print("-"*80 + "\n")
    
    total_solicitudes = 0
    total_mensajes = 0
    total_cotizaciones = 0
    
    # Eliminar solicitudes donde Diego es SuperAmigo
    if diego:
        print(f"\n📋 Eliminando solicitudes donde {diego.get_full_name()} es SuperAmigo...")
        solicitudes_diego_super = SolicitudReserva.objects.filter(superamigo=diego)
        count = solicitudes_diego_super.count()
        print(f"   Solicitudes encontradas: {count}")
        
        # Eliminar mensajes asociados
        for sol in solicitudes_diego_super:
            mensajes = MensajeSolicitud.objects.filter(solicitud=sol)
            msg_count = mensajes.count()
            total_mensajes += msg_count
            mensajes.delete()
            print(f"   - Solicitud #{sol.id}: {msg_count} mensajes eliminados")
            
            # Eliminar cotizaciones
            cotizaciones = CotizacionServicio.objects.filter(solicitud=sol)
            cot_count = cotizaciones.count()
            total_cotizaciones += cot_count
            cotizaciones.delete()
            if cot_count > 0:
                print(f"   - Solicitud #{sol.id}: {cot_count} cotizaciones eliminadas")
        
        solicitudes_diego_super.delete()
        total_solicitudes += count
        print(f"   ✅ {count} solicitudes eliminadas (Diego como SuperAmigo)")
    
    # Eliminar solicitudes donde Diego es Cliente
    if diego:
        print(f"\n📋 Eliminando solicitudes donde {diego.get_full_name()} es Cliente...")
        solicitudes_diego_cliente = SolicitudReserva.objects.filter(cliente=diego)
        count = solicitudes_diego_cliente.count()
        print(f"   Solicitudes encontradas: {count}")
        
        for sol in solicitudes_diego_cliente:
            mensajes = MensajeSolicitud.objects.filter(solicitud=sol)
            msg_count = mensajes.count()
            total_mensajes += msg_count
            mensajes.delete()
            print(f"   - Solicitud #{sol.id}: {msg_count} mensajes eliminados")
            
            # Eliminar cotizaciones
            cotizaciones = CotizacionServicio.objects.filter(solicitud=sol)
            cot_count = cotizaciones.count()
            total_cotizaciones += cot_count
            cotizaciones.delete()
            if cot_count > 0:
                print(f"   - Solicitud #{sol.id}: {cot_count} cotizaciones eliminadas")
        
        solicitudes_diego_cliente.delete()
        total_solicitudes += count
        print(f"   ✅ {count} solicitudes eliminadas (Diego como Cliente)")
    
    # Eliminar solicitudes donde Carolina es SuperAmigo
    if carolina:
        print(f"\n📋 Eliminando solicitudes donde {carolina.get_full_name()} es SuperAmigo...")
        solicitudes_carolina_super = SolicitudReserva.objects.filter(superamigo=carolina)
        count = solicitudes_carolina_super.count()
        print(f"   Solicitudes encontradas: {count}")
        
        for sol in solicitudes_carolina_super:
            mensajes = MensajeSolicitud.objects.filter(solicitud=sol)
            msg_count = mensajes.count()
            total_mensajes += msg_count
            mensajes.delete()
            print(f"   - Solicitud #{sol.id}: {msg_count} mensajes eliminados")
            
            # Eliminar cotizaciones
            cotizaciones = CotizacionServicio.objects.filter(solicitud=sol)
            cot_count = cotizaciones.count()
            total_cotizaciones += cot_count
            cotizaciones.delete()
            if cot_count > 0:
                print(f"   - Solicitud #{sol.id}: {cot_count} cotizaciones eliminadas")
        
        solicitudes_carolina_super.delete()
        total_solicitudes += count
        print(f"   ✅ {count} solicitudes eliminadas (Carolina como SuperAmigo)")
    
    # Eliminar solicitudes donde Carolina es Cliente
    if carolina:
        print(f"\n📋 Eliminando solicitudes donde {carolina.get_full_name()} es Cliente...")
        solicitudes_carolina_cliente = SolicitudReserva.objects.filter(cliente=carolina)
        count = solicitudes_carolina_cliente.count()
        print(f"   Solicitudes encontradas: {count}")
        
        for sol in solicitudes_carolina_cliente:
            mensajes = MensajeSolicitud.objects.filter(solicitud=sol)
            msg_count = mensajes.count()
            total_mensajes += msg_count
            mensajes.delete()
            print(f"   - Solicitud #{sol.id}: {msg_count} mensajes eliminados")
            
            # Eliminar cotizaciones
            cotizaciones = CotizacionServicio.objects.filter(solicitud=sol)
            cot_count = cotizaciones.count()
            total_cotizaciones += cot_count
            cotizaciones.delete()
            if cot_count > 0:
                print(f"   - Solicitud #{sol.id}: {cot_count} cotizaciones eliminadas")
        
        solicitudes_carolina_cliente.delete()
        total_solicitudes += count
        print(f"   ✅ {count} solicitudes eliminadas (Carolina como Cliente)")
    
    # Resumen final
    print("\n" + "="*80)
    print("✅ ELIMINACIÓN COMPLETADA")
    print("="*80)
    print(f"\n📊 RESUMEN:")
    print(f"   - Total de solicitudes eliminadas: {total_solicitudes}")
    print(f"   - Total de mensajes eliminados: {total_mensajes}")
    print(f"   - Total de cotizaciones eliminadas: {total_cotizaciones}")
    print("\n")

if __name__ == '__main__':
    respuesta = input("⚠️  ¿Estás seguro de eliminar TODAS las reservaciones y mensajes de estos usuarios? (escribe 'SI' para confirmar): ")
    if respuesta.upper() == 'SI':
        eliminar_datos_usuarios()
    else:
        print("\n❌ Operación cancelada")
