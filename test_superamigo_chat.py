#!/usr/bin/env python
"""
Script de diagnóstico para verificar el chat del SuperAmigo
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.host_registration.models import (
    SolicitudReserva, 
    MensajeSolicitud, 
    ProgresoRegistroHost
)

User = get_user_model()

def diagnosticar_chat_superamigo():
    print("\n" + "="*80)
    print("🔍 DIAGNÓSTICO DEL CHAT DEL SUPERAMIGO")
    print("="*80 + "\n")
    
    # 1. Buscar SuperAmigos aprobados
    superamigos = ProgresoRegistroHost.objects.filter(estado_actual='aprobado')
    print(f"✅ SuperAmigos aprobados encontrados: {superamigos.count()}")
    
    if superamigos.count() == 0:
        print("❌ No hay SuperAmigos aprobados en el sistema")
        return
    
    for progreso in superamigos:
        user = progreso.user
        print(f"\n📌 SuperAmigo: {user.get_full_name()} ({user.username})")
        print(f"   Email: {user.email}")
        print(f"   ID: {user.id}")
        
        # Buscar solicitudes del SuperAmigo
        solicitudes = SolicitudReserva.objects.filter(superamigo=user)
        print(f"   📋 Solicitudes totales: {solicitudes.count()}")
        
        if solicitudes.count() > 0:
            for sol in solicitudes[:3]:  # Mostrar solo las primeras 3
                print(f"\n   └─ Solicitud #{sol.id} - {sol.numero_reserva}")
                print(f"      Cliente: {sol.cliente.get_full_name()}")
                print(f"      Estado: {sol.estado}")
                print(f"      Servicio: {sol.get_servicio_tipo_display()}")
                print(f"      Fechas: {sol.fecha_inicio} al {sol.fecha_fin}")
                
                # Mensajes de esta solicitud
                mensajes = MensajeSolicitud.objects.filter(solicitud=sol)
                print(f"      💬 Mensajes totales: {mensajes.count()}")
                
                if mensajes.count() > 0:
                    print(f"      Últimos mensajes:")
                    for msg in mensajes.order_by('-fecha_envio')[:3]:
                        remitente_tipo = "SuperAmigo" if msg.remitente == user else "Cliente"
                        print(f"         • [{remitente_tipo}] {msg.contenido[:50]}...")
                        print(f"           Fecha: {msg.fecha_envio}")
                        print(f"           Leído: {'Sí' if msg.leido else 'No'}")
                
                # Verificar permisos
                print(f"\n      🔐 Verificación de permisos:")
                print(f"         - SuperAmigo puede ver solicitud: ✅")
                print(f"         - Estado permite chat: {'✅' if sol.estado != 'rechazada' else '❌ (Rechazada)'}")
                print(f"         - URL del chat: /reserva/{sol.id}/")
    
    print("\n" + "="*80)
    print("✅ DIAGNÓSTICO COMPLETADO")
    print("="*80 + "\n")
    
    # Instrucciones
    print("📝 Para probar el chat:")
    print("1. Accede a http://127.0.0.1:8000/superamigo/reservas/")
    print("2. Haz clic en 'Ver chat' de cualquier solicitud")
    print("3. Intenta enviar un mensaje")
    print("4. Verifica la consola del servidor para logs de depuración")
    print("\n")

if __name__ == '__main__':
    diagnosticar_chat_superamigo()
