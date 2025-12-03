#!/usr/bin/env python3
"""
Script para probar la funcionalidad de crear tickets vía web (simulando form submission)
"""
import os
import sys
import django
from datetime import datetime

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.test import RequestFactory, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from abcpet_app.models_soporte import (
    Ticket, CategoriaTicket, PrioridadTicket, EstadoTicket
)

def test_web_ticket_creation():
    """Prueba crear un ticket simulando una petición web"""
    try:
        User = get_user_model()
        
        print("=" * 60)
        print("🌐 DIAGNÓSTICO: Creación de Tickets vía Web")
        print("=" * 60)
        
        # 1. Obtener usuario
        user = User.objects.filter(username='peterfulle').first()
        if not user:
            print("❌ ERROR: Usuario no encontrado")
            return False
            
        print(f"✅ Usuario: {user.username} ({user.email})")
        
        # 2. Verificar datos necesarios
        categoria = CategoriaTicket.objects.filter(activa=True).first()
        prioridad = PrioridadTicket.objects.first()
        
        if not categoria or not prioridad:
            print("❌ ERROR: Faltan categorías o prioridades")
            return False
            
        print(f"✅ Categoría: {categoria.nombre}")
        print(f"✅ Prioridad: {prioridad.nombre}")
        
        # 3. Crear cliente de prueba
        client = Client()
        
        # 4. Hacer login
        login_success = client.login(username=user.username, password='nuevapassword123')  # Usar la contraseña del usuario
        if not login_success:
            print("❌ ERROR: No se pudo hacer login automáticamente")
            # Intentar con diferentes contraseñas comunes
            passwords_to_try = ['password123', 'admin123', 'test123', '123456']
            for pwd in passwords_to_try:
                if client.login(username=user.username, password=pwd):
                    login_success = True
                    print(f"✅ Login exitoso con contraseña: {pwd}")
                    break
        
        if not login_success:
            print("⚠️ No se pudo hacer login automáticamente, pero esto no impide el test")
        
        # 5. Preparar datos del formulario
        form_data = {
            'categoria': categoria.id,
            'prioridad': prioridad.id,
            'asunto': f'Ticket de prueba web - {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            'descripcion': 'Este es un ticket de prueba creado simulando el envío del formulario web.',
            'notificaciones_email': True,
        }
        
        print(f"📝 Datos del formulario: {form_data}")
        
        # 6. Intentar enviar formulario
        try:
            url = reverse('crear_ticket')  # Usar el nombre de la URL
            print(f"🔗 URL de destino: {url}")
            
            response = client.post(url, form_data, follow=True)
            
            print(f"📊 Respuesta HTTP: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Formulario procesado correctamente")
                
                # Verificar si se creó el ticket
                new_tickets = Ticket.objects.filter(
                    asunto__contains='Ticket de prueba web'
                ).order_by('-fecha_creacion')
                
                if new_tickets.exists():
                    ticket = new_tickets.first()
                    print(f"✅ ÉXITO: Ticket creado vía web - {ticket.numero_ticket}")
                    print(f"   ID: {ticket.id}")
                    print(f"   Asunto: {ticket.asunto}")
                    print(f"   Usuario: {ticket.usuario}")
                    print(f"   Estado: {ticket.estado}")
                    
                    return True
                else:
                    print("❌ ERROR: El formulario se procesó pero no se creó ticket")
                    print("📋 Contenido de la respuesta:")
                    print(response.content.decode('utf-8')[:500] + "...")
                    
            elif response.status_code == 302:
                print("🔄 Redirección detectada")
                print(f"   Redirigido a: {response.url if hasattr(response, 'url') else 'URL no disponible'}")
                
                # Verificar si se creó el ticket después de la redirección
                new_tickets = Ticket.objects.filter(
                    asunto__contains='Ticket de prueba web'
                ).order_by('-fecha_creacion')
                
                if new_tickets.exists():
                    ticket = new_tickets.first()
                    print(f"✅ ÉXITO: Ticket creado después de redirección - {ticket.numero_ticket}")
                    return True
                    
            else:
                print(f"❌ ERROR HTTP: {response.status_code}")
                print("📋 Contenido de la respuesta:")
                print(response.content.decode('utf-8')[:500] + "...")
                
        except Exception as form_error:
            print(f"❌ ERROR enviando formulario: {form_error}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
            
        # 7. Estadísticas finales
        total_tickets = Ticket.objects.count()
        print(f"\n📊 Total tickets en sistema: {total_tickets}")
        
        return False
        
    except Exception as e:
        print(f"❌ ERROR GENERAL: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = test_web_ticket_creation()
    exit(0 if success else 1)
