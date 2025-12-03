#!/usr/bin/env python
"""
Script para eliminar todas las reservaciones de usuarios específicos
"""
import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.host_registration.models import SolicitudReserva

User = get_user_model()

def delete_user_reservations():
    """Eliminar todas las reservaciones de usuarios específicos"""
    
    print("🗑️  Eliminando reservaciones de usuarios específicos...\n")
    
    # Usuario 1: Peter Fulle (SuperAmigo)
    try:
        user1 = User.objects.get(email='prfulle@gmail.com')
        print(f"✓ Usuario encontrado: {user1.get_full_name()} ({user1.email})")
        
        # Eliminar reservaciones como SuperAmigo
        reservas_superamigo = SolicitudReserva.objects.filter(superamigo=user1)
        count_superamigo = reservas_superamigo.count()
        reservas_superamigo.delete()
        print(f"  ✓ Eliminadas {count_superamigo} reservaciones como SuperAmigo")
        
        # Eliminar reservaciones como Cliente
        reservas_cliente = SolicitudReserva.objects.filter(cliente=user1)
        count_cliente = reservas_cliente.count()
        reservas_cliente.delete()
        print(f"  ✓ Eliminadas {count_cliente} reservaciones como Cliente")
        
        print(f"  Total eliminado: {count_superamigo + count_cliente} reservaciones\n")
    except User.DoesNotExist:
        print(f"✗ Usuario prfulle@gmail.com NO encontrado\n")
    
    # Usuario 2: Carolina Saez (Host)
    try:
        user2 = User.objects.get(email='peter@neuramorphic.ai')
        print(f"✓ Usuario encontrado: {user2.get_full_name()} ({user2.email})")
        
        # Eliminar reservaciones como SuperAmigo
        reservas_superamigo = SolicitudReserva.objects.filter(superamigo=user2)
        count_superamigo = reservas_superamigo.count()
        reservas_superamigo.delete()
        print(f"  ✓ Eliminadas {count_superamigo} reservaciones como SuperAmigo")
        
        # Eliminar reservaciones como Cliente
        reservas_cliente = SolicitudReserva.objects.filter(cliente=user2)
        count_cliente = reservas_cliente.count()
        reservas_cliente.delete()
        print(f"  ✓ Eliminadas {count_cliente} reservaciones como Cliente")
        
        print(f"  Total eliminado: {count_superamigo + count_cliente} reservaciones\n")
    except User.DoesNotExist:
        print(f"✗ Usuario peter@neuramorphic.ai NO encontrado\n")
    
    # Resumen final
    total_restantes = SolicitudReserva.objects.count()
    print(f"📊 Resumen:")
    print(f"   Reservaciones restantes en el sistema: {total_restantes}")
    print(f"\n✅ Proceso completado")

if __name__ == '__main__':
    delete_user_reservations()
