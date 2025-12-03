#!/usr/bin/env python3
"""
🔧 MODO DESARROLLO TEMPORAL EN PRODUCCIÓN
==========================================
Configura Transbank en modo test temporalmente en producción
para poder probar mientras se registran las URLs oficiales
"""
import os
import sys
import django

# Configurar Django para RENDER
sys.path.append('/opt/render/project/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig, CreditPackage

def enable_temp_test_mode():
    print("🔧 ACTIVANDO MODO TEST TEMPORAL EN PRODUCCIÓN")
    print("=" * 60)
    print("⚠️  ATENCIÓN: Esto es TEMPORAL mientras Transbank registra las URLs")
    
    try:
        # 1. CAMBIAR A MODO TEST TEMPORALMENTE
        config = TransbankConfig.objects.first()
        
        if config:
            config.is_production = False  # TEMPORAL!
            config.save()
            print(f"✅ Configuración cambiada a TEST (TEMPORAL)")
            print(f"   • Commerce Code: {config.commerce_code}")
            print(f"   • Modo: TEST (permitirá probar)")
            print(f"   • Producción: {config.is_production}")
        else:
            # Crear config temporal de test
            config = TransbankConfig.objects.create(
                is_production=False,
                commerce_code="597052998672",  # Mantener el código pero en test
                api_key="df64ac31-0cfa-4c87-bc04-0a4e35d1e3f9"
            )
            print(f"✅ Configuración TEST temporal creada")
        
        # 2. VERIFICAR PRODUCTO DE PRUEBA
        test_product = CreditPackage.objects.filter(name="Test de Prueba").first()
        if test_product:
            print(f"✅ Producto de prueba disponible: ${test_product.price_clp}")
        
        print(f"\n🎯 CONFIGURACIÓN TEMPORAL:")
        print(f"   • Modo: TEST (funciona sin registrar URLs)")
        print(f"   • Permite probar el flujo completo")
        print(f"   • Usar producto de $50 para testing")
        
        print(f"\n📋 PRÓXIMOS PASOS:")
        print(f"   1. ✅ Probar compra con producto $50")
        print(f"   2. 📞 Contactar Transbank para registrar URLs:")
        print(f"      - https://abcpet.co/wallet/payment-return/")
        print(f"      - https://abcpet.co/wallet/purchase/")
        print(f"   3. 🔄 Volver a modo PRODUCCIÓN cuando URLs estén registradas")
        
        print(f"\n⚠️  RECORDATORIO:")
        print(f"   Este es MODO TEST temporal")
        print(f"   Las transacciones serán de prueba")
        print(f"   NO es dinero real")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    success = enable_temp_test_mode()
    if success:
        print(f"\n🚀 MODO TEST ACTIVADO!")
        print(f"Ahora puedes probar en https://abcpet.co/wallet/purchase/")
    else:
        print(f"\n💥 Error activando modo test")
    
    sys.exit(0 if success else 1)
