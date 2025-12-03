#!/usr/bin/env python3
"""
Script para probar la creación de tickets y diagnosticar problemas
"""
import os
import sys
import django
from datetime import datetime

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models_soporte import (
    Ticket, CategoriaTicket, PrioridadTicket, EstadoTicket
)

def test_ticket_creation():
    """Prueba crear un ticket programáticamente"""
    try:
        User = get_user_model()
        
        print("=" * 60)
        print("🔍 DIAGNÓSTICO: Creación de Tickets")
        print("=" * 60)
        
        # 1. Verificar usuario
        user = User.objects.filter(username='peterfulle').first()
        if not user:
            user = User.objects.first()
        
        if not user:
            print("❌ ERROR: No hay usuarios en el sistema")
            return False
            
        print(f"✅ Usuario encontrado: {user.username} ({user.email})")
        
        # 2. Verificar categorías
        categorias = CategoriaTicket.objects.filter(activa=True)
        print(f"✅ Categorías disponibles: {categorias.count()}")
        
        if not categorias.exists():
            print("❌ ERROR: No hay categorías activas")
            return False
            
        categoria = categorias.first()
        print(f"   Usando categoría: {categoria.nombre}")
        
        # 3. Verificar prioridades
        prioridades = PrioridadTicket.objects.all()
        print(f"✅ Prioridades disponibles: {prioridades.count()}")
        
        if not prioridades.exists():
            print("❌ ERROR: No hay prioridades")
            return False
            
        prioridad = prioridades.first()
        print(f"   Usando prioridad: {prioridad.nombre}")
        
        # 4. Verificar estados
        estados = EstadoTicket.objects.all()
        print(f"✅ Estados disponibles: {estados.count()}")
        
        estado_abierto = EstadoTicket.objects.filter(nombre='abierto').first()
        if not estado_abierto:
            # Crear estado si no existe
            estado_abierto = EstadoTicket.objects.create(
                nombre='abierto',
                descripcion='Ticket recién creado',
                icono='fas fa-clock',
                color='warning'
            )
            print(f"   ✅ Estado 'abierto' creado: {estado_abierto}")
        else:
            print(f"   ✅ Estado 'abierto' encontrado: {estado_abierto}")
        
        # 5. Crear ticket de prueba
        print("\n🔄 Creando ticket de prueba...")
        
        ticket = Ticket(
            usuario=user,
            categoria=categoria,
            prioridad=prioridad,
            estado=estado_abierto,
            asunto="Ticket de prueba - " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            descripcion="Este es un ticket de prueba creado para diagnosticar el problema de creación de tickets.",
            notificaciones_email=True,
            ip_origen='127.0.0.1',
            user_agent='Test Script'
        )
        
        print(f"   Ticket creado en memoria - Guardando...")
        ticket.save()
        print(f"✅ ÉXITO: Ticket creado con ID {ticket.id} y número {ticket.numero_ticket}")
        
        # 6. Verificar que se guardó
        ticket_verificado = Ticket.objects.filter(id=ticket.id).first()
        if ticket_verificado:
            print(f"✅ VERIFICADO: Ticket {ticket_verificado.numero_ticket} existe en la base de datos")
            print(f"   Usuario: {ticket_verificado.usuario}")
            print(f"   Asunto: {ticket_verificado.asunto}")
            print(f"   Estado: {ticket_verificado.estado}")
            print(f"   Fecha: {ticket_verificado.fecha_creacion}")
        else:
            print("❌ ERROR: Ticket no encontrado después del guardado")
            return False
        
        # 7. Estadísticas finales
        total_tickets = Ticket.objects.count()
        tickets_usuario = Ticket.objects.filter(usuario=user).count()
        
        print(f"\n📊 ESTADÍSTICAS:")
        print(f"   Total tickets en sistema: {total_tickets}")
        print(f"   Tickets del usuario {user.username}: {tickets_usuario}")
        
        print(f"\n✅ DIAGNÓSTICO COMPLETADO - El sistema puede crear tickets correctamente")
        return True
        
    except Exception as e:
        print(f"❌ ERROR INESPERADO: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = test_ticket_creation()
    exit(0 if success else 1)
