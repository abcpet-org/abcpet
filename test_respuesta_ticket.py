#!/usr/bin/env python3
"""
Script para probar la creación de respuestas a tickets
"""
import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models_soporte import Ticket, RespuestaTicket

def test_crear_respuesta():
    """Prueba crear una respuesta a un ticket existente"""
    User = get_user_model()
    
    print("🧪 PROBANDO CREACIÓN DE RESPUESTA A TICKET")
    print("=" * 50)
    
    # Buscar usuario
    user = User.objects.filter(username='peterfulle').first()
    if not user:
        user = User.objects.filter(email='prfulle1@gmail.com').first()
    
    if not user:
        print("❌ Usuario no encontrado")
        return
    
    print(f"👤 Usuario encontrado: {user.username} ({user.email})")
    
    # Buscar ticket más reciente del usuario
    ticket = Ticket.objects.filter(usuario=user).order_by('-fecha_creacion').first()
    
    if not ticket:
        print("❌ No hay tickets para este usuario")
        return
    
    print(f"🎫 Ticket encontrado: {ticket.numero_ticket} - {ticket.asunto}")
    
    # Mostrar respuestas existentes
    respuestas_existentes = ticket.respuestas.all()
    print(f"💬 Respuestas existentes: {respuestas_existentes.count()}")
    
    for resp in respuestas_existentes:
        print(f"   • {resp.autor.username} ({resp.tipo}): {resp.contenido[:50]}...")
    
    # Crear nueva respuesta
    try:
        nueva_respuesta = RespuestaTicket.objects.create(
            ticket=ticket,
            autor=user,
            tipo='usuario',
            contenido='Esta es una respuesta de prueba creada desde el script de diagnóstico.',
            ip_origen='127.0.0.1'
        )
        
        print(f"\n✅ Respuesta creada exitosamente!")
        print(f"   ID: {nueva_respuesta.id}")
        print(f"   Autor: {nueva_respuesta.autor.username}")
        print(f"   Tipo: {nueva_respuesta.tipo}")
        print(f"   Contenido: {nueva_respuesta.contenido}")
        print(f"   Fecha: {nueva_respuesta.fecha_creacion}")
        
        # Verificar que se guardó
        total_respuestas = ticket.respuestas.count()
        print(f"\n📊 Total respuestas ahora: {total_respuestas}")
        
        print(f"\n🌐 Ve a: http://192.168.100.17:8003/soporte/ticket/{ticket.numero_ticket}/")
        print("     para verificar que la respuesta aparece en la web")
        
    except Exception as e:
        print(f"❌ Error creando respuesta: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_crear_respuesta()
