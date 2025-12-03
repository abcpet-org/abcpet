#!/usr/bin/env python3
"""
Script para monitorear tickets en tiempo real y diagnosticar problemas
"""
import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models_soporte import Ticket
from datetime import datetime, timedelta

def monitor_tickets():
    """Monitorea los tickets del usuario en tiempo real"""
    User = get_user_model()
    
    print("🔍 MONITOR DE TICKETS EN TIEMPO REAL")
    print("=" * 50)
    
    # Buscar usuario
    user = User.objects.filter(username='peterfulle').first()
    if not user:
        user = User.objects.filter(email='prfulle1@gmail.com').first()
    
    if not user:
        print("❌ Usuario no encontrado")
        return
    
    print(f"👤 Monitoreando tickets para: {user.username} ({user.email})")
    print("📊 Estado actual:")
    
    # Tickets del usuario
    tickets_usuario = Ticket.objects.filter(usuario=user).order_by('-fecha_creacion')
    
    if not tickets_usuario.exists():
        print("   📭 No tienes tickets aún")
    else:
        print(f"   📬 Total tickets: {tickets_usuario.count()}")
        print("\n🎫 TUS TICKETS:")
        for ticket in tickets_usuario:
            print(f"   • {ticket.numero_ticket} - {ticket.asunto}")
            print(f"     Estado: {ticket.estado} | Fecha: {ticket.fecha_creacion.strftime('%d/%m/%Y %H:%M')}")
            print()
    
    # Tickets recientes (últimos 10 minutos)
    recent_time = datetime.now() - timedelta(minutes=10)
    recent_tickets = Ticket.objects.filter(
        fecha_creacion__gte=recent_time
    ).order_by('-fecha_creacion')
    
    if recent_tickets.exists():
        print("🕒 TICKETS RECIENTES (últimos 10 min):")
        for ticket in recent_tickets:
            print(f"   • {ticket.numero_ticket} - {ticket.usuario.username} - {ticket.asunto}")
    else:
        print("🕒 No hay tickets recientes (últimos 10 min)")
    
    # Estadísticas globales
    total_tickets = Ticket.objects.count()
    print(f"\n📊 ESTADÍSTICAS GLOBALES:")
    print(f"   Total tickets en sistema: {total_tickets}")
    
    print("\n✅ Monitoreo completado")
    print("💡 Ejecuta este script después de crear un ticket para verificar si se guardó")

if __name__ == "__main__":
    monitor_tickets()
