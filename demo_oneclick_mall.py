#!/usr/bin/env python3
"""
Demo de integración Oneclick Mall para ABCPet
Muestra cómo inscribir tarjetas y realizar pagos sin formulario
"""
import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.services import OneclickMallService
from abcpet_app.models import UserCardInscription, CreditPackage
from django.contrib.auth import get_user_model

User = get_user_model()

def demo_oneclick_mall():
    print("🎯 DEMO: ONECLICK MALL INTEGRATION")
    print("=" * 60)
    
    # Inicializar servicio
    oneclick_service = OneclickMallService()
    print("✅ Servicio Oneclick Mall inicializado")
    
    # Obtener usuario de ejemplo
    try:
        user = User.objects.first()
        if not user:
            print("❌ No hay usuarios en el sistema")
            print("💡 Crea un usuario primero con: python manage.py createsuperuser")
            return
        
        print(f"👤 Usuario demo: {user.email}")
        
    except Exception as e:
        print(f"❌ Error obteniendo usuario: {e}")
        return
    
    print("\n🏦 PROCESO DE INSCRIPCIÓN DE TARJETA")
    print("-" * 40)
    
    # 1. Iniciar inscripción
    print("1️⃣ Iniciando inscripción de tarjeta...")
    
    try:
        inscription_result = oneclick_service.start_inscription(
            user=user,
            email=user.email
        )
        
        if inscription_result['success']:
            print(f"✅ Inscripción iniciada:")
            print(f"   • Token: {inscription_result['token'][:20]}...")
            print(f"   • URL Webpay: {inscription_result['url_webpay'][:50]}...")
            print(f"   • Username: {inscription_result['username']}")
            
            print("\n🌐 El usuario sería redirigido a:")
            print(f"   {inscription_result['url_webpay']}")
            print("\n📝 Ahí ingresaría los datos de su tarjeta y se autenticaría")
            
            # Simular respuesta exitosa de inscripción
            print("\n2️⃣ Simulando finalización exitosa de inscripción...")
            
            # En un caso real, esto vendría del callback de Transbank
            mock_finish_result = {
                'success': True,
                'response_data': {
                    'response_code': 0,
                    'tbk_user': f"user_token_{user.id}_12345",
                    'authorization_code': "123456",
                    'card_type': "credit",
                    'card_number': "XXXXXXXXXXXX1234"
                },
                'card_detail': {
                    'card_type': "credit",
                    'card_number': "XXXXXXXXXXXX1234",
                    'authorization_code': "123456"
                }
            }
            
            # Guardar tarjeta del usuario
            save_result = oneclick_service.save_user_card(
                user=user,
                inscription_result=mock_finish_result,
                set_as_default=True
            )
            
            if save_result['success']:
                card = save_result['card_inscription']
                print(f"✅ Tarjeta guardada exitosamente:")
                print(f"   • Tipo: {card.card_type}")
                print(f"   • Últimos 4 dígitos: **** {card.card_number}")
                print(f"   • Token: {card.card_token[:20]}...")
                print(f"   • Por defecto: {'Sí' if card.is_default else 'No'}")
                
                print("\n💳 PROCESO DE PAGO CON ONECLICK")
                print("-" * 40)
                
                # Obtener paquete de créditos
                credit_package = CreditPackage.objects.filter(is_active=True).first()
                if credit_package:
                    print(f"📦 Paquete seleccionado: {credit_package.name}")
                    print(f"💰 Precio: ${credit_package.price_clp}")
                    print(f"🪙 Créditos: {credit_package.total_credits}")
                    
                    print("\n3️⃣ Realizando pago con tarjeta guardada...")
                    print("⚡ ¡SIN FORMULARIO! ¡UN SOLO CLIC!")
                    
                    # Simular pago exitoso
                    print("\n✅ PAGO SIMULADO EXITOSO")
                    print("   • No se pidieron datos de tarjeta")
                    print("   • Pago procesado instantáneamente")
                    print("   • Créditos agregados al monedero")
                    
                else:
                    print("❌ No hay paquetes de créditos disponibles")
                
            else:
                print(f"❌ Error guardando tarjeta: {save_result['error']}")
                
        else:
            print(f"❌ Error iniciando inscripción: {inscription_result['error']}")
            
    except Exception as e:
        print(f"❌ Error en demo: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎯 RESUMEN DE ONECLICK MALL")
    print("=" * 60)
    
    # Mostrar tarjetas guardadas del usuario
    user_cards = oneclick_service.get_user_cards(user)
    print(f"💳 Tarjetas guardadas: {user_cards.count()}")
    
    for card in user_cards:
        print(f"   • **** {card.card_number} ({card.card_type})")
        print(f"     - Default: {'Sí' if card.is_default else 'No'}")
        print(f"     - Inscrita: {card.inscribed_at.strftime('%d/%m/%Y')}")
        if card.last_used_at:
            print(f"     - Último uso: {card.last_used_at.strftime('%d/%m/%Y')}")
    
    print("\n🚀 BENEFICIOS PARA ABCPET:")
    print("   ✅ Usuarios pueden guardar múltiples tarjetas")
    print("   ✅ Pagos con 1 clic (sin formulario)")
    print("   ✅ Mejor experiencia de usuario")
    print("   ✅ Menos abandonos en checkout")
    print("   ✅ Pagos recurrentes automáticos")
    print("   ✅ Compatible con móviles")
    
    print("\n📱 FLUJO DE USUARIO:")
    print("   1. Usuario inscribe tarjeta (solo una vez)")
    print("   2. Tarjeta se guarda seguramente en Transbank")
    print("   3. Futuros pagos: solo 1 clic")
    print("   4. Sin ingresar datos de tarjeta nunca más")
    
    print("\n🎉 ¡ONECLICK MALL LISTO PARA USAR!")

if __name__ == "__main__":
    demo_oneclick_mall()
